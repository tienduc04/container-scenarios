"""
data.py - Input data for the container shipping supply-demand model.

Source: Req 1 (orderbook and drivers). All capacity figures are in
MILLION TEU unless stated otherwise. None = missing, still to be found (TODO).
"""

# ---------------------------------------------------------------------------
# 1. Fleet and orderbook today
# ---------------------------------------------------------------------------
FLEET_START_2026 = 34.5          # active fleet, range 34-34.5 (Taylor, 2026)
FLEET_START_RANGE = (34.0, 34.5)

# BASELINE = Alphaliner, so that orderbook and delivery schedule (section 3) come
# from the SAME database. Updated 5 Nov 2026; before: 16.2 (Taylor 2026).
ORDERBOOK_TOTAL = 15.12          # SOURCE: Alphaliner Oct Monthly Monitor, ~28 Oct 2026, via Splash247 30 Oct 2026
ORDERBOOK_RATIO = 0.439          # SOURCE: same, 43.9% of active fleet (implies fleet ~34.4)

# Other databases (state the range 14.0-16.2 on the slides). Different databases/dates,
# so gaps vs the baseline are NOT errors.
ORDERBOOK_LINERLYTICA = {"vessels": 1925, "teu": 15.6, "ratio_above": 0.45}   # Linerlytica, 21 Sep 2026 (Yang Chen, 2026a)
ORDERBOOK_OTHER = {
    "Taylor_2026": 16.2,         # SOURCE: Taylor 2026, 46.5%. TODO: a research summary says 16.2 is Linerlytica,
                                 #   20 Oct 2026 (Seatrade); check the original article
}

# Orderbook identity: start + new orders - deliveries = now  (SOURCE: Alphaliner)
ORDERBOOK_START_2026 = 11.341    # SOURCE: Alphaliner Monthly Jan 2026 via NTG newsletter, 10 Feb 2026 (34.1% of fleet 33.257).
                                 #   NTG writes "Mteu" but the unit is thousand TEU: 11,341 = 11.341m TEU

# ---------------------------------------------------------------------------
# 2. Ordering pace (new contracts)
# ---------------------------------------------------------------------------
ORDERED_BY_YEAR = {
    2025: 5.4,                   # (Koo, 2026)
    2026: (4.4, 4.9),            # year-to-date, range (Koo, 2026)
}

# ---------------------------------------------------------------------------
# 3. Delivery schedule, GROSS (before scrapping)
#    (Yang Chen, 2026b)
# ---------------------------------------------------------------------------
DELIVERIES_GROSS = {
    2026: 1.61,                  # FULL-YEAR 2026. SOURCE: Alphaliner Monthly Aug 2026 via COSCO
                                 # interim presentation, 28 Aug 2026: 0.89 delivered Jan-Jul
                                 # + 0.72 remaining. (Linerlytica via Ti says 1.7: cross-check.)
    2027: 3.43,
    2028: 5.98,                  # largest annual figure
    2029: 4.35,
    2030: None,                  # TODO: no sourced figure. See ESTIMATES_2030 below.
}

# 2030 deliveries, ESTIMATE as a range (m TEU). Not sourced: built from sourced numbers.
ESTIMATES_2030 = {
    # low : DERIVED = ORDERBOOK_TOTAL 15.12 - 0.72 (2026 remaining, as of Aug) - 13.76 (2027-29)
    #       = 0.64. A lower bound: the 0.72 is from August while 15.12 is from 28 Oct, so the
    #       true remaining 2026 is smaller (~0.5) and the true 2030+ residual about 0.9.
    "deliveries_low": 0.64,
    # high: ORDERBOOK_TOTAL / 4.5 years of coverage (van Marle, 2026) = 3.36 average annual
    #       delivery rate. Orders placed after Oct 2026 could add to it.
    "deliveries_high": 3.36,
    # mid : midpoint of low and high = 2.0. Consistent with Drewry's 2030 net fleet growth
    #       of 3.2% (DREWRY_NET_GROWTH_ISSUE2): 3.2% x ~46.8 fleet + 0.3-0.7 scrapping = 1.8-2.2.
    "deliveries_mid": 2.0,
}

DELIVERIES_2026_REMAINING = 0.72   # SOURCE: Alphaliner Aug 2026 via COSCO interim, 28 Aug 2026 (as of end Jul)
DELIVERIES_2026_YTD = 1.12         # SOURCE: Braemar via Seatrade/Forwardernews, 20-21 Oct 2026: delivered
                                   # Jan to early Oct 2026. YEAR-TO-DATE, not a full-year figure!
ORDERS_2026 = (4.4, 4.9)           # SOURCE: 4.4 = Alphaliner confirmed; 4.9 = Loadstar 28 Oct 2026
                                   # (includes later-confirmed contracts: interpretation, not verified)

