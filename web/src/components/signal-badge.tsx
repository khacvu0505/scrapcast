import { arrow, dm, num } from "@/lib/format";
import type { Item } from "@/lib/site-data";

/** World move since the item's last yard price. Coloured only at >= threshold (signal != 0). */
export function SignalBadge({ item, label, threshold }: { item: Item; label: string; threshold: number }) {
  const s = item.since_last;
  if (!s) return null;
  const tone =
    s.signal > 0 ? "bg-up-bg text-up-fg" : s.signal < 0 ? "bg-down-bg text-down-fg" : "border border-line text-fg2";
  return (
    <div className="space-y-1">
      <span className={`tabular inline-block rounded-lg px-2.5 py-1 text-sm font-semibold ${tone}`}>
        {s.pct === null
          ? "Thế giới: chưa đo được"
          : `${label} ${arrow(s.pct)} ${num(Math.abs(s.pct))}% từ ${dm(item.last_day)}`}
      </span>
      {s.signal !== 0 && (
        <p className="text-sm">
          {s.signal < 0
            ? `Thế giới đã giảm ≥ ${num(threshold)}% → vựa có thể hạ giá`
            : `Thế giới đã tăng ≥ ${num(threshold)}% → vựa có thể tăng giá`}
        </p>
      )}
      {s.pct !== null && !s.fx_included && <p className="text-xs text-fg2">(chưa tính tỷ giá)</p>}
      {s.reason && <p className="text-xs text-fg2">{s.reason}</p>}
    </div>
  );
}
