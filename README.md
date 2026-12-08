# container-scenarios

Supply-demand scenarios for container shipping overcapacity, 2027-2030.
Part of the course *Connecting the World Across Oceans* (KLU / Hapag-Lloyd), Topic 2:
**Overcapacity in container shipping**, Requirement 6 (three scenarios through 2030).

## Question

Will the orderbook (about 15 m TEU, 44% of the active fleet) push the market into overcapacity,
and how bad can it get? The project builds three scenarios (optimistic, base, downside) from a
driver-based model plus a Monte Carlo simulation.

"Optimistic" is the **carriers' view**: a tight market with little overcapacity.

## Method

1. **Deterministic model** (`model.py`): fleet + deliveries - scrapping, minus capacity absorbed by
   the Cape route, compared with demand growth. Output per year: supply growth, demand growth,
   gap (> 0 = overcapacity) and a utilization index.
2. **Validation** (`validate.py`): consistency checks between data sources (units, gross vs net,
   cross-source gaps, physical limits, model vs Drewry / BIMCO / Alphaliner).
3. **Monte Carlo** (`simulate.py`): distributions on demand, scrapping, slippage, Suez return
   year and 2030 deliveries, with correlations (for example Suez returns early -> more scrapping).
   5,000 runs give P10 / P50 / P90 per year.
4. **Charts** (`charts.py`): fan chart and tornado charts (sensitivity).

No ARIMA / LSTM forecasting: little data, dominated by geopolitical events, hard to defend.

## Files

| File | Purpose |
|---|---|
| `data.py` | Req 1 inputs: fleet, orderbook, delivery schedule, demand, Drewry / BIMCO / Alphaliner benchmarks, carrier table |
| `data_scrapping.py` | Scrapping history and forecasts, old-fleet pool, slippage, Suez / Hormuz inputs |
| `model.py` | `run_model` and helpers; `python model.py` prints a demo |
| `validate.py` | Consistency checks, prints OK / WARN / FAIL |
| `simulate.py` | Monte Carlo around `run_model`; writes `fan_chart.csv` |
| `robustness.py` | Plausibility tests vs published numbers, rank sensitivity (PRCC), assumption sweep, reverse stress test |
| `charts.py` | Writes `charts/fan_chart.png`, `charts/tornado_2028.png`, `charts/tornado_2030.png` |
| `ASSUMPTIONS.md` | Every assumption, derived number, rejected source and open question |

Every value in the data files carries a label: **SOURCE** (published, with name and date),
**DERIVED** (calculated from sourced numbers) or **ESTIMATE** (my own assumption, reason given).
Missing numbers stay `None` with a `# TODO`.

## Run

Python 3.11+ with `numpy`, `pandas` and `matplotlib`.

```bash
pip install numpy pandas matplotlib
python validate.py     # data checks
python model.py        # deterministic demo
python simulate.py     # Monte Carlo, writes fan_chart.csv
python charts.py       # writes charts/*.png
```

## Current output (18 Nov 2026, seed 42; changes whenever an input changes)

Gap = supply growth minus demand growth, in percentage points per year. P10 = optimistic,
P50 = base, P90 = downside.

| Year | P10 | P50 | P90 |
|---|---|---|---|
| 2027 | +1.9 | +5.7 | +9.4 |
| 2028 | +7.1 | +10.5 | +14.0 |
| 2029 | +4.1 | +7.4 | +10.8 |
| 2030 | -1.6 | +1.9 | +5.3 |

Overcapacity peaks in 2028 (5.98 m TEU of deliveries) and fades by 2030. Slippage, demand
uncertainty, Suez and Hormuz inputs were calibrated on published data on 18 Nov 2026
(`ASSUMPTIONS.md` E4, E7-E10). `python robustness.py` runs plausibility, sensitivity and
reverse-stress tests: the peak-2028 conclusion holds in all 14 assumption variants.

## Limits

- Not modelled: port congestion and vessel delays (if they ease, supply rises further: the fan chart
  is probably too tight), Hormuz effects after 2027, slow steaming, carrier consolidation, new orders
  after Oct 2026.
- 2030 deliveries and slippage are estimates without a direct source.
- Demand is one base path (Drewry); no official low / high.
- The tornado ranking depends on the ranges I chose in `simulate.py` (all ESTIMATE).
- Some figures come from a research summary and still need to be checked against the original
  articles (see the box at the top of `ASSUMPTIONS.md`).

## Data policy

Student project for a university course, not investment or business advice. The results are a
simulation under stated assumptions, not a forecast. Numbers come from public articles and reports,
summarised by the author with a source for each; no paid-database extracts are included.

## License

Code: MIT, see `LICENSE`. Cited figures remain the property of their original sources.
