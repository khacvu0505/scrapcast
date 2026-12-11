import { dm, dmy } from "@/lib/format";
import { addDays, byOutlook, column, headline, type Column } from "@/lib/group-view";
import type { Group } from "@/lib/site-data";
import { OutlookBadge } from "./outlook-badge";

const COLUMNS: { col: Exclude<Column, "quiet">; title: (h: number) => string; tone: string }[] = [
  { col: "up", title: (h) => `▲ CÓ THỂ TĂNG TRONG ${h} NGÀY`, tone: "text-up-fg" },
  { col: "down", title: (h) => `▼ CÓ THỂ GIẢM TRONG ${h} NGÀY`, tone: "text-down-fg" },
  { col: "wait", title: () => "⏱ CẦN ĐỂ Ý", tone: "text-flat-fg" },
];

/** Direction per group for the next h days: one-sentence answer, then only the non-empty columns. */
export function OutlookPanel({ groups, horizons, horizon, today, onHorizon, onSelect }: {
  groups: Group[]; horizons: number[]; horizon: number; today: string;
  onHorizon: (h: number) => void; onSelect: (key: string) => void;
}) {
  const h = horizon;
  const head = headline(groups, h);
  const until = addDays(today, h);
  const sorted = byOutlook(groups, h);
  const empty = [!head.up.length && "▲ Tăng: không có", !head.down.length && "▼ Giảm: không có"].filter(Boolean);

  return (
    <section className="rounded-xl border border-line bg-card p-4" aria-labelledby="outlook-title">
      <div className="flex flex-wrap items-end justify-between gap-2">
        <div>
          <h2 id="outlook-title" className="text-xs font-semibold tracking-wide text-fg2">DỰ KIẾN (TỐI ĐA 10 NGÀY)</h2>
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

      <div className="mt-3 grid grid-cols-[repeat(auto-fit,minmax(min(250px,100%),1fr))] items-start gap-2.5">
        {COLUMNS.map(({ col, title, tone }) => {
          const list = sorted.filter((g) => column(g.outlook[h].bucket) === col);
          if (!list.length) return null;
          return (
            <div key={col} className="rounded-lg border border-line bg-bg p-2.5">
              <h3 className={`text-xs font-semibold tracking-wide ${tone}`}>{title(h)}</h3>
              {list.map((g) => {
                const o = g.outlook[h];
                return (
                  <button key={g.key} type="button" onClick={() => onSelect(g.key)}
                    className="mt-1.5 block w-full rounded-lg border border-line bg-card px-2.5 py-2 text-left hover:border-accent">
                    <span className="flex flex-wrap items-center gap-1.5">
                      <strong className={o.dir > 0 ? "text-up-fg" : "text-down-fg"} aria-hidden>{o.dir > 0 ? "▲" : "▼"}</strong>
                      <strong>{g.name}</strong>
                      <OutlookBadge bucket={o.bucket} label={o.label} level={o.level} levelLabel={o.level_label} />
                    </span>
                    <dl className="mt-1.5 grid grid-cols-[max-content_1fr] gap-x-2.5 gap-y-0.5 text-sm">
                      <dt className="text-fg2">Thế giới</dt>
                      <dd>{o.facts.world}{o.facts.fx && <span className="block text-xs text-fg2">theo VND: {o.facts.fx}</span>}</dd>
                      <dt className="text-fg2">Vựa thường đổi sau</dt><dd>{o.facts.lag}</dd>
                      <dt className="text-fg2">Lần trước</dt><dd>{o.facts.hist}</dd>
                      <dt className="text-fg2">Độ tin</dt><dd>{g.trust.level} ({g.trust.n}/{g.trust.target})</dd>
                    </dl>
                    {o.note && <span className="mt-1 block text-xs text-fg2">{o.note}</span>}
                  </button>
                );
              })}
            </div>
          );
        })}
        {head.quiet.length > 0 && (
          <div className="rounded-lg border border-line bg-bg p-2.5">
            <h3 className="text-xs font-semibold tracking-wide text-fg2">→ CHƯA CÓ GÌ</h3>
            <ul className="mt-1 space-y-1 text-sm text-fg2">
              {head.quiet.map((q) => (
                <li key={q.reason}><strong className="text-fg">{q.names.join(" · ")}</strong> — {q.reason}</li>
              ))}
            </ul>
          </div>
        )}
      </div>
    </section>
  );
}
