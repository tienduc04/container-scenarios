"""robustness.py - Plausibility tests of the model results against published numbers.

Run: python robustness.py

This is NOT a historical backtest (no clean yearly series of fleet growth, trade growth and
market outcome could be sourced yet, see the end of the output). It tests whether the results
are consistent with what others published and with what is physically plausible.
"""

import contextlib
from unittest import mock

import numpy as np
import pandas as pd

import data
import data_scrapping as ds
import simulate as sim

N = 2000
YEARS = sim.YEARS


def collect(n=N, seed=sim.SEED):
    """Run the Monte Carlo and return arrays (n x years) in pp for the columns of run_model."""
    rng = np.random.default_rng(seed)
    runs = [sim.one_run(rng).set_index("year") for _ in range(n)]
    return {c: np.array([r[c].to_numpy() for r in runs]) * 100
            for c in ("supply_growth", "eff_supply_growth", "demand_growth", "gap")}


def pct(a, q):
    return np.percentile(a, q, axis=0)


def line(status, text):
    print(f"{status:<5} {text}")


def test_hindcast_2026():
    print("\n-- T1: supply identity hindcast 2026 (fleet start + deliveries - scrapping) --")
    fleet_start = 33.257    # SOURCE: Alphaliner Jan 2026 via NTG newsletter (10 Feb 2026), m TEU
    deliveries = data.DELIVERIES_GROSS[2026]
    for scrap, why in ((0.04, "Braemar YTD (research summary)"),
                       (ds.SCRAPPING_FORECAST["BIMCO_Sep2026_for_2026"], "BIMCO forecast")):
        growth = (deliveries - scrap) / fleet_start * 100
        ref = data.BIMCO_FLEET_GROWTH[2026] * 100
        line("OK" if abs(growth - ref) <= 0.5 else "WARN",
             f"2026 fleet growth {growth:.1f}% with scrapping {scrap:.2f} ({why}) vs BIMCO {ref:.1f}%")


def test_coverage(res):
    print("\n-- T2: do published fleet-growth forecasts fall inside the model's P10-P90? --")
    lo, hi = pct(res["supply_growth"], 10), pct(res["supply_growth"], 90)
    published = [
        ("BIMCO", 2027, data.BIMCO_FLEET_GROWTH[2027]),
        ("Alphaliner Oct 2026", 2027, data.ALPHALINER_FLEET_GROWTH[2027]),
        ("Alphaliner Oct 2026", 2028, data.ALPHALINER_FLEET_GROWTH[2028]),
    ]
    published += [("Drewry (Portnews)", y, v) for y, v in data.DREWRY_NET_GROWTH.items()]
    published += [("Drewry Issue 2", y, v) for y, v in data.DREWRY_NET_GROWTH_ISSUE2.items() if y in YEARS]
    inside = 0
    for src, year, v in published:
        i = YEARS.index(year)
        ok = lo[i] <= v * 100 <= hi[i]
        inside += ok
        line("OK" if ok else "NOTE", f"{src:<20} {year}: {v * 100:5.1f}%  model P10-P90 {lo[i]:5.1f} to {hi[i]:5.1f}")
    print(f"      {inside} of {len(published)} inside (an 80% band would hold about 8 of 10 if well calibrated)")


def test_drewry_gap(res):
    print("\n-- T3: Drewry's own gap (net fleet growth - throughput growth, Issue 2) vs model gap before Suez --")
    nominal = res["supply_growth"] - res["demand_growth"]
    lo, hi = pct(nominal, 10), pct(nominal, 90)
    for i, y in enumerate(YEARS):
        d = (data.DREWRY_NET_GROWTH_ISSUE2[y] - data.DREWRY_THROUGHPUT_ISSUE2[y]) * 100
        status = "OK" if lo[i] <= d <= hi[i] else "NOTE"
        line(status, f"{y}: Drewry {d:+5.1f} pp   model P10-P90 {lo[i]:+5.1f} to {hi[i]:+5.1f}")
    print("      Drewry's deliveries already include slippage, so it sits below the model in 2028-29.")


def test_break_even(res):
    print("\n-- T4: demand growth that would be needed to close the gap (median effective supply growth) --")
    # SOURCE: container trade growth per year, UNCTAD Review of Maritime Transport 2011-2017 (web search snippets, verify)
    history = {2010: 13.1, 2011: 7.1, 2012: 3.2, 2015: 1.2, 2016: 3.1}
    best_year, best = max(history.items(), key=lambda kv: kv[1])
    med = pct(res["eff_supply_growth"], 50)
    for i, y in enumerate(YEARS):
        status = "OK" if med[i] <= best else "NOTE"
        line(status, f"{y}: needs {med[i]:5.1f}% demand growth to balance; best year in the sample: {best:.1f}% ({best_year}, the 2010 rebound after 2009)")
    print("      NOTE = closing the gap through demand alone would beat the best year of the sample.")


