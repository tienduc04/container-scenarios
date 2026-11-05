# ASSUMPTIONS.md - Req 6 container overcapacity scenarios

Single place for every assumption, derived number, rejected source and open question.
Update this file whenever a value in `data.py` / `data_scrapping.py` changes.
Units: million TEU unless stated. Last updated: 5 Nov 2026 (v2: Alphaliner baseline).

Labels: **SOURCE** = published number (name + date) | **DERIVED** = calculated from sourced numbers |
**ESTIMATE** = my own assumption | **TODO** = missing, to be found.

> **Verification status:** the v2 numbers marked "(summary)" come from a research summary (PDF) that cites
> articles I have not opened myself. Before the slides, open the original article for each: Splash247
> 30 Oct 2026 (15.12), NTG newsletter 10 Feb 2026 (11.341), COSCO interim 28 Aug 2026 (0.89 / 0.72),
> Drewry Container Forecaster Issue 2 (demand and fleet growth).

---

## 1. Baseline choices

**Principle: the orderbook and the delivery schedule must come from the SAME database (Alphaliner).**
Mixing Alphaliner deliveries with a Linerlytica orderbook mixes definitions (Linerlytica counts more broadly).

| # | Item | Value used | Label | Reasoning / alternatives | Status |
|---|---|---|---|---|---|
| B1 | Fleet at start of model | 34.5 (range 34.0-34.5) | SOURCE (Taylor 2026) | Treated as fleet at the start of 2027. Approximation: the source date is 2026. Alphaliner 15.12 = 43.9% implies fleet ~34.4, consistent. | Documented |
| B2 | Orderbook | **15.12** (43.9%), Alphaliner ~28 Oct 2026 (summary) | SOURCE | Same database as the schedule B4. Other sources: Linerlytica 15.6 (21 Sep), 16.2 / 46.5% (Taylor, maybe Linerlytica 20 Oct), BIMCO 14.0 (42%), Clarksons 39.8%. **Show the range 14.0-16.2 on the slides.** Changed on 5 Nov 2026 from 16.2. | Documented |
| B3 | Orderbook ratio | 43.9% stated, 15.12 / 34.5 = 43.8% | SOURCE | Rounding only. | Documented |
| B4 | Gross deliveries 2027 / 2028 / 2029 | 3.43 / 5.98 / 4.35 | SOURCE (Yang Chen 2026b = Xinde Marine News 28 Oct 2026, quoting Alphaliner Weekly 43/2026) | **Why this baseline:** latest Alphaliner release, same database as the orderbook (B2), confirmed by PortNews and Splash247 (30 Oct). Older Alphaliner releases give lower numbers (8.5 or 3.5 + 5.2 = 8.7 for 2027-28): same database, different date, because the schedule keeps growing. | Documented |
| B5 | Gross deliveries 2026 | **1.61** (full year) | SOURCE (Alphaliner Monthly Aug 2026 via COSCO interim 28 Aug 2026: 0.89 Jan-Jul + 0.72 remaining) | Cross-checks: Linerlytica 1.7 (+5.6%), Drewry ~1.5 (already includes slippage), BIMCO-implied 1.6-1.7. | Documented |
| B6 | Suez capacity absorbed | 1.6 | SOURCE (Taylor 2026) | **Not** the same as 3.5 (Linerlytica: capacity of ~250 ships on Cape routes). | Documented |
| B7 | Suez return year (demo default) | 2028 | ESTIMATE | Only a demo value. Drewry CF Issue 3 (30 Sep 2026): Suez return from Jul-Aug 2026, 80% of pre-crisis level from Feb 2027 (summary). Becomes a distribution in `simulate.py`. | Open |

## 2. Derived numbers (calculated, not sourced)

