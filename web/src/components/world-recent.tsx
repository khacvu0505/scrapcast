import { dm, num, signed } from "@/lib/format";
import type { GroupHistory } from "@/lib/site-data";

const W = 600;
const H = 70;

/** Last ~10 world sessions: a small line, the mốc (dashed + dot) and one chip per session with % vs the mốc.
 *  Values in the series' own unit (SHFE chained), the same numbers as the big chart. */
export function WorldRecent({ recent, label, unit }: { recent: GroupHistory["recent"]; label: string; unit: string }) {
  const pts = recent.points;
  if (!pts.length) return null;
  const vals = pts.map((p) => p.value);
  const lo = Math.min(...vals);
  const hi = Math.max(...vals);
  const pad = (hi - lo) * 0.15 || 1;
  const x = (i: number) => 6 + (i * (W - 12)) / Math.max(pts.length - 1, 1);
  const y = (v: number) => H - 6 - ((v - lo + pad) / (hi - lo + 2 * pad)) * (H - 12);
  const bi = pts.findIndex((p) => p.base);
  const base = recent.base;
  const ccy = unit.split("/")[0];

  return (
    <div className="mt-3 rounded-lg border border-line bg-bg p-2.5">
      <p className="text-[11px] font-semibold tracking-wide text-fg2">GIÁ THẾ GIỚI GẦN ĐÂY — {label} ({unit})</p>
      <svg viewBox={`0 0 ${W} ${H}`} preserveAspectRatio="none" className="mt-1 block h-[70px] w-full" role="img"
        aria-label={`${label}: ${pts.length} phiên gần nhất, từ ${dm(pts[0].day)} đến ${dm(pts[pts.length - 1].day)}`}>
        {base && (
          <line x1={0} x2={W} y1={y(base.value)} y2={y(base.value)} stroke="var(--accent)" strokeDasharray="4 4"
            strokeWidth={1} vectorEffect="non-scaling-stroke" />
        )}
        <polyline points={pts.map((p, i) => `${x(i)},${y(p.value)}`).join(" ")} fill="none" stroke="var(--fg2)"
          strokeWidth={2} vectorEffect="non-scaling-stroke" />
        {bi >= 0 && base && <circle cx={x(bi)} cy={y(base.value)} r={4} fill="var(--accent)" />}
        <circle cx={x(pts.length - 1)} cy={y(vals[vals.length - 1])} r={4} fill="var(--fg)" />
      </svg>
      <ul className="tabular mt-1.5 flex flex-wrap gap-x-1.5 gap-y-1 text-xs">
        {pts.map((p) => (
          <li key={p.day} className={`rounded-md border px-1.5 py-px whitespace-nowrap ${p.base ? "border-accent" : "border-line"}`}>
            {dm(p.day)} <strong>{num(p.value, 2)}</strong>{" "}
            {p.base ? <span className="text-fg2">← mốc ({recent.base_text ?? `vựa báo ${dm(recent.quote_day)}`})</span>
              : p.pct !== null && (
                <span className={Math.abs(p.pct) < 1 ? "text-fg2" : p.pct > 0 ? "font-semibold text-up-fg" : "font-semibold text-down-fg"}>
                  {signed(p.pct)}
                </span>
              )}
          </li>
        ))}
      </ul>
      <p className="mt-1 text-xs text-fg2">
        Đường đứt nét = mốc: phiên cuối đã có trước {recent.base_text ?? `lúc vựa báo giá ${dm(recent.quote_day)}`}. % = so với mốc, theo {ccy}; tổng theo VND ở
        dòng &quot;Giá thế giới&quot; bên dưới. Phiên mới nhất có thể chậm 1 ngày (sàn đóng cửa sau giờ VN).
      </p>
    </div>
  );
}
