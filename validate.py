"""validate.py - Consistency checks between data sources. Prints OK / WARN / FAIL.

A FAIL is not always a data error: some are EXPECTED (marked below) and document
why a source was rejected or a model result differs from a benchmark.
"""

import data
import data_scrapping as ds
import model

YEARS = (2027, 2028, 2029)   # years with both gross deliveries and Drewry net growth


def check(name, actual, expected, tol, rel=True):
    gap = (actual - expected) / expected if rel else actual - expected
    status = "OK" if abs(gap) <= tol else "WARN" if abs(gap) <= 2.5 * tol else "FAIL"
    print(f"{status:<5} {name:<45} {actual:.3f} vs {expected:.3f} gap {gap:+.1%}")
    return status


def in_range(name, value, low, high):
    """Physical / unit limit: value must lie in [low, high]."""
    status = "OK" if low <= value <= high else "FAIL"
    print(f"{status:<5} {name:<45} {value:.3f} in [{low}, {high}]")
    return status


# ---------------------------------------------------------------------------
# Group 1: internal arithmetic
# ---------------------------------------------------------------------------
def checks_arithmetic():
    print("\n-- Group 1: arithmetic --")
    check("orderbook ratio", data.ORDERBOOK_TOTAL / data.FLEET_START_2026, data.ORDERBOOK_RATIO, tol=0.01, rel=False)

    for c in data.CARRIERS:   # ob_ratio in the table is rounded to 1%
        check(f"carrier ratio {c['carrier']}", c["orderbook_teu"] / c["fleet_teu"], c["ob_ratio"], tol=0.01, rel=False)

    top11 = sum(c["orderbook_teu"] for c in data.CARRIERS) / 1e6   # TEU -> m TEU
    in_range("top-11 orderbook <= total (m TEU)", top11, 0, data.ORDERBOOK_TOTAL)


# ---------------------------------------------------------------------------
# Group 2: cross-source
# ---------------------------------------------------------------------------
def checks_cross_source():
    print("\n-- Group 2: cross-source --")
    # Baseline = Alphaliner. Other databases/dates: gaps are a range, not errors.
    check("orderbook Linerlytica Sep vs Alphaliner Oct", data.ORDERBOOK_LINERLYTICA["teu"], data.ORDERBOOK_TOTAL, tol=0.10)
    check("orderbook 16.2 (Taylor) vs Alphaliner", data.ORDERBOOK_OTHER["Taylor_2026"], data.ORDERBOOK_TOTAL, tol=0.10)
    check("orderbook BIMCO vs Alphaliner", ds.ORDERBOOK_BY_SOURCE["BIMCO_Sep2026"], data.ORDERBOOK_TOTAL, tol=0.10)
    check("deliveries 2027-28 Alphaliner Jul vs Oct", sum(data.ALPHALINER_JUL2026.values()), sum(data.DELIVERIES_GROSS[y] for y in (2027, 2028)), tol=0.10)
    check("deliveries 2027-28 older Alphaliner 8.5 vs Oct", data.ALPHALINER_2027_28["teu"], sum(data.DELIVERIES_GROSS[y] for y in (2027, 2028)), tol=0.10)
    check("deliveries 2026 Linerlytica vs Alphaliner", ds.DELIVERIES_2026_GROSS["Linerlytica_via_Ti"], data.DELIVERIES_GROSS[2026], tol=0.10)
    # Capacity released by Suez: Taylor 1.6 vs team figures. Different definitions, a gap is expected.
    cape = sum(data.DISRUPTIONS_REQ3["cape_share_of_capacity"]) / 2 * data.FLEET_START_2026   # mid of 5-7% of fleet
    check("Suez release: Taylor vs Req 3 (Cape 5-7%)", data.SUEZ_RETURN_RELEASE, cape, tol=0.15)
    check("Suez release: Taylor vs Req 4 (Akib 2.5)", data.SUEZ_RETURN_RELEASE, data.CAPE_RELEASE_AKIB, tol=0.15)
    check("demand 2026: legacy 3.1% vs Drewry Issue 2", data.DREWRY_THROUGHPUT_GROWTH[2026], data.DREWRY_THROUGHPUT_ISSUE2[2026], tol=0.01, rel=False)
    # Orderbook identity: start + orders - now = delivered YTD. Compare with Braemar YTD.
    delivered = data.ORDERBOOK_START_2026 + data.ORDERS_2026[1] - data.ORDERBOOK_TOTAL
    check("deliveries YTD: orderbook identity vs Braemar", delivered, data.DELIVERIES_2026_YTD, tol=0.05)
    in_range("deliveries YTD <= full year 2026", data.DELIVERIES_2026_YTD, 0, data.DELIVERIES_GROSS[2026])
    check("orderbook ratio start of year (Alphaliner)", data.ORDERBOOK_START_2026 / 33.257, 0.341, tol=0.01, rel=False)
    check("scrapping record BIMCO vs Alphaliner", ds.SCRAPPING_RECORD_BIMCO, ds.SCRAPPING_ACTUAL[2016], tol=0.10)

    # Same value stored in two places: must be identical (tol 0)
    check("Suez release data.py vs data_scrapping.py", data.SUEZ_RETURN_RELEASE, ds.SUEZ_RELEASE_TAYLOR, tol=0.0)
    # Drewry 2026 scrapping: Seatrade says "more than 0.40" (a floor), Loadstar says 0.45
    in_range("Drewry 2026 scrapping Loadstar >= Seatrade floor", data.SCRAPPING[2026], ds.SCRAPPING_FORECAST["Drewry_Jan2026_for_2026"], 1.0)


