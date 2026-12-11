import type { Metadata } from "next";
import { MarketToday } from "@/components/market-today";
import { dm, SOURCE_NAMES } from "@/lib/format";
import { getSiteData } from "@/lib/site-data";

export const metadata: Metadata = { title: "Nguồn dữ liệu — ScrapCast" };

const STATE: Record<string, { label: string; tone: string }> = {
  fresh: { label: "Mới", tone: "text-up-fg" },
  late: { label: "Cũ", tone: "text-flat-fg" },
  failed: { label: "Lỗi", tone: "text-down-fg" },
};

export default function SourcesPage() {
  const data = getSiteData();
  const series = Object.entries(data.world_series);

  return (
    <div className="space-y-6">
      <h1 className="text-xl font-bold">Nguồn dữ liệu</h1>

      <MarketToday rows={data.market} horizons={data.horizons} />

      <section className="space-y-2">
        <h2 className="font-semibold">Lần lấy gần nhất</h2>
        <div className="overflow-hidden rounded-xl border border-line">
          <table className="tabular w-full text-sm">
            <thead className="bg-bg text-left text-xs text-fg2">
              <tr><th className="p-2">Nguồn</th><th className="p-2">Trạng thái</th><th className="p-2">Lúc (UTC)</th></tr>
            </thead>
            <tbody>
              {data.sources.map((s) => (
                <tr key={s.source} className="border-t border-line">
                  <td className="p-2">{SOURCE_NAMES[s.source] ?? s.source}</td>
                  <td className={`p-2 font-semibold ${STATE[s.state]?.tone ?? ""}`}>{STATE[s.state]?.label ?? s.state}</td>
                  <td className="p-2 text-fg2">{s.run_at.slice(0, 16).replace("T", " ")}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section className="space-y-2">
        <h2 className="font-semibold">Chuỗi giá thế giới đã lưu</h2>
        <ul className="grid grid-cols-[repeat(auto-fill,minmax(min(260px,100%),1fr))] gap-2 text-sm">
          {series.map(([key, s]) => (
            <li key={key} className="rounded-xl border border-line bg-card p-3">
              <p className="font-semibold">{s.label}</p>
              <p className="tabular text-fg2">
                {s.points.length} ngày · {dm(s.points[0][0])} → {dm(s.points[s.points.length - 1][0])} · {s.unit}
                {s.chained ? " · đã nối qua các lần đổi hợp đồng" : ""}
              </p>
            </li>
          ))}
        </ul>
      </section>

      <p className="text-xs text-fg2">
        LME qua westmetall.com · SHFE · COMEX qua Yahoo (không chính thức) · dầu Brent từ FRED/EIA · tỷ giá Vietcombank ·
        giá vựa từ Google Sheet. Biểu đồ: Chart.js (MIT).
      </p>
    </div>
  );
}