| # | Item | Result | How it is derived | Caveat |
|---|---|---|---|---|
| D1 | Scrapping implied by Drewry net growth (9 / 12.1 / 10%) | 2027: 0.33, **2028: 1.43**, 2029: 0.13 | gross deliveries - fleet x Drewry net growth (`implied_scrapping`) | 1.43 is more than 2x the record (0.655): not plausible as scrapping. The Drewry issue behind these growth rates is unknown. |
| D2 | Timing interpretation of D1 | Base scrapping + Drewry net growth imply gross of 2027: 3.40, 2028: 5.05, 2029: 4.92 | `checks_model()` in `validate.py` | 2028 is -16% vs schedule, 2029 +13%, **3-year total only -3.6%**. Drewry's own deliveries already include slippage (summary), which supports the interpretation. It is my reading, not stated by Drewry. |
| D3 | Model supply growth vs Alphaliner | 2027: 9.1% vs 9.2%, 2028: 14.6% vs 14.4% | `checks_model()` | Same database as the schedule, so a close match is expected. Drewry (12.1%) is lower because of slippage. |
| D4 | 2030 deliveries, low | **0.64** | 15.12 - 0.72 (2026 remaining) - 13.76 (2027-29) | Lower bound: 0.72 is dated August while 15.12 is dated 28 Oct. ~0.2 was delivered in between, so the true residual is about 0.9. |
| D5 | 2030 deliveries, high | **3.36** | 15.12 / 4.5 years of orderbook coverage (van Marle 2026) | Average annual rate, not a 2030 forecast. Orders placed after Oct 2026 could add. |
| D6 | 2030 deliveries, mid | **2.0** | Midpoint of D4 and D5 | Triangulation: Drewry Issue 2 net fleet growth 2030 = 3.2% x ~46.9 fleet end 2029 + 0.6 scrapping = 2.1 (check passes, -4.7%). Drewry's fleet base differs, so only approximate. |
| D7 | Orderbook identity | 11.341 + 4.9 - 15.12 = 1.121 delivered YTD | start-of-year orderbook + new orders - orderbook now | Matches Braemar 1.12. With 4.4 (Alphaliner confirmed orders only) the result is 0.62: the 4.9 includes later-confirmed contracts (interpretation, not verified). Ignores cancellations. |

## 3. Estimates (my own assumptions)

| # | Item | Value | Reasoning |
|---|---|---|---|
| E1 | Scrapping `low` | 2027-30: 0.14, 0.20, 0.30, 0.30 | Stays near BIMCO's 2026 forecast (0.14); rates stay firm. |
| E2 | Scrapping `base` | 0.30, 0.50, 0.60, 0.60 | Gradual rise as rates fall; kept **below the 0.655 record**. |
| E3 | Scrapping `high` | 0.70 each year | Drewry's "over 0.7 per year". **Above the record**: needs yard capacity that has not existed since 2016, plus weak rates. `validate.py` flags this on purpose. |
| E4 | Slippage range | 0.00-0.25 | No clean source for this cycle. Evidence: long lead times (Alphaliner), 3.2 years average build time, D2 shows ~16% for 2028, Drewry already assumes slippage. Not the same as Sea-Intelligence's 5.3% (late *vessels*, Req 3). |
| E5 | Scrapping 2030 | Same as 2029 in each scenario | No data for 2030. Capped by the old-fleet pool (4.3 for ships built 2005 or earlier). |
| E6 | Suez first-year share | 1.0 (all at once) in demo | Parameter `suez_first_year_share`; 0.5 = half in the return year, half the year after. |

## 4. Demand

| Year | Drewry Issue 1 (31 Mar) | Drewry Issue 2 (29 Jun) = **used** |
|---|---|---|
| 2026 | 1.8% | 3.0% |
| 2027 | 3.6% | 4.2% |
| 2028 | 2.8% | 2.3% |
| 2029 | 2.6% | 2.9% |
| 2030 | 2.5% | 2.5% |