def test_yard_capacity():
    print("\n-- T5: can the yards deliver the schedule? (gross deliveries vs the best year known) --")
    best = 2.1    # Req 1 file: ~2.1m TEU in 2025 (source: Linerlytica / Clarksons via Ti, not opened). UNCTAD: record 1.68 in 2015
    for y in (2027, 2028, 2029):
        v = data.DELIVERIES_GROSS[y]
        line("OK" if v / best <= 1.5 else "NOTE", f"{y}: {v:.2f}m TEU = {v / best:.1f}x the best year known ({best}m, 2025)")
    print("      2028 at about 2.8x is a strong argument for slippage (Drewry assumes it already).")


def _draws(n=N, seed=sim.SEED):
    """n sets of random inputs and the resulting gap (pp) per year."""
    rng = np.random.default_rng(seed)
    s = [sim.draw_scalars(rng) for _ in range(n)]
    gap = np.array([sim.run_inputs(sim.build_inputs(x))["gap"].to_numpy() for x in s]) * 100
    return pd.DataFrame(s), gap


def test_rank_sensitivity(draws, gap):
    print("\n-- T6: rank sensitivity (Spearman and PRCC) vs the tornado --")
    import charts
    X = draws.drop(columns=[]).astype(float)
    for year in (2028, 2030):
        i = YEARS.index(year)
        R = pd.concat([X, pd.Series(gap[:, i], name="gap")], axis=1).rank().corr().to_numpy()
        spearman = R[:-1, -1]
        P = np.linalg.inv(R)
        prcc = -P[:-1, -1] / np.sqrt(np.diag(P)[:-1] * P[-1, -1])   # partial rank correlation
        order = np.argsort(-np.abs(prcc))
        print(f"  gap {year}:   input            Spearman   PRCC")
        for j in order:
            print(f"      {X.columns[j]:<16} {spearman[j]:+8.2f} {prcc[j]:+8.2f}")
        _, rows = charts.tornado_data(year)
        top_t = [r["label"] for r in rows[:3]]
        print(f"      tornado top 3: {top_t}")
        print(f"      PRCC top 3:    {[X.columns[j] for j in order[:3]]}")
    print("      Compare the two top-3 lists above: shared inputs support the ranking, differences need an explanation.")


SWEEP = {   # all values are alternative ESTIMATES, each one a plausible challenge from the audience
    "base": {},
    "Suez all in 2027 (90/5/0/5)": {"SUEZ_P": [0.90, 0.05, 0.0, 0.05]},
    "Suez late (old weights 30/40/20/10)": {"SUEZ_P": [0.30, 0.40, 0.20, 0.10]},
    "demand: old sigma (shared 1 pp, no yearly)": {"SHOCK_SIGMA": 0.01, "YEAR_SIGMA": 0.0},
    "demand: incl. tariff error (shared 2, yearly 3.5)": {"SHOCK_SIGMA": 0.02, "YEAR_SIGMA": 0.035},
    "slippage x0.5": {"slip": 0.5},
    "slippage x1.5": {"slip": 1.5},
    "no slippage": {"slip": 0.0},
    "Hormuz closed 0%": {"P_HORMUZ_CLOSED": 0.0},
    "Hormuz closed 90%": {"P_HORMUZ_CLOSED": 0.9},
    "Suez release: old full diversion 1.0-2.0-2.5": {"SUEZ_RELEASE_RANGE": (1.0, 2.0, 2.5)},
    "Suez release: almost none left 0.1-0.3-0.6": {"SUEZ_RELEASE_RANGE": (0.1, 0.3, 0.6)},
    "TIGHT stack (old Suez, slip x1.5, Hormuz 90%)": {"SUEZ_P": [0.30, 0.40, 0.20, 0.10], "slip": 1.5, "P_HORMUZ_CLOSED": 0.9},
    "LOOSE stack (Suez 2027, slip x0.5, wide demand)": {"SUEZ_P": [0.90, 0.05, 0.0, 0.05], "slip": 0.5, "SHOCK_SIGMA": 0.02, "YEAR_SIGMA": 0.035},
}


