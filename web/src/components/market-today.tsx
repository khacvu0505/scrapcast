"use client";

import { Fragment, useState } from "react";
import { dm, num, pct } from "@/lib/format";
import type { MarketRow } from "@/lib/site-data";
import { sparkBars, type SparkDay } from "@/lib/spark";

/** Plain words for "N phiên" (trading days, weekends and holidays not counted). */
const SPAN: Record<number, string> = { 1: "Phiên trước", 3: "~3 ngày", 5: "~1 tuần", 7: "~1,5 tuần", 10: "~2 tuần" };
const LONG = 10; // "2 tuần" column (phase 19)

const tone = (x: number | null) => (x === null ? "text-fg2" : x > 0 ? "text-up-fg" : x < 0 ? "text-down-fg" : "text-fg2");

const BAR_W = 7, GAP = 2, H = 28;

/** One bar per session: green up from the middle line, red down; a grey dot = no number (gap). */
function Sparkline({ days }: { days: SparkDay[] }) {
  const bars = sparkBars(days);
  const w = bars.length * (BAR_W + GAP);
  const mid = H / 2;
  return (
    <svg width={w} height={H} viewBox={`0 0 ${w} ${H}`} role="img"
      aria-label={bars.map((b) => `${dm(b.day)} ${pct(b.pct)}`).join(", ")}>
      <line x1={0} x2={w} y1={mid} y2={mid} stroke="var(--line)" />
      {bars.map((b, i) => {
        const x = i * (BAR_W + GAP);
        const len = Math.max(b.dir ? 1.5 : 0, b.h * (mid - 1));
        return (
          <g key={b.day}>
            <title>{`${dm(b.day)}: ${pct(b.pct)}`}</title>
            {b.pct === null ? <circle cx={x + BAR_W / 2} cy={mid} r={1.5} fill="var(--fg2)" />
              : <rect x={x} width={BAR_W} y={b.dir > 0 ? mid - len : mid} height={b.dir ? len : 1}
                  fill={b.dir > 0 ? "var(--up-fg)" : b.dir < 0 ? "var(--down-fg)" : "var(--fg2)"} rx={1} />}
          </g>
        );
      })}
    </svg>
  );
}

/** Latest world prices. Phase 19: % of the last session, % over ~2 weeks, and a 10-session mini chart (click a row = every day);
 *  older data without `daily` keeps the 5 "N phiên" columns. */
export function MarketToday({ rows, horizons }: { rows: MarketRow[]; horizons: number[] }) {
  const [open, setOpen] = useState<string | null>(null);
  if (!rows.length) return null;
  const sorted = [...rows].sort((a, b) => Number(!a.used_for?.main.length) - Number(!b.used_for?.main.length));   // main drivers first
  const hasUse = rows.some((r) => r.used_for);
  const spark = rows.some((r) => r.daily?.length);
  const cols = spark ? [1, LONG] : horizons;
  const nCols = 2 + (hasUse ? 1 : 0) + cols.length + (spark ? 1 : 0);

  return (
    <section className="space-y-2" aria-labelledby="market-title">
      <h2 id="market-title" className="font-semibold">Thị trường hôm nay</h2>
      <p className="text-sm text-fg2">
        <strong className="text-fg">Phiên</strong> = một ngày sàn giao dịch mở cửa (không tính thứ Bảy, Chủ nhật, ngày lễ). % tính theo VND;{" "}
        <span className="text-up-fg">xanh = tăng</span>, <span className="text-down-fg">đỏ = giảm</span>.
        {spark && <> Cột cuối: <strong className="text-fg">mỗi vạch = 1 phiên</strong> (cũ → mới) — nhiều vạch đỏ = giảm đều;
          1 vạch đỏ dài = giảm mạnh 1 ngày. Bấm vào dòng để xem % từng ngày.</>}
      </p>
      <div className="overflow-x-auto rounded-xl border border-line bg-card">
        <table className="tabular w-full min-w-[560px] text-sm">
          <thead className="bg-bg text-left text-xs text-fg2">
            <tr>
              <th className="p-2">Giá thế giới</th>
              {hasUse && <th className="p-2">Dùng cho</th>}
              <th className="p-2">Mới nhất</th>
              {cols.map((h) => (
                <th key={h} className="p-2 text-right whitespace-nowrap">
                  {spark ? (h === 1 ? "Phiên gần nhất" : "2 tuần") : SPAN[h] ?? `${h} phiên`}
                  <span className="block font-normal">{h} phiên</span>
                </th>
              ))}
              {spark && <th className="p-2 whitespace-nowrap">10 phiên gần nhất</th>}
            </tr>
          </thead>
          <tbody>
            {sorted.map((r) => {
              const isOpen = open === r.key && !!r.daily?.length;
              return (
                <Fragment key={r.key}>
                  <tr className={`border-t border-line ${spark ? "cursor-pointer hover:bg-bg" : ""}`}
                    onClick={spark ? () => setOpen(isOpen ? null : r.key) : undefined} aria-expanded={spark ? isOpen : undefined}>
                    <td className="p-2 font-medium">{r.label}</td>
                    {hasUse && (
                      <td className="p-2 text-xs">
                        {r.used_for?.main.length ? <strong>{r.used_for.main.join(", ")}</strong>
                          : r.used_for?.check.length ? <span className="text-fg2">đối chiếu {r.used_for.check.join(", ")}</span>
                          : <span className="text-fg2">chỉ lưu</span>}
                      </td>
                    )}
                    <td className="p-2 whitespace-nowrap">{num(r.value, 2)} {r.unit} <span className="text-xs text-fg2">({dm(r.day)})</span></td>
                    {cols.map((h) => (
                      <td key={h} className={`p-2 text-right ${tone(r.moves[String(h)])}`}>{pct(r.moves[String(h)])}</td>
                    ))}
                    {spark && <td className="p-2">{r.daily?.length ? <Sparkline days={r.daily} /> : <span className="text-fg2">?</span>}</td>}
                  </tr>
                  {isOpen && (
                    <tr className="bg-bg">
                      <td colSpan={nCols} className="p-2 text-xs">
                        {r.daily!.map((d, i) => (
                          <span key={d.day}>{i > 0 && " · "}{dm(d.day)} <span className={tone(d.pct)}>{pct(d.pct)}</span></span>
                        ))}
                      </td>
                    </tr>
                  )}
                </Fragment>
              );
            })}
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
