import { dmy, num, pct } from "@/lib/format";
import type { Point } from "@/lib/site-data";

/** Yard price history, newest first, with the change vs the previous quote. */
export function YardPriceTable({ points, unit }: { points: Point[]; unit: string }) {
  const rows = points.map(([day, price], i) => ({
    day,
    price,
    change: i === 0 ? null : (price / points[i - 1][1] - 1) * 100,
  }));
  return (
    <div className="overflow-hidden rounded-xl border border-line">
      <table className="tabular w-full text-sm">
        <thead className="bg-bg text-left text-xs text-fg2">
          <tr>
            <th className="p-2">Ngày</th>
            <th className="p-2">Giá ({unit})</th>
            <th className="p-2">So với lần trước</th>
          </tr>
        </thead>
        <tbody>
          {[...rows].reverse().map((r) => (
            <tr key={r.day} className="border-t border-line">
              <td className="p-2">{dmy(r.day)}</td>
              <td className="p-2 font-semibold">{num(r.price)}</td>
              <td className="p-2 text-fg2">{r.change === null ? "-" : pct(r.change)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
