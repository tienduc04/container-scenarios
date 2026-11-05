# CLAUDE.md - Container shipping overcapacity scenarios (Req 6)

Put this file in the repo root (`container-scenarios/`). Read it first, then read the
actual code files, because the student may have changed them since this summary was written
(summary date: 5 Nov 2026).

## How to work with me
- I am learning data analysis / data science. **Guide, review and explain; do not rewrite my code
  wholesale unless I ask.** Point to the exact line, explain why, let me fix it.
- Reply in **Vietnamese**. Keep code, comments and variable names in English.
- Check every time: units (m TEU vs TEU), gross vs net, source and date, SOURCE / ESTIMATE labels.
- Never invent data. Missing numbers stay `None` with a `# TODO`.
- Repo is a **private** GitHub repo (no license). Keep paid-report data out of it: only numbers I
  summarised, each with a source.

## The assignment
- Course: "Connecting the World Across Oceans" (KLU / Hapag-Lloyd, lecturer Rolf). Group of 5 students.
- Topic 2: **Overcapacity in container shipping** - assess the supply-demand outlook for the next 3-5 years.
- Presentation: ~20 min + 10 min Q&A, every member speaks 3-5 min, link theory to real shipping cases.
- The six questions: (1) size and drivers of the orderbook, (2) demand outlook, (3) capacity absorbed by
  longer routings/disruptions, (4) what if disrupted lanes return to normal, (5) carrier responses (fleet
  management, network design, slow steaming, scrapping, consolidation), (6) **three scenarios (optimistic,
  base, downside) through 2030**.
- **My parts:** Req 1 (done, data in `data.py`), **Req 6 (this repo)**, and later the slides
  (interactive web slide deck, not started). Other members deliver Reqs 2-5; I need their numbers as
  low / mid / high with sources.
- "Optimistic" is defined from the **carriers' view** = tight market, little overcapacity. State this in the slides.

## Method chosen
Driver-based supply-demand model, then Monte Carlo on top:
1. Deterministic model (`model.py`): fleet + deliveries - scrapping, minus capacity absorbed by Cape routing,
   vs demand growth. Output: supply growth, demand growth, gap, utilization index.
2. Validate the model against Drewry/BIMCO (`validate.py`, not written yet).
3. Put distributions on the key variables and run Monte Carlo (`simulate.py`, not written yet), **with
   correlations** (e.g. Suez reopens -> effective supply up, rates down, scrapping up).
4. Scenarios = P10 / P50 / P90 (or the other way round, depending on perspective), each with a short story,
   assumptions table and "what should carriers do".
5. Sensitivity (tornado chart) and signposts (early-warning indicators) as backup slides.
Avoid ARIMA/LSTM style forecasting: little data, dominated by geopolitical events, hard to defend.

## Files
| File | Status | Purpose |
|---|---|---|
| `data.py` | done, may have been edited by me | Req 1 inputs (fleet 34.5m TEU, orderbook 16.2m, deliveries 2027-29, Drewry/BIMCO growth, carrier table) |
| `data_scrapping.py` | done | Scrapping actuals/forecasts, old-fleet pool, slippage, Suez/Hormuz, each value labelled SOURCE or ESTIMATE |
| `model.py` | v2 done, runs | `implied_scrapping`, `cap_scrapping`, `cross_check_scrapping`, `run_model` |
| `validate.py` | TODO (I should write it) | Consistency checks between data sources |
| `simulate.py` | TODO | Monte Carlo around `run_model` |

`run_model(fleet_start, deliveries, scrapping, demand_growth, suez_return_year, suez_release,
suez_first_year_share, slippage_rate)` must stay free of `print()` and global state (it will be called
thousands of times). Run `python model.py` for a demo with 3 scrapping scenarios and Suez timing variants.

Setup: Python 3.11+, VS Code, `.venv`, `pip install numpy pandas matplotlib scipy`.

