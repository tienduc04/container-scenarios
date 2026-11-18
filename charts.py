"""charts.py - Fan chart and tornado chart. Run: python charts.py  (writes charts/*.png)

Colors: slots 1-2 of the validated reference categorical palette, light mode.
"""

import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import simulate as sim

SURFACE, INK, INK2, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e6e5e1"
BLUE, ORANGE = "#2a78d6", "#eb6834"
OUT = "charts"


def _style(ax):
    ax.set_facecolor(SURFACE)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(GRID)
    ax.tick_params(colors=INK2, labelsize=10)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


# ---------------------------------------------------------------------------
# Fan chart
# ---------------------------------------------------------------------------
def fan_chart(gap, path):
    f = sim.fan(gap) * 100                        # pp of growth
    years = list(f.index)
    peak = f["P50"].idxmax()

    fig, ax = plt.subplots(figsize=(8, 4.8), facecolor=SURFACE)
    _style(ax)
    ax.fill_between(years, f["P10"], f["P90"], color=BLUE, alpha=0.2, linewidth=0, label="P10-P90 range")
    ax.plot(years, f["P50"], color=BLUE, linewidth=2, marker="o", markersize=8,
            markerfacecolor=BLUE, markeredgecolor=SURFACE, markeredgewidth=2, label="P50 (base)")
    ax.axhline(0, color=INK2, linewidth=1)
    ax.text(years[0] - 0.15, 0.35, "balanced market (gap = 0)", color=INK2, fontsize=9)

    for col, name in (("P90", "downside"), ("P50", "base"), ("P10", "optimistic")):
        ax.annotate(f"{col} {name}  {f.loc[years[-1], col]:+.1f}", (years[-1], f.loc[years[-1], col]),
                    xytext=(10, 0), textcoords="offset points", va="center", color=INK2, fontsize=10)
    ax.annotate(f"{f.loc[peak, 'P50']:+.1f}", (peak, f.loc[peak, "P50"]), xytext=(0, 10),
                textcoords="offset points", ha="center", color=INK, fontsize=10, fontweight="bold")

    ax.set_xlim(years[0] - 0.3, years[-1] + 1.4)
    ax.set_xticks(years)
    ax.set_ylabel("Supply growth minus demand growth (pp per year)", color=INK2, fontsize=10)
    fig.suptitle(f"Overcapacity peaks in {peak} and fades to {f.loc[years[-1], 'P50']:+.1f} pp by {years[-1]}",
                 x=0.07, ha="left", color=INK, fontsize=14, fontweight="bold")
    ax.legend(loc="upper right", frameon=False, labelcolor=INK2, fontsize=10)
    fig.text(0.07, 0.015, f"{sim.N_RUNS:,} simulation runs. Gap > 0: supply grows faster than demand. "
             "Optimistic = tight market (carriers' view).", color=INK2, fontsize=8.5)
    fig.tight_layout(rect=(0, 0.03, 1, 0.95))
    fig.savefig(path, dpi=200, facecolor=SURFACE)
    plt.close(fig)


# ---------------------------------------------------------------------------
# Tornado chart: one input at a time at the P10 / P90 of ITS distribution, rest at the median
# ---------------------------------------------------------------------------
def _suez_ppf(q):
    cum = np.round(np.cumsum(sim.SUEZ_P), 9)      # rounding: 0.3 + 0.4 + 0.2 must reach 0.9
    return sim.SUEZ_YEARS[int(np.argmax(cum >= q))]


def _metric(s, year):
    """Gap of one year in pp. One year per chart on purpose: the average over 2027-30 hides
    Suez timing (it only moves the gap between years) and the peak year hides 2030 deliveries."""
    return sim.run_inputs(sim.build_inputs(s)).set_index("year").loc[year, "gap"] * 100


def _fmt_scrap(s):
    return f"{sum(sim.build_inputs(s)['scrapping'].values()):.1f}m"


DRIVERS = [  # key, label, formatter of the input value
    ("shock", "Demand growth shift (all years)", lambda s: f"{s['shock'] * 100:+.1f} pp"),
    ("u", "Scrapping 2027-30 (cumulative)", _fmt_scrap),
    ("slippage", "Delivery slippage (2028 rate shown)",
     lambda s: f"{sim.build_inputs(s)['slippage'][2028]:.0%}"),
    ("suez_year", "Suez return year", lambda s: "never" if s["suez_year"] == 9999 else str(s["suez_year"])),
    ("suez_share", "Share of Suez release in return year", lambda s: f"{s['suez_share']:.0%}"),
    ("suez_release", "Capacity absorbed by Cape route", lambda s: f"{s['suez_release']:.1f}m"),
    ("del_2030", "Deliveries 2030", lambda s: f"{s['del_2030']:.1f}m"),
    ("hormuz_closed", "Hormuz closure (2027 demand only)", lambda s: "closed" if s["hormuz_closed"] else "open"),
]


