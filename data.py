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

ORDERBOOK_TOTAL = 16.2           # = 46.5% of active fleet (Taylor, 2026)
ORDERBOOK_RATIO = 0.465          # stated by source; 16.2 / 34.5 = 47.0% (0.5 pp rounding gap)

# Cross-check source: Linerlytica, 21 Sep 2026 (Yang Chen, 2026a)
ORDERBOOK_LINERLYTICA = {"vessels": 1925, "teu": 15.6, "ratio_above": 0.45}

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
    2026: 1.7,                   # FULL-YEAR 2026 (not "remaining"); Linerlytica /
                                 # Clarksons via Ti, 2026. Down from ~2.1 in 2025
    2027: 3.43,
    2028: 5.98,                  # largest annual figure
    2029: 4.35,
    2030: None,                  # TODO: no sourced figure. See ESTIMATES_2030 below.
}

# 2030 deliveries, ESTIMATE as a range (m TEU). Not sourced: built from sourced numbers.
ESTIMATES_2030 = {
    # low : DERIVED LOWER BOUND = ORDERBOOK_TOTAL 16.2 - (1.7+3.43+5.98+4.35). True
    #       value is higher because the orderbook (Sep 2026) holds only the part
    #       of 2026 not yet delivered, while 1.7 is the full year.
    "deliveries_low": 0.74,
    # high: ORDERBOOK_TOTAL / 4.5 years of coverage (van Marle, 2026) = average
    #       annual delivery rate. Orders placed after Sep 2026 could add to it.
    "deliveries_high": 3.6,
    # mid : midpoint of low and high, no independent source. TODO: replace after
    #       finding 2026 deliveries year-to-date (Linerlytica / Alphaliner).
    "deliveries_mid": 2.17,
}

# Alphaliner cross-check: ~1,000 newbuildings, 8.5m TEU due in 2027-28
ALPHALINER_2027_28 = {"vessels": 1000, "teu": 8.5}
# NOTE: DELIVERIES_GROSS 2027+2028 = 9.41m vs Alphaliner 8.5m -> different
# sources / definitions. Pick one as the baseline and explain why.

ORDERBOOK_COVERAGE_YEARS = (4.0, 4.5)     # of deliveries (van Marle, 2026)
ORDERBOOK_COVERAGE_HISTORICAL = (2.0, 2.5)

# ---------------------------------------------------------------------------
# 4. Fleet growth forecasts (benchmarks to validate the model)
# ---------------------------------------------------------------------------
# BIMCO: fleet capacity growth (Portnews, 2026)
BIMCO_FLEET_GROWTH = {2026: 0.046, 2027: 0.09}

# Drewry: NET fleet growth, i.e. after scrapping (Portnews, 2026)
DREWRY_NET_GROWTH = {2027: 0.09, 2028: 0.121, 2029: 0.10}

# ---------------------------------------------------------------------------
# 5. Demand forecasts (placeholders until Req 2 teammate delivers)
# ---------------------------------------------------------------------------
DREWRY_THROUGHPUT_GROWTH = {2026: 0.031, 2027: 0.062}
BIMCO_DEMAND_GROWTH_2027 = (0.005, 0.045)  # range 0.5% - 4.5%

DEMAND_GROWTH_PLACEHOLDER = {
    2026: 0.031,
    2027: 0.062,
    # 2028-30: UNCTAD average containerized-trade growth 2026-30 = 2.3%/yr
    # (UNCTAD, Review of Maritime Transport 2025). Placeholder until Req 2.
    # A per-year table showing 2.7% for 2028-30 was seen but not verified.
    # WARNING: 2026-27 come from Drewry (port throughput), 2028-30 from UNCTAD
    # (containerized trade): different definitions. A 2.3% AVERAGE over 2026-30
    # cannot hold together with 3.1% and 6.2% in the first two years.
    # TODO: get all five years from one source (Req 2).
    2028: 0.023,
    2029: 0.023,
    2030: 0.023,
}

# ---------------------------------------------------------------------------
# 6. Capacity absorbed / released (partly Req 3 and 4)
# ---------------------------------------------------------------------------
SUEZ_RETURN_RELEASE = 1.6        # m TEU effective capacity released if Suez
                                 # routing returns (Taylor, 2026)
CONGESTION_SHARE_OF_FLEET = 0.11  # "over 11%" of fleet tied up recently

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

    known = [v for v in DELIVERIES_GROSS.values() if v is not None]
    print(f"\nKnown gross deliveries: {sum(known):.2f}m TEU "
          f"({sum(known) / ORDERBOOK_TOTAL:.0%} of orderbook)")
    print(f"Orderbook not yet assigned to a year: "
          f"{ORDERBOOK_TOTAL - sum(known):.2f}m TEU")

    missing = [k for k, v in DELIVERIES_GROSS.items() if v is None]
    print(f"Missing delivery years: {missing}")