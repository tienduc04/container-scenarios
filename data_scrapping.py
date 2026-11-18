"""
data_scrapping.py - Scrapping, old-fleet pool, slippage and Suez/Hormuz inputs.

Units: million TEU unless stated otherwise.
Every value carries one label:
    SOURCE   = taken from a published source (name + date given)
    ESTIMATE = my own assumption, with the reasoning given
Collected 5 Nov 2026 from public articles (not from the paid databases themselves).
"""

# ---------------------------------------------------------------------------
# 1. ACTUAL scrapping (what really happened)
# ---------------------------------------------------------------------------
SCRAPPING_ACTUAL = {
    2016: 0.655,     # SOURCE: Alphaliner, record of the decade (Global Maritime Hub, Jan 2026)
    2024: 0.0956,    # SOURCE: Alphaliner, 95,607 TEU (Global Maritime Hub, Jan 2026)
                     #   NOTE: an earlier Alphaliner report (mid-2025) said 57 ships / 81,000 TEU -> revised
    2025: 0.0082,    # SOURCE: Alphaliner, 12 ships / 8,172 TEU, lowest in 20 years
                     #   NOTE: Drewry counts only ~6,000 TEU -> different database
}
SCRAPPING_RECORD_BIMCO = 0.60   # SOURCE: BIMCO via World Ports, ~185 ships in 2016 (vs Alphaliner 0.655)

# ---------------------------------------------------------------------------
# 2. FORECASTS of scrapping (they have been too high so far!)
# ---------------------------------------------------------------------------
SCRAPPING_FORECAST = {
    "BIMCO_Sep2026_for_2026": 0.14,       # SOURCE: BIMCO, ~140,000 TEU (El Estrecho Digital, 24 Sep 2026)
    "Drewry_Jan2026_for_2026": 0.40,      # SOURCE: Drewry, "more than 400,000 TEU" (Seatrade, Jan 2026)
                                          #   = a FLOOR, consistent with 0.45 in data.SCRAPPING (Loadstar)
    "Drewry_Jan2026_for_2027_on": 0.70,   # SOURCE: Drewry, "over 700,000 TEU" per year after 2026 (Seatrade)
    "BIMCO_Jan2026_for_2026_27": 0.75,    # SOURCE: BIMCO, 750,000 TEU in supply forecast (Maritime Executive, Jan 2026)
}
# Reality check: Maersk market report says scrapping was close to zero for six
# straight quarters up to Q2 2026 (quoted by Seacon, secondary source).
# BIMCO cut its 2026 number from ~0.75 to 0.14 -> forecasts keep being revised down.

# Scenarios used in model.py (low / base / high scrapping)
SCRAPPING_SCENARIOS = {
    # ESTIMATE: low  = recycling stays near BIMCO's 2026 level (rates stay firm)
    "low":  {2027: 0.14, 2028: 0.20, 2029: 0.30, 2030: 0.30},
    # ESTIMATE: base = gradual rise as rates fall, stays below the 0.655 record
    "base": {2027: 0.30, 2028: 0.50, 2029: 0.60, 2030: 0.60},
    # ESTIMATE: high = Drewry's 0.7 from 2027 (needs yard capacity AND weak rates).
    #   0.7 is ABOVE the 0.655 record: validate.py flags it on purpose.
    "high": {2027: 0.70, 2028: 0.70, 2029: 0.70, 2030: 0.70},
}

# ---------------------------------------------------------------------------
# 3. POOL of old ships (upper limit for cumulative scrapping)
# ---------------------------------------------------------------------------
OLD_FLEET_POOL = {
    "over_25y": 1.6,            # SOURCE: BIMCO, Sep 2026 (El Estrecho Digital) - ships > 25 years
    "built_2005_or_earlier": 4.3,  # SOURCE: Xeneta via Splash247, mid-2025 (~ships 20+ years)
}
BIMCO_RECYCLING_OVERHANG = (1.8, 3.1)   # SOURCE: BIMCO (Maritime Executive Jan 2026; World Ports Oct 2025)
                                        #   = 6-10% of fleet, 33-55% of the 20+ year fleet
SHARE_SHIPS_OVER_20Y = 0.24             # SOURCE: BIMCO, 2025 (share of ships by number, not TEU)
SCRAPPING_AGE_2025 = 28                 # SOURCE: Global Maritime Hub / Alphaliner: avg age of scrapped ships
# Hard limits on scrapping: scrapyard capacity and the Hong Kong Convention in force
# since June 2025 (Seatrade, Jan 2026), and "shortage of demolition yards" (Logistics Mgmt, Oct 2026).

# ---------------------------------------------------------------------------
# 4. 2026 deliveries (fills the missing year in DELIVERIES_GROSS)
# ---------------------------------------------------------------------------
DELIVERIES_2026_GROSS = {
    "Alphaliner_Aug2026": 1.61,  # SOURCE: Alphaliner Monthly Aug 2026 via COSCO interim: 0.89 (Jan-Jul) + 0.72 remaining.
                                 #   = the value used in data.DELIVERIES_GROSS[2026] (same database as the 2027-29 schedule)
    "Linerlytica_via_Ti": 1.7,   # SOURCE: Transport Intelligence / Logistics Management, Oct 2026 (cross-check, other database)
    "Drewry_Mar2026": 1.5,       # SOURCE: Drewry CF Issue 1, 31 Mar 2026, already includes slippage (via research summary)
}
# YEAR-TO-DATE (NOT full year, do not compare with the figures above):
#   Braemar 1.12 delivered Jan to early Oct 2026 (Seatrade/Forwardernews, 20-21 Oct 2026);
#   Alphaliner 0.89 delivered Jan-Jul 2026. Earlier versions of this file wrongly treated
#   the Braemar number as a full-year estimate.
# Cross-check: BIMCO says fleet +4.6% in 2026 (~1.5m TEU) with only 0.14m scrapping
# -> implied gross ~1.6-1.7m TEU, which matches both 1.61 and 1.7.

