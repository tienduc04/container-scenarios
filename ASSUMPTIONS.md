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
>
> Numbers marked "(team doc)" come from the team's Google Doc tabs (Req 2 Aryan, Req 3 Akshaya, Req 4 Akib,
> read 18 Nov 2026). Their original sources are not stated in the tabs: ask each author before the slides.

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
| B6 | Suez capacity absorbed | 1.6 (Taylor 2026); `simulate.py` draws 1.0 / **2.0** / 2.5 | SOURCE + ESTIMATE | Sources disagree: 1.6 Taylor, 1.7-2.4 (Cape 5-7% of fleet, Req 3, team doc), 2.5 (6-11% of fleet, Req 4, team doc). **Not** the same as 3.5 (Linerlytica: capacity of ~250 ships on Cape routes). Mode raised from 1.6 to 2.0 on 18 Nov 2026 (middle of the sources). `validate.py` shows WARN for the gaps. | Open: confirm the definition with Req 3 / 4 |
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
| E4 | Slippage range **by year**, calibrated on history (18 Nov 2026) | 2027: 5-15%, 2028-30: 15-33%; one shared position for all years | **Historical data** (`SLIPPAGE_HISTORY` in `data_scrapping.py`): Alphaliner normal level ~5% and 8.5% in 2011 (Logistics Management, 2011); ~33% in the 2009 crisis (Alphaliner via Motorship); **22% of CGT not delivered in its scheduled year 2021-25, all ship types** (Danish Ship Finance, Nov 2026, via ShipUniverse). Best yards booked at 164% for 2028 (DSF) -> upper end = crisis level. 2027 lower because those ships are already in the yards. No longer tuned to Drewry, so T2 is again an independent check (5 of 10 inside; BIMCO / Alphaliner 2027 at 9.0-9.2% sit above the band, probably because they apply little or no slippage, not verified). Earlier notes: No clean source for this cycle. Evidence: long lead times (Alphaliner), 3.2 years average build time, D2 shows ~16% for 2028, Drewry already assumes slippage. Not the same as Sea-Intelligence's 5.3% (late *vessels*, Req 3). |
| E5 | Scrapping 2030 | Same as 2029 in each scenario | No data for 2030. Capped by the old-fleet pool (4.3 for ships built 2005 or earlier). |
| E6 | Suez first-year share | 1.0 (all at once) in demo | Parameter `suez_first_year_share`; 0.5 = half in the return year, half the year after. |
| E7 | Hormuz closure | **50%** probability (was 30%), demand 2027 -2.0 pp | BIMCO runs "closed" and "open" (ship demand 2027: 0.5-2.5% vs 2.5-4.5%, medians 1.5% vs 3.5%). Status 18 Nov 2026: still closed / severely restricted (~day 263, no US-Iran deal; ~2 transits/day vs ~85 normal, IMF PortWatch via trackers straits.live / hormuz.now: **low-quality sources, check PortWatch**). The probability itself has **no source**. Only 2027 is affected. |
| E8 | Suez capacity still absorbed at the start of 2027 | triangular **0.4 / 1.0 / 1.5** (was 1.0 / 2.0 / 2.5) | Part of the diversion has already reversed: Clarksons via BIMCO (16 Oct 2026): 36% of Suez-or-Cape capacity used Suez in early Oct (8% before, ~80% pre-crisis) -> 39% reversed; Alphaliner (Oct 2026): 63% of Far East-Europe capacity back. Remaining share 37-61% x the full-diversion range (B6). |
| E9 | Suez return year | P = 0.60 / 0.20 / 0.10 / 0.10 for 2027 / 2028 / 2029 / never (was 0.30 / 0.40 / 0.20 / 0.10) | Seatrade / Gemini (Oct 2026): full return expected by Q1 2027. 10% "never" for renewed escalation (US advisory 23 Sep 2026: resumed attacks; Evergreen, Yang Ming, ZIM still avoid the area). Resolves open question 7. |
| E10 | Demand uncertainty | shared shock sigma 1.5 pp + yearly shock sigma 2 pp (was shared 1 pp only) | Past one-year-ahead forecast errors vs CTS: BIMCO for 2024 3-4% vs +6.2% (+2.7 pp); BIMCO for 2025 3-4% vs +4.7% (+1.2 pp); Drewry Apr 2025 -1% vs its own Dec 2025 +5.5% (+6.5 pp, tariff shock). RMS 2.1 pp without the tariff case, 4.1 pp with it; **n = 3**. Total sigma 2.5 pp per year. All errors were positive (forecasts too low), not modelled. |
| E11 | Deliveries 2030 | unchanged (0.64 / 2.0 / 3.36) | Searched again 18 Nov 2026: no 2030 delivery figure found. BIMCO (Sep 2026): orderbook >14m TEU due by end-2030, consistent with E-range. |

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
- **Legacy numbers:** `DREWRY_THROUGHPUT_GROWTH` had 3.1% (2026) and 6.2% (2027) from the Req 1 file. The Req 2 tab (team doc) says Drewry measured **6.2% for 2025**, so 6.2% is now stored under 2025: most likely a labelling error. TODO: confirm in the original source. 3.1% for 2026 is close to Issue 2 (3.0%). Not used by the model.
- **Independent confirmation (team doc, Req 2):** Drewry cut 2026 to 1.8% in March and raised it to 3.0% in June: matches Issue 1 and Issue 2. Also: UNCTAD +2.3% a year 2026-30, BIMCO volumes +5.1% Jan-Jul 2026, Maersk ~4% for 2026, WTO merchandise trade ~+4% in 2027.
- **Downside cases (team doc):** Drewry 2026 +0.5% to +1.3% if the Hormuz closure drags on. BIMCO ship demand 2027: 0.5-2.5% if Hormuz stays closed, 2.5-4.5% if it reopens. Used in E7.
- Fleet growth quoted in the team doc: +4.6% (2026), about +9% (2027): the same as the BIMCO numbers in `data.py`.
- Container volumes year-to-date: +5.1% for Jan-Jul 2026 (CTS / BIMCO) is above Drewry's 3.0% for the full year 2026.
- **Double-counting risk:** BIMCO "ship demand" already includes Suez effects (TEU-miles). The model handles Suez on the supply side (`absorbed`), so use volume growth, not ship demand.

