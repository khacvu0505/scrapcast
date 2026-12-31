"""ScrapCast settings: paths, which world series drive which yard item, and alert thresholds."""
from pathlib import Path

# Repo layout: <repo>/collector/scrapcast/config.py -> all data lives in <repo>/data (shared with web/)
REPO_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = REPO_ROOT / "data"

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

# Groups on the home page (phase 09): one world driver each; the group follows its MAIN item =
# the item quoted most often (ties: first in this list). Order = display order.
ITEM_GROUPS: tuple[tuple[str, str, tuple[str, ...]], ...] = (
    ("al", "Nhôm các loại", ("Nhôm", "Xingfa + sàn cont", "Đà xô", "Đà trắng (6063)", "Máy xô", "Máy lốc dầu",
                             "Bố thắng xe máy")),
    ("cu", "Đồng", ("Đồng mô tơ", "Đồng phế")),
    ("pb", "Bình ắc quy", ("Bình Honda", "Bình tải")),
    ("fe", "Sắt", ("Sắt",)),
    ("oil", "Nhớt", ("Nhớt",)),
)

# Display names of world series (used by the web app)
SERIES_LABELS: dict[str, str] = {
    "LME_AL_3M": "Nhôm LME", "COMEX_ALI": "Nhôm COMEX", "SHFE_AL": "Nhôm SHFE",
    "LME_CU_3M": "Đồng LME", "COMEX_HG": "Đồng COMEX", "SHFE_CU": "Đồng SHFE",
    "SHFE_RB": "Thép thanh SHFE", "SHFE_HC": "Thép cuộn SHFE", "LME_PB_3M": "Chì LME", "BRENT_FRED": "Dầu Brent",
    "SHFE_PB": "Chì SHFE", "SHFE_AD": "Nhôm đúc SHFE",   # background test only (phase 23), not on the page
    "BRENT_YAHOO": "Dầu Brent (Yahoo)",   # stored only (phase 10); not in ITEM_DRIVERS, so not shown yet
}

# Other spellings seen in Zalo messages -> name used above (matched case-insensitively)
ITEM_ALIASES: dict[str, str] = {
    "bình nhỏ": "Bình Honda", "honda": "Bình Honda", "bình xe máy": "Bình Honda",
    "bình tai": "Bình tải", "bình xe tải": "Bình tải",
    "bố": "Bố thắng xe máy", "bố thắng": "Bố thắng xe máy",
    "xingfa": "Xingfa + sàn cont", "nhôm xingfa": "Xingfa + sàn cont",
    "sắt vụn": "Sắt", "sắt đặc": "Sắt",
    "nhôm máy": "Nhôm", "nhôm xe máy": "Nhôm", "nhôm lốc máy": "Nhôm",   # user 12-11: nhôm máy = nhôm xe máy = Nhôm
}

# Yard price Google Sheet (public by link, read-only CSV export)
SHEET_CSV_URL = ("https://docs.google.com/spreadsheets/d/"
                 "1kRltuPsAz1sLB_X-tmnW70NtMHTkb5gpm7OIIIsBzLg/export?format=csv&gid=0")

# World move (in VND terms) since the item's last yard price that triggers an alert.
ALERT_THRESHOLD_PCT = 2.0
LEAN_PCT = 1.0               # 1–2% world move = "tăng/giảm nhẹ" on the group page (not a signal)
# "Nên xem lại" (phase 16): mornings with possibly new world data = Tue–Sat (the bot reads the previous weekday's session).
# Far from the line: the first morning by which >= RECHECK_CHANCE of past n-session windows moved at least the remaining
# gap, never more than RECHECK_MAX_SESSIONS mornings away. Close to the line (>= LEAN_PCT) or a signal: next morning.
CHECK_WEEKDAYS = (1, 2, 3, 4, 5)   # date.weekday(): Tue..Sat
RECHECK_CHANCE = 0.25
RECHECK_MAX_SESSIONS = 5
# "Rất mạnh" (phase 13, user 12-11): a move bigger than this share of the world series' own |10-session| moves
# in the stored history. Per series, because Brent's usual move (~9%) is far above lead's (~1.4%).
STRONG_QUANTILE = 0.9
STRONG_WINDOW = 10           # sessions (~2 weeks, close to the yards' usual lag)
STRONG_MIN_WINDOWS = 60      # less history than this -> no "rất mạnh" level for that series
# Phase 20 (user 14/12): 2025 world prices are stored for the charts, but "rất mạnh" and "Nên xem lại" keep using
# sessions from this day only, so forecasts stay measured the same way during Giai đoạn 1. Revisit 02/2027.
STATS_FROM = "2026-01-01"

