import { dm, dmy } from "@/lib/format";
import { addDays, byOutlook, column, headline, type Column } from "@/lib/group-view";
import type { Group } from "@/lib/site-data";
import { GroupDetail } from "./group-detail";
import { OutlookBadge } from "./outlook-badge";

const SECTIONS: { col: Column; title: (h: number) => string; tone: string }[] = [
  { col: "up", title: (h) => `▲ CÓ THỂ TĂNG TRONG ${h} NGÀY`, tone: "text-up-fg" },
  { col: "down", title: (h) => `▼ CÓ THỂ GIẢM TRONG ${h} NGÀY`, tone: "text-down-fg" },
  { col: "wait", title: () => "⏱ CẦN ĐỂ Ý", tone: "text-flat-fg" },
  { col: "quiet", title: () => "→ CHƯA CÓ GÌ", tone: "text-fg2" },
];

/** Direction per group for the next h days (phase 14): one-sentence answer, one row per group (click = detail of
 *  that group right below), sections only when non-empty. */
export function OutlookPanel({ groups, horizons, horizon, today, selected, onHorizon, onSelect }: {
  groups: Group[]; horizons: number[]; horizon: number; today: string; selected: string;
  onHorizon: (h: number) => void; onSelect: (key: string) => void;
}) {
  const h = horizon;
  const head = headline(groups, h);
  const until = addDays(today, h);
  const sorted = byOutlook(groups, h);
  const empty = [!head.up.length && "▲ Tăng: không có", !head.down.length && "▼ Giảm: không có"].filter(Boolean);
  const current = groups.find((g) => g.key === selected) ?? sorted[0];

  return (
    <section className="rounded-xl border border-line bg-card p-4" aria-labelledby="outlook-title">
      <div className="flex flex-wrap items-end justify-between gap-2">
        <div>
          <h2 id="outlook-title" className="scroll-mt-16 text-xs font-semibold tracking-wide text-fg2">DỰ KIẾN (TỐI ĐA 10 NGÀY)</h2>
          <div className="mt-1 flex flex-wrap gap-1" role="group" aria-label="Số ngày tới">
            {horizons.map((x) => (
              <button key={x} type="button" onClick={() => onHorizon(x)} aria-pressed={x === h}
                className={`min-h-11 rounded-lg border px-3 text-sm ${x === h ? "border-world bg-world font-semibold text-bg" : "border-line text-fg2"}`}>
                {x} ngày tới
              </button>
            ))}
          </div>
        </div>
        <p className="text-xs text-fg2">Từ {dm(today)} đến {dmy(until)}</p>
      </div>

      <p className="mt-3 text-base">
        <strong>{h} ngày tới:</strong>{" "}
        {head.up.length || head.down.length ? (
          <>
            {head.up.length > 0 && <><strong className="text-up-fg">{head.up.join(", ")}</strong> có thể tăng</>}
            {head.up.length > 0 && head.down.length > 0 && "; "}
            {head.down.length > 0 && <><strong className="text-down-fg">{head.down.join(", ")}</strong> có thể giảm</>}.
          </>
        ) : "chưa nhóm nào chắc tăng hay giảm."}
        {head.watch.length > 0 && (
          <> Để ý {head.watch.map((w, i) => (
            <span key={w.name}>{i > 0 && " và "}<strong>{w.name}</strong> ({w.short})</span>
          ))}.</>
        )}
      </p>
      {empty.length > 0 && <p className="text-xs text-fg2">{empty.join(" · ")}</p>}

      {SECTIONS.map(({ col, title, tone }) => {
        const list = sorted.filter((g) => column(g.outlook[h].bucket) === col);
        if (!list.length) return null;
        return (
          <div key={col} className="mt-3">
            <h3 className={`text-[11px] font-semibold tracking-wide ${tone}`}>{title(h)}</h3>
            <div className="mt-1.5 grid gap-1.5">
              {list.map((g) => {
                const o = g.outlook[h];
                const s = g.history?.summary[h];
                const isSel = g.key === current.key;
                return (
                  <button key={g.key} type="button" onClick={() => onSelect(g.key)} aria-pressed={isSel}
                    className={`grid w-full grid-cols-[1fr_auto] items-center gap-x-3 gap-y-1 rounded-lg border bg-bg px-3 py-2 text-left text-sm hover:border-accent
                      md:grid-cols-[minmax(140px,1.1fr)_minmax(130px,auto)_2fr_auto]
                      ${isSel ? "border-accent shadow-[inset_3px_0_0_var(--accent)]" : "border-line"}`}>
                    <strong>{g.name}</strong>
                    <span className="md:order-none"><OutlookBadge bucket={o.bucket} label={o.label} level={o.level} levelLabel={o.level_label} /></span>
                    <span className="col-span-2 md:col-span-1">
                      {col === "quiet" ? <span className="text-fg2">{o.quiet}</span> : (
                        <>{o.facts.world}{o.facts.fx && <span className="text-xs text-fg2"> · theo VND: {o.facts.fx}</span>}</>
                      )}
                    </span>
                    <span className="col-span-2 text-xs whitespace-nowrap text-accent md:col-span-1">
                      {s && (s.n ? `đúng ${s.right}/${s.n}` : "chưa chấm")}{s && " · "}chi tiết ›
                    </span>
                  </button>
                );
              })}
            </div>
          </div>
        );
      })}

      {current.history && <GroupDetail g={current} H={current.history} h={h} horizons={horizons} today={today} />}
    </section>
  );
}