# ---------------------------------------------------------------------------
# 5. Slippage / delays of newbuildings
# ---------------------------------------------------------------------------
SLIPPAGE_RATE_RANGE = (0.0, 0.25)   # ESTIMATE: share of a year's deliveries pushed to next year.
                                    #   No clean number for THIS cycle found. Evidence only:
                                    #   - Hengli yard: 199 ships due in 2028 vs 62 delivered in 9M 2026 (ShipUniverse)
                                    #   - Alphaliner: longest lead times since the 2005-07 boom
                                    #   - Avg delivery time 3.2 years (Global Maritime Hub, date unclear)
                                    #   - Old cycle: slippage + deferrals > 1/3 of orderbook (Motorship, undated, older)
# Historical slippage evidence (share of a year's scheduled deliveries NOT delivered that year):
SLIPPAGE_HISTORY = {
    "Alphaliner_normal_level": 0.05,   # SOURCE: Alphaliner via Logistics Management (2011): "around 5%, in line with historic levels"
    "Alphaliner_2011": 0.085,          # SOURCE: Alphaliner via Logistics Management (2011): non-deliveries 8.5% of expected 2011 deliveries
    "Alphaliner_2009_crisis": 0.33,    # SOURCE: Alphaliner via Motorship (~2009): deferrals + slippage > 1/3 of the orderbook
    "DSF_2021_25_all_types": 0.22,     # SOURCE: Danish Ship Finance, Shipping Market Review Nov 2026 (via ShipUniverse 6 Nov 2026):
                                       #   78% of contracted CGT arrived in its scheduled year 2021-25 (all ship types; China 77%, Korea 81%)
}
# Yard load: DSF Nov 2026 says the best yards are booked at 164% of capacity for 2028 (all yards 114%).

# ESTIMATE by year (low, high), calibrated on SLIPPAGE_HISTORY (changed 18 Nov 2026):
#   2027: low = normal level 5%, high ~ between 2011 (8.5%) and DSF 22% -> 0.05-0.15
#         (2027 ships are mostly already in the yards; Drewry Issue 2 2027 implies ~10%)
#   2028-30: low ~ below DSF 22% (normal for this tight-yard period), high = crisis level 33%,
#         because yards are overbooked (164% for 2028) -> 0.15-0.33
SLIPPAGE_BY_YEAR = {2027: (0.05, 0.15), 2028: (0.15, 0.33), 2029: (0.15, 0.33), 2030: (0.15, 0.33)}

# NOT the same thing: Sea-Intelligence says late VESSELS (schedule unreliability)
# absorb 4-6% of capacity, avg 5.3% in 2023-2026 (The Loadstar). That is for Req 3.

# ---------------------------------------------------------------------------
# 6. Suez / Red Sea / Hormuz
# ---------------------------------------------------------------------------
SUEZ_RELEASE_TAYLOR = 1.6        # SOURCE: Taylor 2026 (already in data.py)
CAPE_DIVERTED_FLEET = 3.5        # SOURCE: Linerlytica via ShipUniverse, Sep 2026: ~250 ships on Cape routes
                                 #   (down from ~380 ships at the peak). Ship capacity on the route,
                                 #   NOT the extra capacity absorbed -> different concept from 1.6!
SUEZ_DEMAND_EFFECT = {
    "bimco_gradual_2027": -0.05,  # SOURCE: BIMCO Sep 2026: gradual normalisation in 2027 cuts ship
                                  #   demand growth by ~5 percentage points vs its forecast
    "bimco_full_vs_cape": -0.10,  # SOURCE: BIMCO via forwarder.lk (Oct 2026): ship demand ~10% lower
                                  #   than with continued Cape routing
}
HORMUZ = {
    "ships_stranded": 130,        # SOURCE: BIMCO, Mar 2026: ~130 ships, ~1.5% of fleet capacity stuck in Gulf
    "ship_demand_2026": -0.05,    # SOURCE: BIMCO, Mar 2026: ship demand expected -5% in 2026
    "scenarios": ["SoH Closed", "SoH Open"],  # BIMCO runs both; supply > demand in 2027 in both
}

# ---------------------------------------------------------------------------
# 7. Other benchmarks that disagree (state the range in your slides)
# ---------------------------------------------------------------------------
ORDERBOOK_BY_SOURCE = {
    "BIMCO_Sep2026": 14.0,            # SOURCE: > 14m TEU = 42% of fleet
    "Clarksons_Aug2026": None,        # SOURCE: 39.8% of fleet (via Euroseas / Seacon, ratio only)
    "Linerlytica_Sep2026": 15.6,      # SOURCE: 1,925 ships, ~45%
    "Taylor_2026": 16.2,              # SOURCE: from your Req 1 file, 46.5% (maybe Linerlytica 20 Oct 2026, verify)
    "Alphaliner_Oct2026": 15.12,      # SOURCE: Alphaliner, ~28 Oct 2026, 43.9% = BASELINE in data.py
}
BIMCO_DEMAND_2026_YTD = 0.051         # SOURCE: container volumes +5.1% y/y in first 7 months 2026
BIMCO_FLEET_GROWTH_IF_ALL_22Y_SCRAPPED = 0.061  # SOURCE: BIMCO via Seacon (secondary): ~6.1% avg growth
                                                # to 2030 even if every ship aged 22+ were scrapped