# ---------------------------------------------------------------------------
# Group 3: physical limits and units
# ---------------------------------------------------------------------------
def checks_physical():
    print("\n-- Group 3: physical limits and units --")
    deliveries = {y: data.DELIVERIES_GROSS[y] for y in YEARS}
    implied = model.implied_scrapping(data.FLEET_START_2026, deliveries, {y: data.DREWRY_NET_GROWTH[y] for y in YEARS})
    for y in YEARS:   # EXPECTED FAIL for 2028 (1.43 > record): see open issue #1
        in_range(f"implied scrapping {y} (Drewry)", implied[y], 0, model.RECORD_ANNUAL_SCRAPPING)

    for name, scen in ds.SCRAPPING_SCENARIOS.items():
        in_range(f"scenario '{name}' max yearly scrapping", max(scen.values()), 0, model.RECORD_ANNUAL_SCRAPPING)
        in_range(f"scenario '{name}' cumulative scrapping", sum(scen.values()), 0, ds.OLD_FLEET_POOL["built_2005_or_earlier"])

    in_range("fleet start (m TEU)", data.FLEET_START_2026, 20, 60)
    for y, v in data.DELIVERIES_GROSS.items():
        if v is not None:
            in_range(f"gross deliveries {y} (m TEU)", v, 0, 10)
    for y, v in data.DEMAND_GROWTH_PLACEHOLDER.items():   # catches 9 typed instead of 0.09
        in_range(f"demand growth {y}", v, -0.2, 0.3)
    for y, v in data.DREWRY_NET_GROWTH.items():
        in_range(f"Drewry net growth {y}", v, -0.2, 0.3)
    for y, (lo, hi) in ds.SLIPPAGE_BY_YEAR.items():
        in_range(f"slippage {y} low", lo, 0, 0.5)
        in_range(f"slippage {y} high", hi, lo, 0.5)
    in_range("carrier fleet_teu in TEU, not m TEU", min(c["fleet_teu"] for c in data.CARRIERS), 1000, 1e8)


# ---------------------------------------------------------------------------
# Group 4: model vs benchmarks
# ---------------------------------------------------------------------------
def checks_model():
    print("\n-- Group 4: model vs Drewry / BIMCO --")
    deliveries = {y: data.DELIVERIES_GROSS[y] for y in YEARS}
    base = ds.SCRAPPING_SCENARIOS["base"]
    scrap = model.cap_scrapping({y: base[y] for y in YEARS}, ds.OLD_FLEET_POOL["built_2005_or_earlier"])
    demand = {y: data.DEMAND_GROWTH_PLACEHOLDER[y] for y in YEARS}
    result = model.run_model(data.FLEET_START_2026, deliveries, scrap, demand,
                             suez_return_year=2028, suez_release=ds.SUEZ_RELEASE_TAYLOR).set_index("year")

    # Supply growth in pp. Model starts from 34.5 at the start of 2027 (approximation, open issue #4)
    for y in YEARS:
        check(f"supply growth {y}: model vs Drewry", result.loc[y, "supply_growth"], data.DREWRY_NET_GROWTH[y], tol=0.01, rel=False)
    check("supply growth 2027: model vs BIMCO", result.loc[2027, "supply_growth"], data.BIMCO_FLEET_GROWTH[2027], tol=0.01, rel=False)
    # Same database as the delivery schedule (Alphaliner): should match closely
    for y, g in data.ALPHALINER_FLEET_GROWTH.items():
        check(f"supply growth {y}: model vs Alphaliner", result.loc[y, "supply_growth"], g, tol=0.01, rel=False)

    # 2030 triangulation: Drewry net growth 3.2% x fleet end 2029 + base scrapping = implied gross 2030
    implied_2030 = result.loc[2029, "fleet_end"] * data.DREWRY_NET_GROWTH_ISSUE2[2030] + base[2030]
    check("deliveries 2030: ESTIMATE mid vs Drewry-implied", data.ESTIMATES_2030["deliveries_mid"], implied_2030, tol=0.15)

    # Timing test (open issue #1): Drewry's net growth + base scrapping imply a gross total
    # close to the delivery schedule even when single years differ -> slippage between years
    implied = model.implied_scrapping(data.FLEET_START_2026, deliveries, {y: data.DREWRY_NET_GROWTH[y] for y in YEARS})
    implied_gross = sum(deliveries[y] - implied[y] + base[y] for y in YEARS)
    check("gross 2027-29: implied by Drewry vs schedule", implied_gross, sum(deliveries.values()), tol=0.05)


def main():
    checks_arithmetic()
    checks_cross_source()
    checks_physical()
    checks_model()


if __name__ == "__main__":
    main()