def test_assumption_sweep(n=1000):
    print("\n-- T7: sweep of the ESTIMATE assumptions: does 'peak 2028, fading to 2030' survive? --")
    print(f"  {'scenario':<50}{'P50 27':>8}{'28':>7}{'29':>7}{'30':>7}{'P10 28':>8}  verdict")
    base_slip = dict(ds.SLIPPAGE_BY_YEAR)
    for name, ov in SWEEP.items():
        with contextlib.ExitStack() as st:
            for k, v in ov.items():
                if k == "slip":
                    st.enter_context(mock.patch.object(ds, "SLIPPAGE_BY_YEAR",
                                     {y: (min(lo * v, .5), min(hi * v, .5)) for y, (lo, hi) in base_slip.items()}))
                else:
                    st.enter_context(mock.patch.object(sim, k, v))
            g = collect(n)["gap"]
        p50, p10 = pct(g, 50), pct(g, 10)
        peak_ok = YEARS[int(np.argmax(p50))] == 2028
        fades = p50[2] > p50[3] and p50[1] > p50[2]
        over = p10[1] > 0
        verdict = "holds" if peak_ok and fades and over else "BREAKS: " + ", ".join(
            t for t, ok in (("peak not 2028", peak_ok), ("no fade", fades), ("P10 2028 <= 0", over)) if not ok)
        print(f"  {name:<50}{p50[0]:8.1f}{p50[1]:7.1f}{p50[2]:7.1f}{p50[3]:7.1f}{p10[1]:8.1f}  {verdict}")
    print("      holds = peak year of P50 is 2028, P50 falls in 2029 and 2030, and even P10 2028 shows overcapacity.")


def test_reverse_stress(draws):
    print("\n-- T8: reverse stress test: what makes the 2028 gap reach 0? (other inputs at their median) --")
    base = {k: float(draws[k].median()) for k in draws}
    base["suez_year"] = int(draws["suez_year"].median())

    def gap2028(shock=None, scrap=None, slip=None):
        x = sim.build_inputs(dict(base, shock=base["shock"] if shock is None else shock))
        if scrap is not None:
            x["scrapping"] = {y: v * scrap for y, v in x["scrapping"].items()}
        if slip is not None:
            x["slippage"] = {**x["slippage"], 2028: slip}
        return sim.run_inputs(x).set_index("year").loc[2028, "gap"] * 100

    def solve(f, grid):
        v = np.array([f(g) for g in grid])
        k = np.where(np.diff(np.sign(v)) != 0)[0]
        return None if len(k) == 0 else grid[k[0]] + (grid[k[0] + 1] - grid[k[0]]) * v[k[0]] / (v[k[0]] - v[k[0] + 1])

    print(f"  gap 2028 with all inputs at median: {gap2028():+.1f} pp")
    s = solve(lambda g: gap2028(shock=g), np.linspace(-0.02, 0.20, 221))
    print(f"  demand alone: needs a demand shock of {s * 100:+.1f} pp on top of Drewry's path ({(s + data.DREWRY_THROUGHPUT_ISSUE2[2028]) * 100:.1f}% growth)" if s is not None else "  demand alone: never reaches 0 in the tested range")
    s = solve(lambda g: gap2028(scrap=g), np.linspace(0, 15, 151))
    print(f"  scrapping alone: needs {s:.1f}x the base scrapping path" if s is not None else
          "  scrapping alone: never reaches 0 (scrapping is capped by the old-fleet pool, 1.6m TEU)")
    s = solve(lambda g: gap2028(slip=g), np.linspace(0, 0.95, 96))
    print(f"  slippage alone: needs {s:.0%} of the 2028 deliveries pushed to 2029 (model range tops out at {ds.SLIPPAGE_BY_YEAR[2028][1]:.0%})" if s is not None else
          "  slippage alone: never reaches 0")
    print("  combinations (demand shock, scrapping x, 2028 slippage) -> gap 2028:")
    for label, kw in (("demand +2 pp, scrapping at the 'high' scenario (u=1)", dict(shock=0.02)),
                      ("demand +2 pp, slippage 2028 at 30%", dict(shock=0.02, slip=0.30)),
                      ("demand +2 pp, slippage 40%", dict(shock=0.02, slip=0.40)),
                      ("demand +3 pp, slippage 40%", dict(shock=0.03, slip=0.40))):
        if "u=1" in label:
            hi = sim.build_inputs(dict(base, u=1.0, shock=kw["shock"]))
            v = sim.run_inputs(hi).set_index("year").loc[2028, "gap"] * 100
        else:
            v = gap2028(**kw)
        print(f"      {label:<55} {v:+5.1f} pp")
    print("      Reading: if the needed values lie far outside what happened before, 'no overcapacity in 2028' is not a realistic scenario.")


if __name__ == "__main__":
    res = collect()
    test_hindcast_2026()
    test_coverage(res)
    test_drewry_gap(res)
    test_break_even(res)
    test_yard_capacity()
    draws, gap = _draws()
    test_rank_sensitivity(draws, gap)
    test_assumption_sweep()
    test_reverse_stress(draws)
    print("\nNot done: a real historical backtest needs, per year, fleet capacity growth, trade growth and a"
          "\nmarket outcome (freight-rate change or idle-fleet share), all with sources. See ASSUMPTIONS.md.")
