import { dm } from "@/lib/format";
import { byOutlook, column, headline, lateHorizons, lookList, sharedReason, type Column } from "@/lib/group-view";
import type { Group } from "@/lib/site-data";
import { GroupDetail } from "./group-detail";
import { OutlookBadge } from "./outlook-badge";

const SECTIONS: { col: Column; title: (h: number) => string; tone: string }[] = [
  { col: "up", title: () => "▲ CÓ THỂ TĂNG", tone: "text-up-fg" },
  { col: "down", title: () => "▼ CÓ THỂ GIẢM", tone: "text-down-fg" },
  { col: "wait", title: () => "⏱ CẦN ĐỂ Ý", tone: "text-flat-fg" },
  { col: "quiet", title: () => "→ CHƯA CÓ TÍN HIỆU", tone: "text-fg2" },
];

/** Direction per group (phase 14): one-sentence answer, one row per group (click = detail of that group right below),
 *  sections only when non-empty. Phase 16: no day buttons — ONE call for today (outlook at `horizon` = the longest,
 *  only so a very slow yard still shows "⏱ có thể chưa kịp"), recomputed every morning; per-horizon scores live in the
 *  detail box and in PredictionHistory. Each row says how far the world still is from a ↑/↓ call (`gap`). */
export function OutlookPanel({ groups, horizons, horizon, today, generatedAt, selected, onSelect }: {
  groups: Group[]; horizons: number[]; horizon: number; today: string; generatedAt: string; selected: string;
  onSelect: (key: string) => void;
}) {
  const h = horizon;
  const madeAt = generatedAt.match(/\d{1,2}:\d{2}/)?.[0] ?? "";
  const head = headline(groups, h);
  const looks = lookList(groups);
  const sorted = byOutlook(groups, h);
  const current = groups.find((g) => g.key === selected) ?? sorted[0];

  return (
    <section className="rounded-xl border border-line bg-card p-4" aria-labelledby="outlook-title">
      <div className="flex flex-wrap items-end justify-between gap-2">
        <div>
          <h2 id="outlook-title" className="scroll-mt-16 text-xs font-semibold tracking-wide text-fg2">DỰ KIẾN GIÁ VỰA CÁC NGÀY TỚI</h2>
          <p className="mt-0.5 text-xs text-fg2">
            Lập <strong className="text-fg">{dm(today)}{madeAt && ` lúc ${madeAt}`}</strong> theo giá thế giới mới nhất.{" "}
            {looks.length ? (
              <><strong className="text-fg">Mỗi nhóm có dự kiến và ngày nên xem lại riêng</strong> — tới ngày đó hãy vào xem lại
              (hoặc sớm hơn nếu vựa báo giá mới).</>
            ) : (
              <>Có thể đổi khi thế giới đổi thêm hoặc vựa báo giá mới.</>
            )}
          </p>
        </div>
      </div>

      <p className="mt-3 text-base">
        <strong>Các ngày tới:</strong>{" "}
        {head.up.length || head.down.length ? (
          <>
            {head.up.length > 0 && <><strong className="text-up-fg">{head.up.join(", ")}</strong> có thể tăng</>}
            {head.up.length > 0 && head.down.length > 0 && "; "}
            {head.down.length > 0 && <><strong className="text-down-fg">{head.down.join(", ")}</strong> có thể giảm</>}.
          </>
        ) : "chưa nhóm nào có dấu hiệu tăng hay giảm rõ (giá thế giới chưa đổi đủ 2% từ lần vựa báo giá gần nhất)."}
        {head.watch.length > 0 && (
          <> Để ý {head.watch.map((w, i) => (
            <span key={w.name}>{i > 0 && " và "}<strong>{w.name}</strong> ({w.short})</span>
          ))}.</>
        )}
      </p>
      {looks.length > 0 && (
        <div className="mt-2 rounded-lg border border-accent px-3 py-2 text-sm">
          <strong>Nên xem lại</strong> <span className="text-fg2">(hoặc ngay khi vựa báo giá mới):</span>
          <ul className="mt-0.5">
            {looks.map((l) => (
              <li key={`${l.day}|${l.when}`}>• <strong>{l.when}</strong> — {l.names.join(", ")}</li>
            ))}
          </ul>
          <span className="mt-0.5 block text-xs text-fg2">
            Cách tính: mỗi sáng 06:30 máy tự chạy lại với giá thế giới mới nhất và tốc độ giá thế giới từng nhóm trong dữ liệu đã lưu
            (chưa tính ngày lễ) để chỉnh từng ngày — thế giới nhích gần ngưỡng thì ngày sớm lên, thế giới vẫn đứng yên thì ngày lùi dần.
          </span>
        </div>
      )}

      {SECTIONS.map(({ col, title, tone }) => {
        const list = sorted.filter((g) => column(g.outlook[h].bucket) === col);
        if (!list.length) return null;
        const shared = col === "quiet" ? sharedReason(list.map((g) => g.outlook[h])) : "";
        return (
          <div key={col} className="mt-3">
            <h3 className={`text-[11px] font-semibold tracking-wide ${tone}`}>{title(h)}</h3>
            {col === "quiet" && <p className="mt-0.5 text-xs text-fg2">Giá thế giới chưa nói lên điều gì — vựa vẫn có thể đổi giá.</p>}
            {shared && <p className="mt-0.5 text-xs text-fg2">{shared[0].toUpperCase() + shared.slice(1)}.</p>}
            <div className="mt-1.5 grid gap-1.5">
              {list.map((g) => {
                const o = g.outlook[h];
                const late = lateHorizons(g, horizons);
                const isSel = g.key === current.key;
                const saidAbove = !!shared && [o.quiet, o.gap].filter(Boolean).join(": ") === shared;   // said above the rows
                return (
                  <button key={g.key} type="button" onClick={() => onSelect(g.key)} aria-pressed={isSel}
                    className={`grid w-full grid-cols-[1fr_auto] items-center gap-x-3 gap-y-1 rounded-lg border bg-bg px-3 py-2 text-left text-sm hover:border-accent
                      md:grid-cols-[minmax(140px,1.1fr)_minmax(130px,auto)_2fr_auto]
                      ${isSel ? "border-accent shadow-[inset_3px_0_0_var(--accent)]" : "border-line"}`}>
                    <strong>{g.name}</strong>
                    <span className="md:order-none"><OutlookBadge bucket={o.bucket} label={o.label} level={o.level} levelLabel={o.level_label} /></span>
                    <span className="col-span-2 md:col-span-1">
                      {col === "quiet" ? (!saidAbove && <span className="text-fg2">{o.quiet}</span>) : (
                        <>{o.facts.world}{o.facts.fx && <span className="text-xs text-fg2"> · theo VND: {o.facts.fx}</span>}</>
                      )}
                      {o.gap && !saidAbove && <span className="block text-xs text-fg2">{o.gap}</span>}
                      {o.expect && <span className="block text-xs">⏱ {o.expect}</span>}
                      {g.recheck && <span className="block text-xs">Nên xem lại: <strong>{g.recheck.when || g.recheck.text}</strong></span>}
                      {late.length > 0 && g.lag && (
                        <span className="block text-xs text-flat-fg">
                          ⏱ vựa thường đổi giá sau {g.lag.min}–{g.lag.max} ngày: {late.join(", ")} ngày tới có thể chưa kịp
                        </span>
                      )}
                    </span>
                    <span className="col-span-2 text-xs whitespace-nowrap text-accent md:col-span-1">
                      độ tin {g.trust.level} · mới so được {g.trust.n}/{g.trust.target} lần · chi tiết ›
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