def tornado_data(year, n=2000, seed=sim.SEED):
    rng = np.random.default_rng(seed)
    d = pd.DataFrame([sim.draw_scalars(rng) for _ in range(n)])
    base = {k: float(d[k].median()) for k in d}
    lo = {k: float(d[k].quantile(0.1)) for k in d}
    hi = {k: float(d[k].quantile(0.9)) for k in d}
    base["suez_year"], lo["suez_year"], hi["suez_year"] = _suez_ppf(0.5), _suez_ppf(0.1), _suez_ppf(0.9)

    b = _metric(base, year)
    rows = []
    surprise = (f"noise_{year}", f"Demand surprise in {year} only", lambda s: f"{s[f'noise_{year}'] * 100:+.1f} pp")
    for key, label, fmt in DRIVERS + [surprise]:
        s_lo, s_hi = dict(base, **{key: lo[key]}), dict(base, **{key: hi[key]})
        rows.append(dict(label=label, m_lo=_metric(s_lo, year), m_hi=_metric(s_hi, year),
                         t_lo=fmt(s_lo), t_hi=fmt(s_hi)))
    rows.sort(key=lambda r: abs(r["m_hi"] - r["m_lo"]), reverse=True)
    return b, rows


def tornado_chart(year, path):
    b, rows = tornado_data(year)
    assert all(np.isfinite([r["m_lo"], r["m_hi"]]).all() for r in rows)
    assert [abs(r["m_hi"] - r["m_lo"]) for r in rows] == sorted(
        [abs(r["m_hi"] - r["m_lo"]) for r in rows], reverse=True)

    fig, ax = plt.subplots(figsize=(8.6, 4.8), facecolor=SURFACE)
    _style(ax)
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    shown = [r for r in rows if abs(r["m_hi"] - r["m_lo"]) >= 0.05]     # flat rows would only stack labels
    flat = [r["label"] for r in rows if r not in shown]
    for i, r in enumerate(shown):
        # two thin bars per row (P10 above, P90 below) so they never cover each other
        for off, m, t, color in ((-0.15, r["m_lo"], r["t_lo"], BLUE), (0.15, r["m_hi"], r["t_hi"], ORANGE)):
            ax.barh(i + off, m - b, left=b, height=0.26, color=color)
            ax.annotate(t, (m, i + off), xytext=(5 if m >= b else -5, 0), textcoords="offset points",
                        ha="left" if m >= b else "right", va="center", color=INK2, fontsize=9)
    ax.axvline(b, color=INK2, linewidth=1)
    ax.set_yticks(range(len(shown)))
    ax.set_yticklabels([r["label"] for r in shown], color=INK, fontsize=10)
    ax.invert_yaxis()
    ax.margins(x=0.15)
    ax.set_xlabel(f"Gap in {year} (pp)", color=INK2, fontsize=10)

    top = shown[0]
    fig.suptitle(f"{year} gap, biggest driver: {top['label']} ({abs(top['m_hi'] - top['m_lo']):.1f} pp swing)",
                 x=0.03, ha="left", color=INK, fontsize=13, fontweight="bold")
    ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=BLUE), plt.Rectangle((0, 0), 1, 1, color=ORANGE)],
              labels=["Input at P10 of its distribution", "Input at P90 of its distribution"],
              loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2, frameon=False, labelcolor=INK2, fontsize=9)
    note = f"Line = all inputs at their median ({b:+.1f} pp). One input moves at a time. Gap > 0: overcapacity."
    if flat:
        note += "\nNo effect on this year: " + ", ".join(flat) + "."
    fig.text(0.03, 0.015, note, color=INK2, fontsize=8.5)
    fig.tight_layout(rect=(0, 0.07, 1, 0.94))
    fig.savefig(path, dpi=200, facecolor=SURFACE)
    plt.close(fig)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    gap, _ = sim.run_all()
    fan_chart(gap, f"{OUT}/fan_chart.png")
    peak = sim.fan(gap)["P50"].idxmax()          # peak year of the median path
    names = []
    for year in (peak, sim.YEARS[-1]):
        names.append(f"tornado_{year}.png")
        tornado_chart(year, f"{OUT}/{names[-1]}")
        b, rows = tornado_data(year)
        print(f"\nTornado {year}, base (median inputs): {b:+.2f} pp")
        for r in rows:
            print(f"{r['label']:<40} {r['t_lo']:>8} -> {r['m_lo']:+.2f}   {r['t_hi']:>8} -> {r['m_hi']:+.2f}")
    for name in ["fan_chart.png"] + names:
        assert os.path.getsize(f"{OUT}/{name}") > 10_000
    print(f"\nSaved {OUT}/fan_chart.png and {OUT}/{names[0]}, {OUT}/{names[1]}")
