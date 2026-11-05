# ASSUMPTIONS.md - Req 6 container overcapacity scenarios

Single place for every assumption, derived number, rejected source and open question.
Update this file whenever a value in `data.py` / `data_scrapping.py` changes.
Units: million TEU unless stated. Last updated: 5 Nov 2026.

Labels: **SOURCE** = published number (name + date) | **DERIVED** = calculated from sourced numbers |
**ESTIMATE** = my own assumption | **TODO** = missing, to be found.

---

## 1. Baseline choices

| # | Item | Value used | Label | Reasoning / alternatives | Status |
|---|---|---|---|---|---|
| B1 | Fleet at start of model | 34.5 (range 34.0-34.5) | SOURCE (Taylor 2026) | Model treats it as fleet at the start of 2027. Approximation: the source date is 2026. | Documented |
| B2 | Orderbook | 16.2 (46.5%) | SOURCE (Taylor 2026) | Other sources: Linerlytica 15.6 (-3.7%), BIMCO 14.0 (-13.6%), Clarksons 39.8% of fleet. **Show the range 14.0-16.2 on the slides.** | Documented |
| B3 | Orderbook ratio | 46.5% stated, 47.0% computed (16.2 / 34.5) | SOURCE | 0.5 pp gap = rounding / fleet definition. | Documented |
| B4 | Gross deliveries 2027 / 2028 / 2029 | 3.43 / 5.98 / 4.35 | SOURCE (Yang Chen 2026b) | Alphaliner says 8.5 for 2027-28, this source gives 9.41 (+10.7%). | **TODO: write down why this source is the baseline** |
| B5 | Gross deliveries 2026 | 1.7 (full year) | SOURCE (Linerlytica via Ti, Oct 2026) | Newer than Braemar; matches BIMCO-implied 1.6-1.7 (fleet +4.6% with 0.14 scrapping). | Documented |
| B6 | Suez capacity absorbed | 1.6 | SOURCE (Taylor 2026) | **Not** the same as 3.5 (Linerlytica: capacity of ~250 ships on Cape routes). | Documented |
| B7 | Suez return year (demo default) | 2028 | ESTIMATE | Only a demo value. BIMCO expects gradual normalisation from 2027. Becomes a distribution in `simulate.py`. | Open |

## 2. Derived numbers (calculated, not sourced)

| # | Item | Result | How it is derived | Caveat |
|---|---|---|---|---|
| D1 | Scrapping implied by Drewry net growth | 2027: 0.33, **2028: 1.43**, 2029: 0.13 | gross deliveries - fleet x Drewry net growth (`implied_scrapping`) | 1.43 is more than 2x the record (0.655): not plausible as scrapping. |
| D2 | Timing interpretation of D1 | Base scrapping + Drewry net growth imply gross of 2027: 3.40, 2028: 5.05, 2029: 4.92 | See `checks_model()` in `validate.py` | 2028 is -16% vs schedule, 2029 is +13%, **3-year total only -2.8%**. Suggests ~0.9 of 2028 deliveries slips to 2029. This is my interpretation, not stated by Drewry. |
| D3 | 2030 deliveries, low | 0.74 | 16.2 - (1.7 + 3.43 + 5.98 + 4.35) | A **lower bound**: the orderbook (Sep 2026) holds only the undelivered part of 2026, but 1.7 is the full year. Assumes the 16.2 and the schedule come from the same source (not verified). |
| D4 | 2030 deliveries, high | 3.6 | 16.2 / 4.5 years of orderbook coverage (van Marle 2026) | Average annual rate, not a 2030 forecast. Orders placed after Sep 2026 could add. |
| D5 | 2030 deliveries, mid | 2.17 | Midpoint of D3 and D4 | **No independent source.** Replace once 2026 deliveries year-to-date are found. |
| D6 | Slippage seen in D2 | ~16% (2028) | 1 - 5.05 / 5.98 | Only a cross-check for the 0-25% range in E3. |

## 3. Estimates (my own assumptions)

