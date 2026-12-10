import { arrow, dm, num, pct } from "@/lib/format";
import type { Interval } from "@/lib/site-data";

const tick = (ok: boolean | null) => (ok === null ? "-" : ok ? "✔" : "✘");

/** One row per pair of consecutive yard prices: yard change vs world move (evidence). */
export function IntervalsTable({ rows }: { rows: Interval[] }) {
  if (!rows.length) return <p className="text-sm text-fg2">Mới có 1 giá, chưa so sánh được.</p>;
  return (
    <div className="overflow-x-auto rounded-xl border border-line">
      <table className="tabular w-full min-w-[640px] text-sm">
        <thead className="bg-bg text-left text-xs text-fg2">
          <tr>
            <th className="p-2">Từ → Đến</th>
            <th className="p-2">Giá vựa</th>
            <th className="p-2">Vựa đổi</th>
            <th className="p-2">Thế giới (từ lần báo trước)</th>
            <th className="p-2">Khớp</th>
            <th className="p-2">14 ngày trước</th>
            <th className="p-2">Khớp</th>
            <th className="p-2">Trễ</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((r) => (
            <tr key={`${r.prev_day}-${r.day}`} className="border-t border-line align-top">
              <td className="p-2 whitespace-nowrap">{dm(r.prev_day)} → {dm(r.day)}</td>
              <td className="p-2 whitespace-nowrap">{num(r.prev_price)} → {num(r.price)}</td>
              <td className="p-2 whitespace-nowrap">{arrow(r.change_pct)} {pct(r.change_pct)}</td>
              <td className="p-2">
                {pct(r.world_pct)}
                {r.world_pct === null && r.world_reason && <span className="block text-xs text-fg2">{r.world_reason}</span>}
                {r.world_pct !== null && !r.fx_included && <span className="block text-xs text-fg2">chưa tính tỷ giá</span>}
              </td>
              <td className="p-2">{tick(r.match)}</td>
              <td className="p-2">{pct(r.window_pct)}</td>
              <td className="p-2">{tick(r.window_match)}</td>
              <td className="p-2">{r.lag_days === null ? "-" : `${r.lag_days} ngày`}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
