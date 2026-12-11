"use client";

import type { ReactNode } from "react";
import { dm, num, signed } from "@/lib/format";
import { addDays } from "@/lib/group-view";
import type { Group, GroupHistory, HistoryCall, HistoryRow, HistoryWaiting } from "@/lib/site-data";
import { LevelBadge, OutlookBadge } from "./outlook-badge";
import { WorldRecent } from "./world-recent";

const Hint = ({ children }: { children: ReactNode }) => <span className="mt-0.5 block text-xs text-fg2">{children}</span>;

function Source({ logged }: { logged: boolean }) {
  return (
    <span className={`rounded-full border px-2 py-px text-[11px] whitespace-nowrap ${logged ? "border-accent text-accent" : "border-line text-fg2"}`}>
      {logged ? "bot đã ghi" : "tính lại"}
    </span>
  );
}

/** "↘ Giảm nhẹ −1,2% so với mốc 05/12 (53) (USD −1% · tỷ giá −0,2%)" */
function Call({ c, ccy }: { c: HistoryCall; ccy: string }) {
  return (
    <>
      <LevelBadge level={c.level} label={c.label} /> {signed(c.pct)} so với mốc {dm(c.base_day)} ({num(c.base_price)})
      {c.src !== null && <span className="text-xs text-fg2"> ({ccy} {signed(c.src)} · tỷ giá {signed(c.fx)})</span>}
    </>
  );
}

const HINT_TONE: Record<string, string> = { same: "border-up-fg", opp: "border-down-fg" };

function WaitingRow({ w, ccy }: { w: HistoryWaiting; ccy: string }) {
  return (
    <tr className="border-t border-line align-top">
      <td className="p-2.5"><span className="text-fg2">Chưa báo lại</span><Hint>lần cuối {dm(w.last_day)} · {num(w.last_price)}</Hint></td>
      <td className="p-2.5">
        Nếu vựa báo giá <strong>ngày mai {dm(w.tomorrow)}</strong> → chấm dự kiến sáng <strong>{dm(w.call_day)}</strong>:{" "}
        {w.call ? <Call c={w.call} ccy={ccy} /> : <span className="text-fg2">sáng đó chưa có dự kiến</span>}
        {w.hint && (
          <span className={`mt-1.5 block rounded-md border border-dashed px-2 py-1 text-xs text-fg2 ${HINT_TONE[w.hint.tone] ?? "border-fg2"}`}>
            <strong>Gợi ý, chưa phải kết quả vựa:</strong> {w.hint.text}
          </span>
        )}
        <Hint>
          Dự kiến hôm nay ({dm(w.today_call.day)}): <Call c={w.today_call} ccy={ccy} /> — sẽ được chấm nếu vựa báo giá ngày {dm(w.scored_if)}.
        </Hint>
      </td>
      <td className="p-2.5"><span className="font-semibold text-fg2">Đang chờ vựa báo giá</span>
        <Hint>giá vựa đang là {num(w.last_price)} (từ {dm(w.last_day)})</Hint></td>
      <td className="p-2.5"><Source logged={w.today_call.logged} /></td>
    </tr>
  );
}

function QuoteRow({ r, ccy }: { r: HistoryRow; ccy: string }) {
  const head = (
    <td className="p-2.5"><strong>{dm(r.day)}</strong> · {num(r.price)}<Hint>lần trước {dm(r.prev_day)} · {num(r.prev_price)}</Hint></td>
  );
  if (!r.call) {
    return (
      <tr className="border-t border-line align-top">
        {head}<td className="p-2.5" colSpan={2}><span className="text-fg2">–</span><Hint>{r.verdict}</Hint></td><td />
      </tr>
    );
  }
  return (
    <tr className="border-t border-line align-top">
      {head}
      <td className="p-2.5">Sáng <strong>{dm(r.call.day)}</strong>: <Call c={r.call} ccy={ccy} /></td>
      <td className="p-2.5">
        {r.status === "scored" ? (
          <>
            <strong className={r.ok ? "text-up-fg" : "text-down-fg"}>{r.verdict}</strong>
            <Hint>vựa {num(r.call.base_price)} → {num(r.price)} ({signed(r.yard_pct)})</Hint>
          </>
        ) : <span className="font-semibold text-fg2">{r.verdict}</span>}
      </td>
      <td className="p-2.5"><Source logged={r.call.logged} /></td>
    </tr>
  );
}

