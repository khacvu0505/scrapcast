import Link from "next/link";
import { daysBetween, dm, num } from "@/lib/format";
import type { Item, SiteData } from "@/lib/site-data";
import { SignalBadge } from "./signal-badge";

/** Overview card: latest yard price, world move since then, evidence progress. Links to the detail page. */
export function ItemCard({ item, data }: { item: Item; data: SiteData }) {
  const series = item.driver ? data.world_series[item.driver] : undefined;
  const label = series?.label ?? item.driver ?? "";
  const latest = item.since_last?.latest;
  const ev = item.evidence;
  const target = ev?.targets[0] ?? 15;

  return (
    <Link
      href={`/item/${item.slug}/`}
      className="block min-w-0 rounded-xl border border-line bg-card p-4 [overflow-wrap:anywhere] hover:border-accent"
    >
      <h2 className="text-base font-semibold">{item.item}</h2>
      <p className="tabular mt-1 text-2xl font-bold">
        {num(item.last_price)} <span className="text-sm font-normal text-fg2">{item.unit} · ngày {dm(item.last_day)}</span>
      </p>

      {!item.driver ? (
        <p className="mt-2 text-sm text-fg2">Chưa gắn giá thế giới cho mặt hàng này.</p>
      ) : (
        <div className="mt-2 space-y-2">
          <SignalBadge item={item} label={label} threshold={data.threshold_pct} />
          {latest && (
            <p className="tabular text-xs text-fg2">
              {label}: {num(latest.value, 2)} {latest.unit} ({dm(latest.day)})
              {latest.vnd ? ` ≈ ${num(latest.vnd / 1000)} ${item.unit}` : ""}
              {daysBetween(latest.day, data.today) > 4 ? " — dữ liệu cũ" : ""}
            </p>
          )}
          {ev && (
            <div>
              <div className="h-1.5 overflow-hidden rounded bg-line" aria-hidden>
                <div className="h-full bg-accent" style={{ width: `${Math.min(100, (ev.changes / target) * 100)}%` }} />
              </div>
              <p className="mt-1 text-xs text-fg2">
                Bằng chứng: {ev.changes}/{target} lần đổi giá{ev.changes < target ? " (chưa đủ dữ liệu)" : ""}
                {ev.match[1] ? ` · khớp chiều ${ev.match[0]}/${ev.match[1]}` : ""}
                {ev.window_match[1] ? ` · 14 ngày ${ev.window_match[0]}/${ev.window_match[1]}` : ""}
                {ev.lag ? ` · trễ ~${num(ev.lag.median, 0)} ngày` : ""}
              </p>
            </div>
          )}
        </div>
      )}
    </Link>
  );
}