| # | Item | Value | Reasoning |
|---|---|---|---|
| E1 | Scrapping `low` | 2027-30: 0.14, 0.20, 0.30, 0.30 | Stays near BIMCO's 2026 forecast (0.14); rates stay firm. |
| E2 | Scrapping `base` | 0.30, 0.50, 0.60, 0.60 | Gradual rise as rates fall; kept **below the 0.655 record**. 2029 was lowered from 0.70 to 0.60 on 5 Nov 2026. |
| E3 | Scrapping `high` | 0.70 each year | Drewry's "over 0.7 per year". **Above the record**: needs yard capacity that has not existed since 2016, plus weak rates. `validate.py` flags this on purpose. |
| E4 | Slippage range | 0.00-0.25 | No clean source for this cycle. Evidence: long lead times (Alphaliner), 3.2 years average build time, old-cycle slippage + deferrals > 1/3 of orderbook (older). Not the same as Sea-Intelligence's 5.3% (late *vessels*, Req 3). |
| E5 | Scrapping 2030 | Same as 2029 in each scenario | No data for 2030. Capped by the old-fleet pool (4.3 for ships built 2005 or earlier). |
| E6 | Suez first-year share | 1.0 (all at once) in demo | Parameter `suez_first_year_share`; 0.5 = half in the return year, half the year after. |

## 4. Demand (placeholders until Req 2)

| Year | Value | Source | Note |
|---|---|---|---|
| 2026 | 3.1% | Drewry throughput | Port throughput (includes transhipment, empties). |
| 2027 | 6.2% | Drewry throughput | **Above** BIMCO's 0.5-4.5% (ship demand). Key driver of the 2027 gap. |
| 2028-30 | 2.3% | UNCTAD: *average* containerized trade growth 2026-30 | **Inconsistent with the first two years**: a 2.3% average over 2026-30 cannot hold together with 3.1% and 6.2%. Different definitions (throughput vs containerized trade vs BIMCO ship demand). |

**TODO (Req 2):** get all five years from one source, in the same unit, as low / mid / high.
**Double-counting risk:** BIMCO "ship demand" already includes Suez effects (TEU-miles). The model handles Suez on the supply side (`absorbed`), so use volume growth, not ship demand.

## 5. Model structure assumptions (`model.py`)

1. Fleet at start of the first year = 34.5; part of it (1.6) is already absorbed by Cape routing.
2. Effective supply = fleet - capacity absorbed; demand growth is **not** changed by Suez (see double-counting above).
3. Utilization index starts at 100 at the start of 2027 and is cumulative: final-year value does not depend on Suez *timing*, only on the yearly path. Always show the yearly path.
4. Cumulative scrapping is capped by the old-fleet pool (4.3).
5. Slippage pushes a share of each year's deliveries to the next year; deliveries slipping past the last year leave the model.
6. **Not modelled:** Strait of Hormuz closure (BIMCO: ~130 ships stranded, 2026 ship demand about -5%), congestion (11% of fleet), slow steaming, carrier consolidation, new orders after Sep 2026.

## 6. Rejected or unused sources

| Source / number | Reason |
|---|---|
| Braemar 2026 deliveries 1.12 | Older (date unclear), 34% below Linerlytica, does not match BIMCO-implied 1.6-1.7. Kept in `data_scrapping.py` only as a rejected cross-check. |
| MDS Transmodal "11m TEU over 25 years" | Looks wrong. Not used. |
| Secondary sources (Seacon, forwarder.lk) | Used only for context. BIMCO "6.1% average fleet growth to 2030 even if all ships aged 22+ are scrapped" comes via Seacon: **find the original before using it on slides.** |
| Drewry 0.40 vs 0.45 (2026 scrapping) | Not a conflict: Seatrade says "more than 0.40" (floor), Loadstar says 0.45. |

## 7. Expected FAIL / WARN in `validate.py` (not data errors)

| Line | Meaning |
|---|---|
| FAIL Braemar vs Linerlytica | Source rejected on purpose (see section 6). |
| FAIL implied scrapping 2028 = 1.43 | Evidence for the timing interpretation (D2). |
| FAIL scenario `high` 0.70 > 0.655 | Intentional: Drewry's number is above the record. |
| WARN orderbook BIMCO vs Taylor | Use as range 14.0-16.2. |
| WARN supply growth 2028 / 2029 vs Drewry | Consequence of the timing difference (D2). |

## 8. Open questions / to find

1. **2026 deliveries year-to-date** (Linerlytica / Alphaliner / Clarksons): fixes D3 and D5, the most sensitive 2030 input (2030 gap swings from -2.0% to +4.1% between low and high).
2. Is Yang Chen 2026b the same underlying database as Linerlytica (15.6) or Taylor (16.2)? Decides D3 (1.84 vs 2.44 before correcting for 2026).
3. Why is Yang Chen (9.41) the baseline instead of Alphaliner (8.5)? (B4)
4. Demand 2028-30 and the 2027 low/mid/high from Req 2.
5. Suez release and timing from Req 3 / 4; carrier responses from Req 5.
6. Hormuz as a scenario axis: tell the team.