## 5. Model structure assumptions (`model.py`)

1. Fleet at start of the first year = 34.5; part of it (1.6) is already absorbed by Cape routing.
2. Effective supply = fleet - capacity absorbed; demand growth is **not** changed by Suez (see double-counting above).
3. Utilization index starts at 100 at the start of 2027 and is cumulative: final-year value does not depend on Suez *timing*, only on the yearly path. Always show the yearly path.
4. Cumulative scrapping is capped by the old-fleet pool (4.3).
5. Slippage pushes a share of each year's deliveries to the next year; deliveries slipping past the last year leave the model.
6. **Not modelled:** port congestion and vessel delays (Req 3, team doc: 3.6m TEU in Nov 2026, more than 10% of capacity, and 1.7m TEU in Aug 2026, ~5%), Hormuz effects after 2027 (BIMCO: ~130 ships stranded in 2026), slow steaming, carrier consolidation, new orders after Oct 2026. **Direction of the bias:** if congestion and delays ease, effective supply rises further (up to a few m TEU), so the fan chart is probably too TIGHT. The three Req 3 figures have different dates and may overlap, so they cannot simply be added; adding a second absorbed-capacity parameter to `run_model` is open (see section 8).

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
| WARN Suez release: Taylor 1.6 vs Req 3 (2.07) and Req 4 (2.5) | Different definitions across sources (B6). |

## 8. Open questions / to find

1. **Open the original articles** for the numbers marked "(summary)" (see the box at the top).
2. Which Drewry issue gave net growth 9 / 12.1 / 10% and demand 3.1 / 6.2%? (Compare with Issue 2: 8.1 / 11.2 / 8.2% and 4.2%.)
3. Is 16.2 (Taylor) really Linerlytica 20 Oct 2026? If so, "Linerlytica vs Taylor" is one source on two dates.
4. Low / mid / high demand (Req 2), Suez release and timing (Req 3 / 4), carrier responses (Req 5).
5. Hormuz as a scenario axis: tell the team.
6. 2030 deliveries: after the originals are checked, decide whether to keep a range (0.64-3.36) in `simulate.py` instead of a mid value.
7. **(Resolved 18 Nov 2026, see E8 / E9.)** **Suez timing vs the Req 4 tab:** the team says about 50% of normal capacity already went through Suez in early Oct 2026 and a full return is expected around Q1 2027 (Hapag-Lloyd and Maersk moved back from Jul 2026). That suggests a **higher probability for 2027** than the 30% in `SUEZ_P`, and that part of the 1.6-2.5m release has already happened. Not changed yet: ask Akib for the source and decide.
8. **Orderbook ratio in the Req 4 slide:** it says "about 32% of the current fleet", but the baseline here is 43.9% (Alphaliner) and the range is 39.8-47%. Two slides in one talk must not contradict each other: ask Akib where 32% comes from.
9. **Req 3 definitions:** do the 3.6m (congestion), 1.7m (delays) and 5-7% (Cape) overlap? Which dates and which capacity measure? Decides whether a second absorbed-capacity parameter is added to `run_model`.
10. Is the Hormuz strait still closed today? Fixes `P_HORMUZ_CLOSED` (E7). Drewry's index name in the Req 2 tab ("World Container Index") looks wrong for a throughput figure (WCI is a freight-rate index): ask Aryan.
