"""
model.py (v2) - Deterministic supply-demand model for container shipping.

Units: capacity in million TEU, growth rates as decimals (0.09 = 9%).

Per year:
    delivered       = gross deliveries * (1 - slippage) + deliveries slipped in from last year
    fleet_end       = fleet_start + delivered - scrapping
    effective_fleet = fleet_end - capacity absorbed by Cape routing
    gap             = effective supply growth - demand growth   (> 0: overcapacity builds)

What changed vs v1:
    * scrapping is an INPUT (real data / scenarios from data_scrapping.py)
    * implied scrapping (from Drewry net growth) is only a CROSS-CHECK
    * cumulative scrapping is capped by the pool of old ships
    * new parameters: slippage_rate, suez_first_year_share

run_model() has no print() and no global state, so simulate.py can call it
thousands of times for the Monte Carlo step.
"""

import pandas as pd

RECORD_ANNUAL_SCRAPPING = 0.655   # m TEU, 2016 (Alphaliner); BIMCO says ~0.60


# ---------------------------------------------------------------------------
# Scrapping helpers
# ---------------------------------------------------------------------------
def implied_scrapping(fleet_start, deliveries, net_growth):
    """
    Scrapping IMPLIED by a forecast of NET fleet growth (cross-check only):
        scrapping = gross deliveries - fleet_start * net_growth
    """
    scrapping = {}
    fleet = fleet_start
    for year in sorted(net_growth):
        net_addition = fleet * net_growth[year]
        scrapping[year] = deliveries[year] - net_addition
        fleet += net_addition
    return scrapping


def cap_scrapping(scrapping, old_fleet_pool):
    """Cumulative scrapping cannot exceed the pool of old ships (m TEU)."""
    capped = {}
    remaining = old_fleet_pool
    for year in sorted(scrapping):
        capped[year] = min(scrapping[year], remaining)
        remaining -= capped[year]
    return capped


def cross_check_scrapping(model_scrapping, implied, tol=0.3):
    """
    Compare the scrapping used in the model with the implied one.
    Flags: implied < 0, implied > historical record, or gap larger than tol.
    """
    rows = []
    for year in sorted(model_scrapping):
        imp = implied.get(year)
        flags = []
        if imp is not None:
            if imp < 0:
                flags.append("implied < 0")
            if imp > RECORD_ANNUAL_SCRAPPING:
                flags.append("implied > record")
            if abs(imp - model_scrapping[year]) > tol:
                flags.append(f"gap > {tol}")
        rows.append({
            "year": year,
            "model_scrapping": model_scrapping[year],
            "implied_scrapping": imp,
            "flag": ", ".join(flags) if flags else "OK",
        })
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# Suez helper
# ---------------------------------------------------------------------------
def _absorbed(year, suez_return_year, release, first_year_share):
    """Capacity still absorbed by Cape routing in a given year."""
    if suez_return_year is None or year < suez_return_year:
        return release
    if year == suez_return_year:
        return release * (1 - first_year_share)
    return 0.0


