import { dm, num, pct } from "@/lib/format";
import type { MarketRow } from "@/lib/site-data";

const tone = (x: number | null) => (x === null ? "text-fg2" : x > 0 ? "text-up-fg" : x < 0 ? "text-down-fg" : "text-fg2");

/** Latest world prices and their % move over the last 3 / 5 / 7 / 10 trading days. */
export function MarketToday({ rows, horizons }: { rows: MarketRow[]; horizons: number[] }) {
  if (!rows.length) return null;
  return (
    <section className="space-y-2" aria-labelledby="market-title">
      <h2 id="market-title" className="font-semibold">Thị trường hôm nay</h2>
      <div className="overflow-x-auto rounded-xl border border-line bg-card">
        <table className="tabular w-full min-w-[560px] text-sm">
          <thead className="bg-bg text-left text-xs text-fg2">
            <tr>
              <th className="p-2">Giá thế giới</th>
              <th className="p-2">Mới nhất</th>
              {horizons.map((h) => <th key={h} className="p-2 text-right">{h} phiên</th>)}
            </tr>
          </thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.key} className="border-t border-line">
                <td className="p-2 font-medium">{r.label}</td>
                <td className="p-2 whitespace-nowrap">{num(r.value, 2)} {r.unit} <span className="text-xs text-fg2">({dm(r.day)})</span></td>
                {horizons.map((h) => (
                  <td key={h} className={`p-2 text-right ${tone(r.moves[String(h)])}`}>{pct(r.moves[String(h)])}</td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="text-xs text-fg2">
        % so với {horizons.join(" / ")} phiên có dữ liệu trước đó
        {rows.every((r) => r.fx_included) ? ", đã tính tỷ giá" : ", theo giá gốc (chưa tính tỷ giá khi thiếu lịch sử tỷ giá)"}.
        SHFE đã nối qua các lần đổi hợp đồng; &quot;?&quot; = thiếu phiên, không đoán.
      </p>
    </section>
  );
}
