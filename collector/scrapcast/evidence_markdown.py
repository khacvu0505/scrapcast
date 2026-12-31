"""Render the evidence as Markdown (data/evidence.md) and a short text summary."""
from __future__ import annotations

from statistics import mean, median, pstdev

from scrapcast import config, shadow_report
from scrapcast.evidence_report import ItemEvidence

ARROW = {1: "↑", 0: "→", -1: "↓"}


def _pct(x: float | None) -> str:
    return "?" if x is None else f"{x:+.1f}%"


def _progress(n: int) -> str:
    first, enough = config.EVIDENCE_TARGETS
    bar = "▓" * min(n, enough) + "░" * max(0, enough - n)
    verdict = "đủ tin cậy" if n >= enough else ("bắt đầu xem được" if n >= first else "chưa đủ dữ liệu")
    return f"{bar} {n}/{enough} lần đổi giá ({verdict})"


def _move(m) -> str:
    if m.pct is None:
        return f"? — {m.reason}"
    return _pct(m.pct) + ("" if m.fx_included else " (chưa tính tỷ giá)")


def _tick(ok: bool | None) -> str:
    return "-" if ok is None else ("✔" if ok else "✘")


def _rate(correct: int, n: int) -> str:
    return f"{correct}/{n}" + (f" ({correct / n:.0%})" if n else "")


def item_section(ev: ItemEvidence) -> list[str]:
    lines = [f"## {ev.item}", ""]
    if ev.driver is None:
        return lines + ["Chưa gắn giá thế giới cho mặt hàng này (thêm vào `config.ITEM_DRIVERS`).", ""]
    lines += [f"- Theo dõi: `{ev.driver}` · {len(ev.prices)} ngày có giá · {_progress(len(ev.events))}"]
    if not ev.intervals:
        return lines + ["- Mới có 1 giá, chưa so sánh được.", ""]
    lags = [i.lag_days for i in ev.events if i.lag_days is not None]
    lines += [
        f"- Cùng chiều thế giới khi vựa đổi giá (từ lần báo giá trước): {_rate(*ev.score('match'))}",
        f"- Cùng chiều trong {config.EVIDENCE_WINDOW_DAYS} ngày trước khi vựa đổi giá: {_rate(*ev.score('window_match'))}",
        *(["- Theo từng nguồn: " + " · ".join(f"{k} {_rate(*v) if v[1] else '?'}" for k, v in by_source.items())]
          if (by_source := ev.match_by_source()) else []),
        f"- Độ trễ (ngày): {'chưa đo được' if not lags else f'trung vị {median(lags):g}, từ {min(lags)} đến {max(lags)}'}",
        f"- Quy tắc ±{config.ALERT_THRESHOLD_PCT:g}% đoán đúng: {_rate(*ev.score('rule'))} · "
        f"mốc \"giá không đổi\": {_rate(*ev.score('baseline'))}",
    ]
    if ev.ratios:
        r = [x for _, x in ev.ratios]
        lines.append(f"- Giá vựa / giá thế giới (VND): {mean(r):.0%} (lệch ±{pstdev(r):.0%}, n={len(r)})")
    days = config.EVIDENCE_WINDOW_DAYS
    lines += ["", f"| Từ | Đến | Giá vựa | Đổi | Thế giới | Đối chiếu | Khớp | TG {days} ngày | Khớp {days}n | Trễ |",
              "|---|---|---|---|---|---|---|---|---|---|"]
    for i in ev.intervals:
        cross = " ".join(f"{k}:{_pct(m.pct)}" for k, m in i.cross.items()) or "-"
        lines.append(f"| {i.prev_day} | {i.day} | {i.prev_price:g} → {i.price:g} | {ARROW[i.actual]} {_pct(i.change_pct)} "
                     f"| {_move(i.world)} | {cross} | {_tick(i.match)} | {_move(i.window) if i.window else '-'} "
                     f"| {_tick(i.window_match)} | {'-' if i.lag_days is None else i.lag_days} |")
    return lines + [""]