# Alphaliner, older release: ~1,000 newbuildings, 8.5m TEU due in 2027-28
ALPHALINER_2027_28 = {"vessels": 1000, "teu": 8.5}
# Alphaliner via S&P Global / SeaNews, 23 Jul 2026 (original not opened, verify)
ALPHALINER_JUL2026 = {2027: 3.5, 2028: 5.2}
# Alphaliner fleet growth, Oct Monthly Monitor (via PortNews/Splash247, 30 Oct 2026)
ALPHALINER_FLEET_GROWTH = {2027: 0.092, 2028: 0.144}
# NOTE: DELIVERIES_GROSS 2027+2028 = 9.41m (Alphaliner Oct 2026) vs 8.5 / 8.7 (older
# Alphaliner releases): SAME database, different dates. Baseline = latest release (Oct 2026).

ORDERBOOK_COVERAGE_YEARS = (4.0, 4.5)     # of deliveries (van Marle, 2026)
ORDERBOOK_COVERAGE_HISTORICAL = (2.0, 2.5)

# ---------------------------------------------------------------------------
# 4. Fleet growth forecasts (benchmarks to validate the model)
# ---------------------------------------------------------------------------
# BIMCO: fleet capacity growth (Portnews, 2026)
BIMCO_FLEET_GROWTH = {2026: 0.046, 2027: 0.09}

# Drewry: NET fleet growth, i.e. after scrapping (Portnews, 2026). Issue unknown.
DREWRY_NET_GROWTH = {2027: 0.09, 2028: 0.121, 2029: 0.10}
# Drewry Container Forecaster Issue 2 (29 Jun 2026), net: has a 2030 value. Drewry's own
# delivery forecast already includes slippage, so it differs from Alphaliner's schedule.
DREWRY_NET_GROWTH_ISSUE2 = {2026: 0.042, 2027: 0.081, 2028: 0.112, 2029: 0.082, 2030: 0.032}

# ---------------------------------------------------------------------------
# 5. Demand forecasts (placeholders until Req 2 teammate delivers)
# ---------------------------------------------------------------------------
# LEGACY (Req 1 file). It had 6.2% under 2027, but the Req 2 tab of the team doc (Aryan,
# 18 Nov 2026) says Drewry measured 6.2% for 2025, so 6.2% is moved to 2025: most likely a
# labelling error in the Req 1 file. TODO: confirm in the original source. 3.1% for 2026 is
# close to Issue 2 (3.0%). Not used by the model.
DREWRY_THROUGHPUT_GROWTH = {2025: 0.062, 2026: 0.031}
# Drewry 2026 downside if the Hormuz closure drags on (Req 2 tab, 18 Nov 2026)
DREWRY_2026_DOWNSIDE = (0.005, 0.013)
# BIMCO SHIP demand growth 2027 (TEU-miles, NOT volume: do not mix with the volume series
# below, Suez effects are already in it). Req 2 tab, 18 Nov 2026.
BIMCO_SHIP_DEMAND_2027 = {"hormuz_closed": (0.005, 0.025), "hormuz_open": (0.025, 0.045)}
BIMCO_DEMAND_GROWTH_2027 = (0.005, 0.045)  # both cases together, range 0.5% - 4.5%
# Context (same tab): UNCTAD containerized trade +2.3% a year 2026-30; BIMCO volumes +5.1% in
# Jan-Jul 2026; Maersk expects ~4% market growth for 2026; WTO merchandise trade ~+4% in 2027.

# Drewry Container Forecaster: port throughput (volume) growth, one source, all years.
# SOURCE: Issue 1 (31 Mar 2026), Issue 2 (29 Jun 2026) via a research summary; originals not
# opened (UPS-hosted PDF), verify. Issue 3 (30 Sep 2026) only changed the Suez assumption.
DREWRY_THROUGHPUT_ISSUE1 = {2026: 0.018, 2027: 0.036, 2028: 0.028, 2029: 0.026, 2030: 0.025}
DREWRY_THROUGHPUT_ISSUE2 = {2026: 0.030, 2027: 0.042, 2028: 0.023, 2029: 0.029, 2030: 0.025}

# Demand used in the model = Drewry Issue 2 (latest full series). Replaces the UNCTAD
# 2.3% placeholder, which mixed definitions. Drewry gives NO official low/mid/high:
# TODO (Req 2): build low/high from Issue 1 vs Issue 2 and Drewry's 2026 downside case.
DEMAND_GROWTH_PLACEHOLDER = dict(DREWRY_THROUGHPUT_ISSUE2)

# ---------------------------------------------------------------------------
# 6. Capacity absorbed / released (partly Req 3 and 4)
# ---------------------------------------------------------------------------
SUEZ_RETURN_RELEASE = 1.6        # m TEU effective capacity released if Suez
                                 # routing returns (Taylor, 2026)
CONGESTION_SHARE_OF_FLEET = 0.11  # "over 11%" of fleet tied up recently

# Req 3 tab of the team doc (Akshaya, 18 Nov 2026); original sources not stated in the tab.
# NOT in the model: only the Suez release (above) is. If these ease, effective supply rises
# further, so the fan chart is probably biased towards TIGHT. The three figures have
# different dates and may overlap (congestion is partly bunching after the Cape/Suez switch).
DISRUPTIONS_REQ3 = {
    "port_congestion_m_teu": 3.6,       # Nov 2026, "more than 10%" of global capacity
    "vessel_delays_m_teu": 1.7,         # Aug 2026, ~5% of deep-sea capacity
    "cape_share_of_capacity": (0.05, 0.07),   # Sep 2026, share absorbed by longer routing
}
CAPE_RELEASE_AKIB = 2.5           # Req 4 tab (Akib): 6-11% of fleet, "roughly 2.5m TEU" comes back
                                  # when the Cape detour ends