/** Today's call for every horizon + the reasons + the recent world price. */
function Today({ g, H, h, horizons, today }: { g: Group; H: GroupHistory; h: number; horizons: number[]; today: string }) {
  const o = g.outlook[h];
  const lag = g.lag;
  const mainPrice = g.items.find((i) => i.item === g.main)?.last_price;
  const reasons = o.bucket === "unknown" ? [<>{o.why}</>] : [
    <><strong>Giá thế giới:</strong> {o.facts.world}{o.facts.fx && <> — theo VND, gồm <strong>{o.facts.fx}</strong></>} {mainPrice !== undefined && <> (lần vựa báo giá {g.main}: {num(mainPrice)})</>}.</>,
    ...(o.level_note ? [<><strong>Mức đổi:</strong> {o.level_note}</>] : []),
  ];
  reasons.push(<><strong>Vựa thường chậm:</strong> {lag ? <>vựa thường đổi giá sau <strong>{o.facts.lag}</strong> khi thế giới đổi.</> : "chưa biết vựa thường đổi giá sau bao lâu."}</>);
  reasons.push(<><strong>Trước đây:</strong> {o.facts.hist === "chưa có" ? "chưa có lần nào để so." : `vựa đi ${o.facts.hist} lần với thế giới.`}</>);

  return (
    <div className="mt-3 rounded-lg border border-accent p-3">
      <h3 className="flex flex-wrap items-center gap-1.5 text-base font-semibold">
        Hôm nay {dm(today)} — {g.name}: <OutlookBadge bucket={o.bucket} label={o.label} level={o.level} levelLabel={o.level_label} />
      </h3>
      <div className="mt-2 overflow-x-auto">
        <table className="tabular w-full min-w-[640px] text-sm">
          <tbody>
            {horizons.map((n) => {
              const x = g.outlook[n];
              const s = H.summary[n];
              const end = addDays(today, n);
              return (
                <tr key={n} className={`border-t border-line align-top ${n === h ? "bg-bg font-semibold" : ""}`}>
                  <td className="p-2"><strong>{n} ngày tới</strong> <span className="text-fg2">→ {dm(end)}</span></td>
                  <td className="p-2">
                    <OutlookBadge bucket={x.bucket} label={x.label} level={x.level} levelLabel={x.level_label} />
                    {lag && n < lag.min && <Hint>ngắn hơn thời gian vựa thường đổi giá ({lag.min}–{lag.max} ngày)</Hint>}
                  </td>
                  <td className="p-2 text-fg2">chấm nếu vựa báo giá ngày {dm(end)}</td>
                  <td className="p-2">{s.n ? <>trước đây đúng <strong>{s.right}/{s.n}</strong></> : <span className="text-fg2">chưa chấm được lần nào</span>}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
      <WorldRecent recent={H.recent} label={g.world_label} unit={g.world_unit} />
      <ul className="mt-2.5 list-disc space-y-1 pl-5 text-sm">
        {reasons.map((r, i) => <li key={i}>{r}</li>)}
      </ul>
      <Hint>
        Chiều giống nhau cho {horizons.join("/")} ngày: trang chỉ dựa vào giá thế giới <strong>đến hôm nay</strong>, không đoán thế giới sẽ đi
        tiếp ra sao. Mỗi sáng tính lại khi có giá mới.
      </Hint>
    </div>
  );
}

/** Phase 13: "Dự kiến giá vựa — hôm nay, các ngày tới, và các lần trước" (under the group table).
 *  Horizon and group are shared with the rest of the home page. Every number and verdict comes from Python. */
export function PredictionHistory({ groups, horizons, horizon, selected, today, onHorizon, onGroup }: {
  groups: Group[]; horizons: number[]; horizon: number; selected: string; today: string;
  onHorizon: (h: number) => void; onGroup: (key: string) => void;
}) {
  const withHistory = groups.filter((g) => g.history);
  if (!withHistory.length) return null;                     // schema 3 data: section appears after the next daily run
  const g = withHistory.find((x) => x.key === selected) ?? withHistory[0];
  const H = g.history!;
  const h = horizon;
  const s = H.summary[h];
  const ccy = g.world_unit.split("/")[0];
  const across = horizons.map((x) => `${x} ngày: ${H.summary[x].n ? `${H.summary[x].right}/${H.summary[x].n}` : "–"}`).join(" · ");
  const waiting = H.waiting[h];

  return (
    <section id="prediction-history" className="scroll-mt-16 rounded-xl border border-line bg-card p-4" aria-labelledby="history-title">
      <h2 id="history-title" className="text-lg font-bold">Dự kiến giá vựa — hôm nay, các ngày tới, và các lần trước</h2>

      <div className="mt-2 rounded-lg border border-line bg-bg p-3 text-sm">
        <strong>Cách đọc.</strong> <strong>Mốc</strong> = lần vựa báo giá. Mỗi sáng, giá thế giới được so với <strong>mốc</strong> (cộng dồn từ
        lúc vựa báo giá — <em>không</em> so với hôm qua). Khi vựa báo giá lại → đặt mốc mới.
        <div className="mt-1.5 overflow-x-auto">
          <table className="tabular text-sm">
            <thead className="text-[11px] text-fg2">
              <tr><th className="px-2 py-1 text-left">Ví dụ</th><th className="px-2 py-1 text-left">Mốc (vựa báo 51)</th>
                <th className="px-2 py-1 text-left">Sáng 1</th><th className="px-2 py-1 text-left">Sáng 2</th><th className="px-2 py-1 text-left">Sáng 3</th></tr>
            </thead>
            <tbody>
              <tr><td className="px-2 py-1 text-fg2">Giá thế giới</td><td className="px-2 py-1">100</td><td className="px-2 py-1">99,5</td>
                <td className="px-2 py-1">102</td><td className="px-2 py-1">101</td></tr>
              <tr><td className="px-2 py-1 text-fg2">So với mốc</td><td className="px-2 py-1">—</td><td className="px-2 py-1">−0,5% → đứng yên</td>
                <td className="px-2 py-1">+2% → tăng mạnh</td>
                <td className="px-2 py-1">+1% → tăng nhẹ <span className="text-fg2">(dù giảm so với hôm qua)</span></td></tr>
            </tbody>
          </table>
        </div>
        <strong>Chấm thế nào:</strong> mỗi lần vựa báo giá, nhìn lại <strong>N ngày trước đó</strong> (N = số ngày đang chọn) trang đã nói gì,
        rồi so giá vựa lúc báo với giá vựa sáng hôm đó. Mỗi lần vựa báo giá chấm <strong>một lần</strong> cho mỗi N — N khác nhau có thể cho kết
        quả khác nhau.
      </div>

      <div className="mt-3 flex flex-wrap items-end gap-x-6 gap-y-3">
        <div>
          <p className="text-xs font-semibold tracking-wide text-fg2">SỐ NGÀY</p>
          <div className="mt-1 flex flex-wrap gap-1" role="group" aria-label="Số ngày">
            {horizons.map((x) => (
              <button key={x} type="button" onClick={() => onHorizon(x)} aria-pressed={x === h}
                className={`min-h-11 rounded-lg border px-3 text-sm ${x === h ? "border-accent font-semibold text-accent" : "border-line text-fg2"}`}>
                {x} ngày
              </button>
            ))}
          </div>
        </div>
        <div>
          <p className="text-xs font-semibold tracking-wide text-fg2">NHÓM</p>
          <div className="mt-1 flex flex-wrap gap-1" role="group" aria-label="Nhóm">
            {withHistory.map((x) => (
              <button key={x.key} type="button" onClick={() => onGroup(x.key)} aria-pressed={x.key === g.key}
                className={`min-h-11 rounded-lg border px-3 text-sm ${x.key === g.key ? "border-accent font-semibold text-accent" : "border-line text-fg2"}`}>
                {x.name}
              </button>
            ))}
          </div>
        </div>
      </div>

      <Today g={g} H={H} h={h} horizons={horizons} today={today} />

      <p className="mt-4 text-xs font-semibold tracking-wide text-fg2">DỰ KIẾN CÁC LẦN TRƯỚC — ĐÃ ĐÚNG CHƯA?</p>
      <div className="mt-1 rounded-lg border border-line bg-bg p-3 text-base">
        {!s.n ? (
          <>
            <strong>{g.name}:</strong> chưa có lần vựa báo giá nào mà {h} ngày trước đó trang đã có dự kiến — chưa chấm được.
            <Hint>Các mốc khác: {across}</Hint>
          </>
        ) : (
          <>
            <strong>{g.name} — dự kiến {h} ngày trước:</strong> chấm được <strong>{s.n} lần</strong> vựa báo giá. Đúng chiều{" "}
            <strong className="text-up-fg">{s.right} lần</strong>, sai <strong className="text-down-fg">{s.n - s.right} lần</strong>.{" "}
            <span className="text-fg2">(Nếu cứ đoán &quot;vựa giữ giá&quot; thì đúng {s.hold} lần.)</span>
            <span className="mt-2 flex gap-[3px]" aria-hidden>
              {s.marks.map((ok, i) => <span key={i} className={`h-2.5 max-w-9 flex-1 rounded-sm ${ok ? "bg-up-fg" : "bg-down-fg"}`} />)}
            </span>
            <Hint>So các mốc: {across}.{s.n < s.target && ` Mới ${s.n} lần — chưa đủ để tin (cần ${s.target}).`}</Hint>
          </>
        )}
      </div>

      <div className="mt-3 overflow-x-auto rounded-lg border border-line">
        <table className="tabular w-full min-w-[860px] text-sm">
          <thead className="bg-bg text-left text-[11px] font-semibold tracking-wide text-fg2">
            <tr>
              <th className="w-36 p-2.5">VỰA BÁO GIÁ</th>
              <th className="p-2.5">TRANG NÓI GÌ {h} NGÀY TRƯỚC</th>
              <th className="p-2.5">GIÁ VỰA SAU {h} NGÀY — ĐÚNG KHÔNG?</th>
              <th className="p-2.5">NGUỒN</th>
            </tr>
          </thead>
          <tbody>
            {waiting && <WaitingRow w={waiting} ccy={ccy} />}
            {H.rows[h].map((r) => <QuoteRow key={r.day} r={r} ccy={ccy} />)}
            {!waiting && !H.rows[h].length && (
              <tr className="border-t border-line"><td colSpan={4} className="p-2.5 text-fg2">Vựa mới báo giá lần đầu ({dm(H.first_quote)}) — chưa có gì để chấm.</td></tr>
            )}
          </tbody>
        </table>
      </div>

      <h3 className="mt-5 text-base font-semibold">Tổng hợp mọi nhóm</h3>
      <div className="mt-1.5 overflow-x-auto rounded-lg border border-line">
        <table className="tabular w-full min-w-[640px] text-sm">
          <thead className="bg-bg text-right text-[11px] font-semibold tracking-wide text-fg2">
            <tr><th className="p-2.5 text-left">NHÓM</th>{horizons.map((x) => <th key={x} className="p-2.5">{x} NGÀY TRƯỚC</th>)}</tr>
          </thead>
          <tbody>
            {withHistory.map((x) => (
              <tr key={x.key} className={`border-t border-line ${x.key === g.key ? "bg-bg" : ""}`}>
                <td className="p-2.5"><strong>{x.name}</strong> <span className="text-xs text-fg2">· {x.main}</span></td>
                {horizons.map((n) => {
                  const t = x.history!.summary[n];
                  return (
                    <td key={n} className={`p-2.5 text-right ${n === h ? "font-semibold" : ""}`}>
                      {t.n ? <>{t.right}/{t.n} <span className="text-xs font-normal text-fg2">(giữ giá {t.hold}/{t.n})</span></> : "–"}
                    </td>
                  );
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <p className="mt-3 text-xs text-fg2">
        Vựa đổi ≥ 0,5% mới tính là tăng/giảm. &quot;Đứng yên&quot; đúng khi vựa giữ giá. &quot;Cứ đoán vựa giữ giá&quot; là cách đoán đơn giản
        nhất — trang chỉ có ích nếu đúng nhiều hơn cách này. Dưới {s.target} lần = chưa đủ để tin. Lần chưa báo lại thì chưa chấm.
        Ô &quot;–&quot; = chưa có lần báo giá nào có dự kiến đủ N ngày trước. <strong>Tính lại</strong> = dự kiến của những sáng trước khi bot bắt
        đầu ghi{H.logged_from ? ` (${dm(H.logged_from)})` : ""}, tính bằng giá thế giới có trước sáng hôm đó và giá vựa trong Sheet hôm nay
        (giá nhập trễ cũng được tính); <strong>bot đã ghi</strong> = đúng như trang đã hiện sáng hôm đó.
      </p>
    </section>
  );
}