# ---------------------------------------------------------------------------
# Core model
# ---------------------------------------------------------------------------
def run_model(fleet_start, deliveries, scrapping, demand_growth,
              suez_return_year=None, suez_release=1.6,
              suez_first_year_share=1.0, slippage_rate=0.0):
    """
    fleet_start           : fleet at start of first modelled year (m TEU)
    deliveries            : {year: planned gross deliveries (m TEU)}
    scrapping             : {year: scrapping (m TEU)}
    demand_growth         : {year: demand growth, e.g. 0.03}
    suez_return_year      : first year ships use Suez again (None = never)
    suez_release          : capacity absorbed by the Cape route today (m TEU)
    suez_first_year_share : share of the release that happens in the return year
                            (1.0 = all at once, 0.5 = half now, half next year)
    slippage_rate         : share of each year's deliveries pushed to next year (float, or {year: float})
                            (deliveries slipping past the last year leave the model)
    """
    years = sorted(deliveries)
    fleet = fleet_start
    effective_prev = fleet_start - suez_release   # today part of the fleet is absorbed
    utilization = 100.0
    carry = 0.0
    rows = []

    for year in years:
        planned = deliveries[year]
        rate = slippage_rate[year] if isinstance(slippage_rate, dict) else slippage_rate
        delivered = planned * (1 - rate) + carry
        carry = planned * rate

        fleet_end = fleet + delivered - scrapping[year]
        supply_growth = fleet_end / fleet - 1

        absorbed = _absorbed(year, suez_return_year, suez_release, suez_first_year_share)
        effective_end = fleet_end - absorbed
        effective_growth = effective_end / effective_prev - 1

        gap = effective_growth - demand_growth[year]
        utilization *= (1 + demand_growth[year]) / (1 + effective_growth)

        rows.append({
            "year": year,
            "fleet_start": fleet,
            "delivered": delivered,
            "scrapping": scrapping[year],
            "fleet_end": fleet_end,
            "supply_growth": supply_growth,
            "absorbed": absorbed,
            "eff_supply_growth": effective_growth,
            "demand_growth": demand_growth[year],
            "gap": gap,
            "utilization_idx": utilization,
        })

        fleet = fleet_end
        effective_prev = effective_end

    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# Manual test: run `python model.py`
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    import data
    import data_scrapping as ds

    FALLBACK_DEMAND = 0.03   # placeholder until Req 2 delivers real numbers

    drewry_years = [y for y in sorted(data.DREWRY_NET_GROWTH)
                    if data.DELIVERIES_GROSS.get(y) is not None]
    years = drewry_years + [2030]   # 2030 = ESTIMATE, no Drewry benchmark
    deliveries = {y: data.DELIVERIES_GROSS[y] for y in drewry_years}
    deliveries[2030] = data.ESTIMATES_2030["deliveries_mid"]

    demand = {}
    for y in years:
        value = data.DEMAND_GROWTH_PLACEHOLDER.get(y)
        if value is None:
            print(f"WARNING: no demand growth for {y}, using {FALLBACK_DEMAND:.0%} placeholder")
            value = FALLBACK_DEMAND
        demand[y] = value

    # 1) Cross-check: scrapping used in the base scenario vs scrapping implied by Drewry
    implied = implied_scrapping(
        data.FLEET_START_2026, {y: deliveries[y] for y in drewry_years},
        {y: data.DREWRY_NET_GROWTH[y] for y in drewry_years})
    base = {y: ds.SCRAPPING_SCENARIOS["base"][y] for y in years}
    print("=== Cross-check: base scrapping vs scrapping implied by Drewry net growth ===")
    print(cross_check_scrapping({y: base[y] for y in drewry_years}, implied).round(2).to_string(index=False))

    # 2) Three scrapping scenarios, Suez returns in 2028, capped by the 4.3m pool
    print("\n=== Scrapping scenarios (Suez returns 2028) ===")
    for name, scen in ds.SCRAPPING_SCENARIOS.items():
        scrap = cap_scrapping({y: scen[y] for y in years},
                              ds.OLD_FLEET_POOL["built_2005_or_earlier"])
        result = run_model(data.FLEET_START_2026, deliveries, scrap, demand,
                           suez_return_year=2028, suez_release=ds.SUEZ_RELEASE_TAYLOR)
        print(f"\n--- scrapping: {name} ---")
        print(result.round(3).to_string(index=False))

    # 3) Sensitivity to Suez timing and slippage (base scrapping)
    print("\n=== Final-year gap and utilization index (base scrapping) ===")
    scrap = cap_scrapping(base, ds.OLD_FLEET_POOL["built_2005_or_earlier"])
    for label, suez_year, slip in [("Suez never",          None, 0.0),
                                   ("Suez 2028",           2028, 0.0),
                                   ("Suez 2027",           2027, 0.0),
                                   ("Suez 2027 + slip 15%", 2027, 0.15)]:
        r = run_model(data.FLEET_START_2026, deliveries, scrap, demand,
                      suez_return_year=suez_year, suez_release=ds.SUEZ_RELEASE_TAYLOR,
                      slippage_rate=slip).iloc[-1]
        print(f"{label:<22} gap {r['gap']:+.1%}   utilization index {r['utilization_idx']:.1f}")
    # 4) How much does the 2030 delivery ESTIMATE matter? (base scrapping, Suez 2028)
    print("\n=== 2030 deliveries: low / mid / high (base scrapping, Suez 2028) ===")
    for label in ("low", "mid", "high"):
        d = dict(deliveries)
        d[2030] = data.ESTIMATES_2030[f"deliveries_{label}"]
        r = run_model(data.FLEET_START_2026, d, scrap, demand,
                      suez_return_year=2028, suez_release=ds.SUEZ_RELEASE_TAYLOR).iloc[-1]
        print(f"2030 deliveries {label:<5} {d[2030]:.2f}   gap {r['gap']:+.1%}   utilization index {r['utilization_idx']:.1f}")