def _shadow_table(scores: dict, item: shadow_report.ShadowItem) -> list[str]:
    if not any(x.n for x in scores.values()):
        return ["Chưa có lần báo giá nào để chấm.", ""]
    lines = ["| Nguồn | " + " | ".join(f"{h} ngày" for h in scores) + " |", "|---|" + "---|" * len(scores)]
    for s in (item.current, *item.candidates):
        name = config.SERIES_LABELS.get(s, s) + (" (đang dùng)" if s == item.current else "")
        lines.append(f"| {name} | " + " | ".join(f"{x.right[s]}/{x.n}" for x in scores.values()) + " |")
    lines.append("| Đoán \"giữ giá\" | " + " | ".join(f"{x.hold}/{x.n}" for x in scores.values()) + " |")
    lines.append("| Đoán \"luôn giảm\" | " + " | ".join(f"{x.down}/{x.n}" for x in scores.values()) + " |")
    return lines + [""]


def shadow_section(shadow: list[shadow_report.ShadowItem]) -> list[str]:
    start = "/".join(reversed(config.SHADOW_FROM.split("-")))
    lines = ["## So sánh nguồn thử nghiệm (chưa dùng trên trang)", "",
             "Số lần đoán đúng / số lần chấm, cùng quy tắc và cùng các lần báo giá cho mọi nguồn (tính lại, không lấy từ nhật ký).",
             f"Chỉ giá báo từ {start} mới tính là kiểm chứng; giá cũ hơn đã dùng để chọn nguồn nên dễ trông tốt hơn thực tế.",
             "LME và COMEX được tính thêm một phiên so với lúc 06:30, nên bảng hơi có lợi cho hai nguồn này.", ""]
    for it in shadow:
        total, new = it.missing
        lines += [f"### {it.item}", "",
                  f"- Đổi giá: {it.changes}/{config.EVIDENCE_TARGETS[0]} lần, trong đó {it.new_changes}/{config.SHADOW_MIN_NEW} "
                  f"lần từ {start}" + (" → chưa đủ dữ liệu để xét" if total or new else " → đủ để xét")]
        for s in it.candidates:
            if (ok := it.passes(s)) is not None:
                lines.append(f"- {config.SERIES_LABELS.get(s, s)}: " + ("ĐẠT tiêu chí, nên xem xét đổi nguồn" if ok else "chưa đạt tiêu chí"))
        lines += ["", f"Từ {start}:", "", *_shadow_table(it.test, it), f"Trước {start} (chỉ để tham khảo):", "",
                  *_shadow_table(it.before, it)]
    return lines


def render(evidence: list[ItemEvidence], generated_at: str, problems: list[str],
           shadow: list[shadow_report.ShadowItem] = ()) -> str:
    lines = [f"# Bằng chứng: giá vựa có đi theo giá thế giới không?", "",
             f"Cập nhật: {generated_at}. Chỉ dùng giá thế giới có TRƯỚC ngày vựa báo giá.",
             f"Vựa đổi < {config.NOISE_FLOOR_PCT:g}% coi như không đổi; thế giới phải đổi ≥ "
             f"{config.MATCH_MIN_WORLD_PCT:g}% mới tính là cùng chiều.",
             "`?` = chưa có dữ liệu thế giới cho khoảng này (không đoán). "
             "\"Trễ\" = số ngày từ lúc thế giới đổi ≥ ngưỡng đến lúc vựa đổi giá, chỉ tính khi khớp chiều.",
             f"Lưu ý: hai lần đổi giá sát nhau có thể dùng chung cửa sổ {config.EVIDENCE_WINDOW_DAYS} ngày "
             "(một biến động thế giới bị đếm nhiều lần), nên tỉ lệ \"14 ngày\" dễ trông tốt hơn thực tế.", ""]
    for ev in evidence:
        lines += item_section(ev)
    if shadow:
        lines += shadow_section(shadow)
    if problems:
        lines += ["## Dòng trong Sheet bị bỏ qua", ""] + [f"- {p}" for p in problems] + [""]
    return "\n".join(lines)


def summary(evidence: list[ItemEvidence]) -> list[str]:
    """One line per tracked item, reused by the Telegram message."""
    out = []
    for ev in evidence:
        if ev.driver:
            ok, n = ev.score("match")
            out.append(f"{ev.item}: {len(ev.events)}/{config.EVIDENCE_TARGETS[0]} lần đổi giá, khớp chiều {ok}/{n}")
    return out