## Key numbers (m TEU unless stated)
- Fleet ~34-34.5; orderbook 16.2 (46.5%, Taylor 2026). Other sources: BIMCO >14 (42%), Linerlytica 15.6
  (45%, 1,925 ships), Clarksons 39.8% (Aug 2026). **State the range.**
- Gross deliveries: 2027 3.43, 2028 5.98, 2029 4.35 (Yang Chen 2026b). 2026 ~1.7 (Linerlytica via Ti).
  2030 and beyond: missing.
- Fleet growth: BIMCO +4.6% (2026), +9% (2027). Drewry net: ~9% (2027), 12.1% (2028), ~10% (2029).
- Demand: Drewry throughput +3.1% (2026), +6.2% (2027); BIMCO ship demand +0.5 to 4.5% (2027). 2028-30 missing
  (Req 2); the code uses 3% as a placeholder with a warning.
- Suez: 1.6m absorbed (Taylor 2026); Linerlytica ~250 ships / 3.5m TEU still on Cape routes (different
  concept). BIMCO: gradual Suez normalisation in 2027 cuts ship demand growth by ~5 pp.
- Scrapping actual (Alphaliner): 2016 0.655 (record), 2024 0.096, 2025 0.008. BIMCO 2026 forecast ~0.14;
  Drewry forecast >0.4 (2026) and >0.7 later. Forecasts keep being revised down.
- Old-fleet pool: ~1.6 over 25 years (BIMCO); ~4.3 built 2005 or earlier (Xeneta).

## Open issues to check with me
1. **Drewry vs gross deliveries do not match:** implied scrapping = 0.33 (2027), **1.43 (2028, more than 2x the
   record)**, 0.13 (2029). Either part of the 5.98 slips to 2029-30, or definitions differ. Decide how to treat it.
2. Gross 2027+2028 = 9.41 vs Alphaliner 8.5 (2027-28). Pick one baseline, explain why.
3. Known deliveries sum should leave a part of the 16.2 for 2030+; check that I did not fill 2026/2030
   just to force the total to 100% (use `# SOURCE` or `# ESTIMATE` on every filled cell).
4. The model treats today's fleet (34.5) as the start of 2027. This is an approximation; keep it documented.
5. Final-year metrics do not depend on Suez timing (cumulative index telescopes). Look at the yearly path.
6. Slippage range 0-25% is an ESTIMATE (no clean source). Sea-Intelligence's 5.3% is late *vessels*
   (Req 3), not late newbuildings.
7. New driver not in Req 1: Strait of Hormuz closure since 28 Feb 2026 (BIMCO: ~130 ships stranded, 2026 ship
   demand about -5%, scenarios "SoH Closed/Open"). Candidate axis for the scenario matrix; tell the team.
8. Some figures come from secondary sources (Seacon, forwarder.lk); one MDS Transmodal number ("11m TEU
   over 25 years") looks wrong and is not used.

## Next steps (in order)
1. Review my actual `data.py` (which cells did I fill, with what source?).
2. I write `validate.py`: a `check(name, actual, expected, tol)` helper plus checks on sums, ratios, gross vs
   net (implied scrapping >= 0 and <= record), cross-source gaps (Alphaliner vs gross, Linerlytica vs Taylor),
   units. Review it.
3. I write `simulate.py`: distributions for demand growth, scrapping, slippage, Suez year and release;
   correlations; 5,000+ runs; P10/P50/P90 fan chart data. Review it.
4. Tornado chart and signposts list.
5. Send the team an input table (variable, low, mid, high, source) and ask for Req 2-5 numbers.
6. Only then: the interactive slide deck (sliders for demand growth, Suez year, scrapping; fan chart).

## Presentation notes (my 3-5 minutes)
~30 s approach and definition of "optimistic"; ~1 min fan chart; ~2 min three scenarios + consequences for
carriers; ~30 s signposts and limits. Keep method detail for a backup slide. Be honest about limits
(data quality, correlations, black swans).
