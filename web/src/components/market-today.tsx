import { dm, num, pct } from "@/lib/format";
import type { MarketRow } from "@/lib/site-data";

/** Plain words for "N phiên" (trading days, weekends and holidays not counted). */
const SPAN: Record<number, string> = { 1: "Phiên trước", 3: "~3 ngày", 5: "~1 tuần", 7: "~1,5 tuần", 10: "~2 tuần" };

const tone = (x: number | null) => (x === null ? "text-fg2" : x > 0 ? "text-up-fg" : x < 0 ? "text-down-fg" : "text-fg2");

/** Latest world prices and their % move over the last 3 / 5 / 7 / 10 trading days. */
export function MarketToday({ rows, horizons }: { rows: MarketRow[]; horizons: number[] }) {
  if (!rows.length) return null;
  const sorted = [...rows].sort((a, b) => Number(!a.used_for?.main.length) - Number(!b.used_for?.main.length));   // main drivers first
  const hasUse = rows.some((r) => r.used_for);
  return (
    <section className="space-y-2" aria-labelledby="market-title">
      <h2 id="market-title" className="font-semibold">Thị trường hôm nay</h2>
      <p className="text-sm text-fg2">
        <strong className="text-fg">Phiên</strong> = một ngày sàn giao dịch mở cửa (không tính thứ Bảy, Chủ nhật, ngày lễ). Mỗi cột: giá mới
        nhất <strong className="text-fg">so với bấy nhiêu phiên trước</strong>, tính theo VND. <span className="text-up-fg">Xanh = tăng</span>,{" "}
        <span className="text-down-fg">đỏ = giảm</span>.
      </p>
      <div className="overflow-x-auto rounded-xl border border-line bg-card">
        <table className="tabular w-full min-w-[560px] text-sm">
          <thead className="bg-bg text-left text-xs text-fg2">
            <tr>
              <th className="p-2">Giá thế giới</th>
              {hasUse && <th className="p-2">Dùng cho</th>}
              <th className="p-2">Mới nhất</th>
              {horizons.map((h) => (
                <th key={h} className="p-2 text-right whitespace-nowrap">
                  {SPAN[h] ?? `${h} phiên`}{SPAN[h] && <span className="block font-normal">{h} phiên</span>}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {sorted.map((r) => (
              <tr key={r.key} className="border-t border-line">
                <td className="p-2 font-medium">{r.label}</td>
                {hasUse && (
                  <td className="p-2 text-xs">
                    {r.used_for?.main.length ? <strong>{r.used_for.main.join(", ")}</strong>
                      : r.used_for?.check.length ? <span className="text-fg2">đối chiếu {r.used_for.check.join(", ")}</span>
                      : <span className="text-fg2">chỉ lưu</span>}
                  </td>
                )}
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
        Ngày trong ngoặc = phiên mới nhất (Dầu Brent do EIA ra số theo tuần nên thường chậm vài ngày).{" "}
        {rows.every((r) => r.fx_included) ? "% đã tính tỷ giá." : "% theo giá gốc khi thiếu lịch sử tỷ giá."}
        {hasUse && <> <strong>Dùng cho</strong>: in đậm = nguồn chính của nhóm đó; &quot;đối chiếu&quot; = chỉ để so.</>}{" "}
        SHFE đã nối qua các lần đổi hợp đồng; &quot;?&quot; = thiếu phiên, không đoán.
      </p>
    </section>
  );
}
