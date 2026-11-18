"""simulate.py - Monte Carlo around model.run_model.

Every distribution below is an ESTIMATE (my own assumption, reason in the comment).
gap > 0 means overcapacity: BAD for carriers. So for the carriers' view
    optimistic = P10 of gap (tight market), base = P50, downside = P90.

Structure (so charts.py can reuse the same distributions):
    draw_scalars(rng) -> 7 random numbers   (the only place with distributions)
    build_inputs(s)   -> inputs for run_model
    run_inputs(x)     -> run_model result
"""

import numpy as np
import pandas as pd

import data
import data_scrapping as ds
import model

YEARS = (2027, 2028, 2029, 2030)
N_RUNS = 5000
SEED = 42

# ESTIMATE: Drewry CF Issue 3 (30 Sep 2026) assumes return from Jul-Aug 2026 and 80% of the
#   pre-crisis level from Feb 2027 (summary); but Linerlytica still counts ~250 ships on Cape
#   routes (Sep 2026) -> most weight on 2027-28, 10% for "never" (9999).
SUEZ_YEARS = [2027, 2028, 2029, 9999]
SUEZ_P = [0.30, 0.40, 0.20, 0.10]

# ESTIMATE: capacity released when Suez returns, triangular (low, mode, high). Sources disagree:
#   1.6 Taylor | 1.7-2.4 = 5-7% of the fleet (Req 3 tab) | 2.5 (Req 4 tab) | 3.5 Linerlytica is
#   another concept (fleet on the Cape route). Mode 2.0 = middle of the sources, up from 1.6.
SUEZ_RELEASE_RANGE = (1.0, 2.0, 2.5)

# ESTIMATE, TODO check the status of the Hormuz closure: BIMCO runs "closed" and "open"
#   (ship demand 2027: 0.5-2.5% vs 2.5-4.5%, medians 1.5% vs 3.5%) -> 2 pp lower demand in
#   2027 when closed. The probability has no source: closed since 28 Feb 2026, so 30%.
P_HORMUZ_CLOSED = 0.30
HORMUZ_DEMAND_HIT_2027 = -0.02


def _interp(u, low, base, high):
    """u in [0, 1]: 0 -> low, 0.5 -> base, 1 -> high (piecewise linear)."""
    return low + (base - low) * 2 * u if u < 0.5 else base + (high - base) * 2 * (u - 0.5)


def draw_scalars(rng):
    """Draw the random numbers of ONE run. The order of the draws must not change."""
    suez_year = int(rng.choice(SUEZ_YEARS, p=SUEZ_P))
    # ESTIMATE: BIMCO expects gradual normalisation -> share of the release in the return year
    suez_share = rng.uniform(0.3, 1.0)
    suez_release = rng.triangular(*SUEZ_RELEASE_RANGE)

    # Demand: Drewry Issue 2 + ONE shock shared by all years (a weak year stays weak)
    # ESTIMATE: sigma 1 pp ~ gap between Drewry Issue 1 and Issue 2 (0.6-1.2 pp per year)
    shock = rng.normal(0, 0.01)

    # Scrapping: one u for all years (low scrapping this year -> low next year too)
    # CORRELATION, ESTIMATE: if Suez returns early, effective supply jumps, rates fall,
    #   old ships go to the yards -> push u up by 0.2
    u = rng.uniform()
    if suez_year <= 2028:
        u = min(1.0, u + 0.2)

    # Slippage: no source for this cycle, so uniform over the ESTIMATE range
    slippage = rng.uniform(*ds.SLIPPAGE_RATE_RANGE)

    # Deliveries 2030: triangular over the ESTIMATES_2030 range (2027-29 fixed, Alphaliner)
    est = data.ESTIMATES_2030
    del_2030 = rng.triangular(est["deliveries_low"], est["deliveries_mid"], est["deliveries_high"])

    # drawn last so the draws above keep their order
    hormuz_closed = int(rng.uniform() < P_HORMUZ_CLOSED)

    return dict(suez_year=suez_year, suez_share=suez_share, suez_release=suez_release,
                shock=shock, u=u, slippage=slippage, del_2030=del_2030, hormuz_closed=hormuz_closed)


def build_inputs(s):
    demand = {y: data.DEMAND_GROWTH_PLACEHOLDER[y] + s["shock"] for y in YEARS}
    if s["hormuz_closed"]:
        demand[2027] += HORMUZ_DEMAND_HIT_2027
    scrapping = {y: _interp(s["u"], *(ds.SCRAPPING_SCENARIOS[k][y] for k in ("low", "base", "high")))
                 for y in YEARS}
    deliveries = {y: data.DELIVERIES_GROSS[y] for y in (2027, 2028, 2029)}
    deliveries[2030] = s["del_2030"]
    return dict(deliveries=deliveries, scrapping=scrapping, demand=demand, slippage=s["slippage"],
                suez_year=s["suez_year"], suez_share=s["suez_share"], suez_release=s["suez_release"])


def run_inputs(x):
    scrap = model.cap_scrapping(x["scrapping"], ds.OLD_FLEET_POOL["built_2005_or_earlier"])
    return model.run_model(data.FLEET_START_2026, x["deliveries"], scrap, x["demand"],
                           suez_return_year=x["suez_year"], suez_release=x["suez_release"],
                           suez_first_year_share=x["suez_share"], slippage_rate=x["slippage"])


def one_run(rng):
    return run_inputs(build_inputs(draw_scalars(rng)))


def run_all(n_runs=N_RUNS, seed=SEED):
    """Returns two arrays (n_runs x years): gap and utilization index."""
    rng = np.random.default_rng(seed)
    gap = np.empty((n_runs, len(YEARS)))
    util = np.empty_like(gap)
    for i in range(n_runs):
        r = one_run(rng)
        gap[i] = r["gap"].to_numpy()
        util[i] = r["utilization_idx"].to_numpy()
    return gap, util


def fan(arr):
    """P10 / P50 / P90 per year."""
    return pd.DataFrame(np.percentile(arr, [10, 50, 90], axis=0).T,
                        index=YEARS, columns=["P10", "P50", "P90"])


if __name__ == "__main__":
    gap, util = run_all()

    # self-checks: no NaN, percentiles ordered, same seed -> same result
    assert not np.isnan(gap).any() and not np.isnan(util).any()
    g, u = fan(gap), fan(util)
    assert (g["P10"] <= g["P50"]).all() and (g["P50"] <= g["P90"]).all()
    assert np.allclose(run_all(50, SEED)[0], gap[:50])

    print(f"{N_RUNS} runs, seed {SEED}\n")
    print("Supply-demand gap (> 0 = overcapacity). P10 = optimistic, P50 = base, P90 = downside")
    print((g * 100).round(1).to_string())
    print("\nUtilization index (start of 2027 = 100)")
    print(u.round(1).to_string())

    out = pd.concat({"gap": g, "utilization_idx": u}, axis=1)
    out.to_csv("fan_chart.csv")
    print("\nSaved fan_chart.csv")