# Evidence report
NOISE_FLOOR_PCT = 0.5        # yard change smaller than this = "no change" (mixed sources)
MATCH_MIN_WORLD_PCT = 1.0    # world must move at least this much to count as a direction match
EVIDENCE_TARGETS = (15, 25)  # price changes per item: first look / trustworthy
EVIDENCE_WINDOW_DAYS = 14    # fixed look-back before each yard change (yards lag the world)
BASE_MAX_DAYS = 14           # phase 18: the world move is measured from the yard's last price CHANGE, at most this many
                             # days back (a repeat quote at the same price no longer resets it; yards lag 10–13 days).
                             # User 13/12: tune later with more data (e.g. per group from its own lag).

# Background test of other world sources (phase 23): scored in data/evidence.md only; the page, Telegram and
# data/signals.csv never read this. Quotes from SHADOW_FROM on are the test (older ones were used to pick the sources).
# Switching a source needs EVIDENCE_TARGETS[0] price changes in total, SHADOW_MIN_NEW of them new, and the user's OK.
SHADOW_SOURCES: dict[str, tuple[str, ...]] = {
    "Nhôm": ("SHFE_AL", "SHFE_AD", "COMEX_ALI"),
    "Xingfa + sàn cont": ("SHFE_AL", "SHFE_AD"),
    "Bình Honda": ("SHFE_PB",),
    "Bình tải": ("SHFE_PB",),
}
SHADOW_FROM = "2027-01-01"
SHADOW_MIN_NEW = 8

# Weekdays on which a market was officially closed (phase 22): no session was missed, so they count like a weekend.
# Key = start of the series key ("LME_AL_3M" -> "LME"). Only dates from the exchange's own notice; never guess one.
# LME: Notice 26/231 (21/09/2026); 2028 list expected ~09/2027. SHFE: 公告〔2026〕302号 (18/12/2026); 2028 list ~12/2027.
MARKET_HOLIDAYS: dict[str, frozenset[str]] = {
    "LME": frozenset({"2026-12-25", "2026-12-28", "2027-01-01", "2027-03-26", "2027-03-29", "2027-05-03", "2027-05-31",
                      "2027-08-30", "2027-12-27", "2027-12-28", "2028-01-03"}),
    "SHFE": frozenset({"2027-01-01",
                       "2027-02-05", "2027-02-08", "2027-02-09", "2027-02-10", "2027-02-11", "2027-02-12",      # Tết
                       "2027-04-05", "2027-05-03", "2027-05-04", "2027-05-05", "2027-06-09", "2027-09-15",
                       "2027-10-01", "2027-10-04", "2027-10-05", "2027-10-06", "2027-10-07"}),
}

# Yards kept APART from our main yard series (phase 15, user 12-11): their quotes never mix with ours, because a steady
# level gap (Hoàng Huân ≈ 1 below on every item) would look like a price move. label -> "Nguồn" values (lower case).
SEPARATE_SOURCES: dict[str, tuple[str, ...]] = {
    "Hoàng Huân": ("phế liệu hoàng huân", "hoàng huân"),
}

# Sanity bounds for a yard price in thousand VND per kg/litre (copper ~320, iron ~8)
YARD_PRICE_MIN, YARD_PRICE_MAX = 0.5, 2000.0