# ---------------------------------------------------------------------------
# 7. Scrapping (NOT in Req 1 -> TODO)
# ---------------------------------------------------------------------------
SCRAPPING = {
    # Drewry Container Forecaster (Heaney, in The Loadstar, 22 Jan 2026):
    # 0.45m in 2026, then 0.7m "each following year". Drewry itself calls
    # this possibly too optimistic; actual scrapping is at a ~20-year low
    # (Alphaliner; BIMCO: <0.3m TEU in the last 5.5 years).
    2026: 0.45,
    2027: 0.70,
    2028: 0.70,
    2029: 0.70,
    2030: None,                  # Drewry horizon ends 2029; no sourced figure
}
# Hint: implied scrapping = gross deliveries - net growth * fleet_start

# ---------------------------------------------------------------------------
# 8. Market indicators
# ---------------------------------------------------------------------------
MAERSK_UTILIZATION = 0.96        # (Taylor, 2026)
MAERSK_HEADHAUL_GROWTH_3Y = 0.25  # ~+25% over three years

# ---------------------------------------------------------------------------
# 9. Orderbook by carrier (Alphaliner via El Estrecho Digital; Marine, 2026)
#    orderbook_teu and fleet_teu in TEU (not millions!)
# ---------------------------------------------------------------------------
CARRIERS = [
    {"rank": 1,  "carrier": "MSC",         "orderbook_teu": 3_379_018, "ships": 183, "fleet_teu": 7_463_394, "ob_ratio": 0.45},
    {"rank": 2,  "carrier": "COSCO Group", "orderbook_teu": 1_884_798, "ships": 155, "fleet_teu": 3_673_704, "ob_ratio": 0.51},
    {"rank": 3,  "carrier": "Maersk",      "orderbook_teu": 1_811_602, "ships": 138, "fleet_teu": 4_714_743, "ob_ratio": 0.38},
    {"rank": 4,  "carrier": "CMA CGM",     "orderbook_teu": 1_682_601, "ships": 162, "fleet_teu": 4_498_424, "ob_ratio": 0.37},
    {"rank": 5,  "carrier": "Evergreen",   "orderbook_teu":   835_348, "ships": 74,  "fleet_teu": 2_057_263, "ob_ratio": 0.41},
    {"rank": 6,  "carrier": "ONE",         "orderbook_teu":   569_000, "ships": 49,  "fleet_teu": 2_213_530, "ob_ratio": 0.26},
    {"rank": 7,  "carrier": "Wan Hai",     "orderbook_teu":   495_800, "ships": 48,  "fleet_teu":   633_064, "ob_ratio": 0.78},
    {"rank": 8,  "carrier": "Hapag-Lloyd", "orderbook_teu":   489_224, "ships": 62,  "fleet_teu": 2_410_123, "ob_ratio": 0.20},
    {"rank": 9,  "carrier": "HMM",         "orderbook_teu":   324_642, "ships": 44,  "fleet_teu": 1_034_348, "ob_ratio": 0.31},
    {"rank": 10, "carrier": "Yang Ming",   "orderbook_teu":   256_660, "ships": 20,  "fleet_teu":   771_280, "ob_ratio": 0.33},
    {"rank": 11, "carrier": "Zim",         "orderbook_teu":   245_216, "ships": 32,  "fleet_teu":   699_460, "ob_ratio": 0.35},
]

# ---------------------------------------------------------------------------
# Quick self-check: run `python data.py`
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    top11 = sum(c["orderbook_teu"] for c in CARRIERS) / 1e6
    print(f"Top-11 carriers orderbook: {top11:.2f}m TEU of {ORDERBOOK_TOTAL}m total")

    print("\nOrderbook ratio check (computed vs. stated):")
    for c in CARRIERS:
        calc = c["orderbook_teu"] / c["fleet_teu"]
        flag = "" if abs(calc - c["ob_ratio"]) < 0.01 else "  <-- check"
        print(f"  {c['carrier']:<12} {calc:.1%} vs {c['ob_ratio']:.0%}{flag}")

    # Orderbook holds only what is NOT delivered yet: use 2026 remaining, not the full year
    known = [v for y, v in DELIVERIES_GROSS.items() if v is not None and y != 2026]
    known.append(DELIVERIES_2026_REMAINING)
    print(f"\nKnown gross deliveries still to come: {sum(known):.2f}m TEU "
          f"({sum(known) / ORDERBOOK_TOTAL:.0%} of orderbook)")
    print(f"Orderbook not yet assigned to a year: "
          f"{ORDERBOOK_TOTAL - sum(known):.2f}m TEU")

    missing = [k for k, v in DELIVERIES_GROSS.items() if v is None]
    print(f"Missing delivery years: {missing}")