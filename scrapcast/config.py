"""ScrapCast settings: which world series drive which yard item, and alert thresholds."""

# Yard item (as written in the Google Sheet) -> (primary driver, cross-check series)
ITEM_DRIVERS: dict[str, tuple[str, tuple[str, ...]]] = {
    "Nhôm": ("LME_AL_3M", ("SHFE_AL", "COMEX_ALI")),
    "Xingfa + sàn cont": ("LME_AL_3M", ("SHFE_AL", "COMEX_ALI")),
    "Đà xô": ("LME_AL_3M", ("SHFE_AL", "COMEX_ALI")),
    "Đà trắng (6063)": ("LME_AL_3M", ("SHFE_AL", "COMEX_ALI")),
    "Máy xô": ("LME_AL_3M", ("SHFE_AL", "COMEX_ALI")),
    "Máy lốc dầu": ("LME_AL_3M", ("SHFE_AL", "COMEX_ALI")),
    "Bố thắng xe máy": ("LME_AL_3M", ("SHFE_AL", "COMEX_ALI")),
    "Đồng mô tơ": ("LME_CU_3M", ("SHFE_CU", "COMEX_HG")),
    "Đồng phế": ("LME_CU_3M", ("SHFE_CU", "COMEX_HG")),
    "Sắt": ("SHFE_RB", ("SHFE_HC",)),
    "Bình Honda": ("LME_PB_3M", ()),
    "Bình tải": ("LME_PB_3M", ()),
    "Nhớt": ("BRENT_FRED", ()),
}

# Other spellings seen in Zalo messages -> name used above (matched case-insensitively)
ITEM_ALIASES: dict[str, str] = {
    "bình nhỏ": "Bình Honda", "honda": "Bình Honda", "bình xe máy": "Bình Honda",
    "bình tai": "Bình tải", "bình xe tải": "Bình tải",
    "bố": "Bố thắng xe máy", "bố thắng": "Bố thắng xe máy",
    "xingfa": "Xingfa + sàn cont", "nhôm xingfa": "Xingfa + sàn cont",
    "sắt vụn": "Sắt", "sắt đặc": "Sắt",
}

# Yard price Google Sheet (public by link, read-only CSV export)
SHEET_CSV_URL = ("https://docs.google.com/spreadsheets/d/"
                 "1kRltuPsAz1sLB_X-tmnW70NtMHTkb5gpm7OIIIsBzLg/export?format=csv&gid=0")

# World move (in VND terms) since the item's last yard price that triggers an alert.
ALERT_THRESHOLD_PCT = 2.0

# Evidence report
NOISE_FLOOR_PCT = 0.5        # yard change smaller than this = "no change" (mixed sources)
MATCH_MIN_WORLD_PCT = 1.0    # world must move at least this much to count as a direction match
EVIDENCE_TARGETS = (15, 25)  # price changes per item: first look / trustworthy
EVIDENCE_WINDOW_DAYS = 14    # fixed look-back before each yard change (yards lag the world)

# Sanity bounds for a yard price in thousand VND per kg/litre (copper ~320, iron ~8)
YARD_PRICE_MIN, YARD_PRICE_MAX = 0.5, 2000.0