- SOURCE: Drewry Container Forecaster, port throughput (volume) growth (summary; originals not opened). One source, one definition, all five years. Replaces the UNCTAD 2.3% placeholder (mixed definitions). Issue 3 (30 Sep) only changed the Suez assumption.
- **Drewry gives no official low/mid/high.** Only base and one downside for 2026 (+0.5% to +1.3% if the war drags on). TODO (Req 2): build low/high from Issue 1 vs Issue 2, BIMCO ship-demand range (0.5-4.5% for 2027) and the downside case.
- **Legacy numbers:** `DREWRY_THROUGHPUT_GROWTH` = 3.1% (2026), 6.2% (2027) from the Req 1 source, issue unknown. 6.2% is much higher than Issue 2 (4.2%). TODO: find out where it came from. Using Issue 2 instead of 6.2% raises the 2027 gap by 2 pp.
- Container volumes year-to-date: +5.1% for Jan-Jul 2026 (CTS / BIMCO) is above Drewry's 3.0% for the full year 2026.
- **Double-counting risk:** BIMCO "ship demand" already includes Suez effects (TEU-miles). The model handles Suez on the supply side (`absorbed`), so use volume growth, not ship demand.

## 5. Model structure assumptions (`model.py`)

1. Fleet at start of the first year = 34.5; part of it (1.6) is already absorbed by Cape routing.
2. Effective supply = fleet - capacity absorbed; demand growth is **not** changed by Suez (see double-counting above).
3. Utilization index starts at 100 at the start of 2027 and is cumulative: final-year value does not depend on Suez *timing*, only on the yearly path. Always show the yearly path.
4. Cumulative scrapping is capped by the old-fleet pool (4.3).
5. Slippage pushes a share of each year's deliveries to the next year; deliveries slipping past the last year leave the model.
6. **Not modelled:** Strait of Hormuz closure (BIMCO: ~130 ships stranded, 2026 ship demand about -5%), congestion (11% of fleet), slow steaming, carrier consolidation, new orders after Oct 2026.

## 6. Rejected or unused sources

| Source / number | Reason |
|---|---|
| Braemar 1.12 | **Not rejected: it is year-to-date** (Jan to early Oct 2026), not a full-year figure. An earlier version of this file compared it with the full-year 1.7 and wrongly marked it as rejected. Now used in the orderbook-identity check (D7). |
| MDS Transmodal "11m TEU over 25 years" | Looks wrong. Not used. |
| Secondary sources (Seacon, forwarder.lk) | Used only for context. BIMCO "6.1% average fleet growth to 2030 even if all ships aged 22+ are scrapped" comes via Seacon: **find the original before using it on slides.** |
| Drewry 0.40 vs 0.45 (2026 scrapping) | Not a conflict: Seatrade says "more than 0.40" (floor), Loadstar says 0.45. |
| Sea-web / Clarksons Feb 2026 deliveries (2026: >1, 2027: 2.3, 2028: 3.4) | Outdated (Feb 2026). Not used. |
| MSI Jul 2026 (>12,000 TEU: 9.55 to 2030) | Only one ship-size segment. Not used. |

## 7. Expected FAIL / WARN in `validate.py` (not data errors)

| Line | Meaning |
|---|---|
| FAIL implied scrapping 2028 = 1.43 | Evidence for the timing interpretation (D2). |
| FAIL scenario `high` 0.70 > 0.655 | Intentional: Drewry's number is above the record. |
| WARN supply growth 2028 / 2029 vs Drewry | Consequence of Drewry's slippage (D2). The Alphaliner checks pass. |

## 8. Open questions / to find

1. **Open the original articles** for the numbers marked "(summary)" (see the box at the top).
2. Which Drewry issue gave net growth 9 / 12.1 / 10% and demand 3.1 / 6.2%? (Compare with Issue 2: 8.1 / 11.2 / 8.2% and 4.2%.)
3. Is 16.2 (Taylor) really Linerlytica 20 Oct 2026? If so, "Linerlytica vs Taylor" is one source on two dates.
4. Low / mid / high demand (Req 2), Suez release and timing (Req 3 / 4), carrier responses (Req 5).
5. Hormuz as a scenario axis: tell the team.
6. 2030 deliveries: after the originals are checked, decide whether to keep a range (0.64-3.36) in `simulate.py` instead of a mid value.
