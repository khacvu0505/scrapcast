"use client";

import { useState, type ReactNode } from "react";
import { dm, num, signed } from "@/lib/format";
import type { Group, HistoryCall, HistoryRow, HistoryWaiting } from "@/lib/site-data";
import { LevelBadge } from "./outlook-badge";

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

/** "Dự kiến các lần trước — đã đúng chưa?" (phase 13, bottom of the home page). The group follows the DỰ KIẾN panel
 *  (phase 14); the day count is picked HERE (phase 16), because scoring is the only place where it changes the result.
 *  Every number and verdict comes from Python. */
export function PredictionHistory({ groups, horizons, selected }: {
  groups: Group[]; horizons: number[]; selected: string;
}) {
  const [h, setH] = useState(horizons.includes(3) ? 3 : horizons[0]);   // 3 days stays the default
  const withHistory = groups.filter((g) => g.history);
  if (!withHistory.length) return null;                     // schema 3 data: section appears after the next daily run
  const g = withHistory.find((x) => x.key === selected) ?? withHistory[0];
  const H = g.history!;
  const s = H.summary[h];
  const ccy = g.world_unit.split("/")[0];
  const across = horizons.map((x) => `${x} ngày: ${H.summary[x].n ? `${H.summary[x].right}/${H.summary[x].n}` : "–"}`).join(" · ");
  const waiting = H.waiting[h];

  return (
    <section id="prediction-history" className="scroll-mt-16 rounded-xl border border-line bg-card p-4" aria-labelledby="history-title">
      <h2 id="history-title" className="text-lg font-bold">Dự kiến các lần trước — đã đúng chưa?</h2>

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
              <tr><td className="px-2 py-1 text-fg2">So với mốc</td><td className="px-2 py-1">—</td><td className="px-2 py-1">−0,5% → chưa có tín hiệu</td>
                <td className="px-2 py-1">+2% → tăng mạnh</td>
                <td className="px-2 py-1">+1% → tăng nhẹ <span className="text-fg2">(dù giảm so với hôm qua)</span></td></tr>
            </tbody>
          </table>
        </div>
        <strong>Chấm thế nào:</strong> mỗi lần vựa báo giá, nhìn lại <strong>N ngày trước đó</strong> (N = số ngày đang chọn) trang đã nói gì,
        rồi so giá vựa lúc báo với giá vựa sáng hôm đó. Mỗi lần vựa báo giá chấm <strong>một lần</strong> cho mỗi N — N khác nhau có thể cho kết
        quả khác nhau.
      </div>

      <div className="mt-3 flex flex-wrap items-center gap-1" role="group" aria-label="Chấm sau bao nhiêu ngày">
        <span className="mr-1 text-sm text-fg2">Chấm sau:</span>
        {horizons.map((x) => (
          <button key={x} type="button" onClick={() => setH(x)} aria-pressed={x === h}
            className={`min-h-11 rounded-lg border px-3 text-sm ${x === h ? "border-world bg-world font-semibold text-bg" : "border-line text-fg2"}`}>
            {x} ngày
          </button>
        ))}
      </div>
      <p className="mt-2 text-sm text-fg2">
        Nhóm <strong>đi theo ô Dự kiến ở đầu trang</strong> — đang chọn: <strong className="text-fg">{g.name}</strong>{" "}
        (<a href="#outlook-title" className="text-accent underline">đổi ↑</a>).
      </p>

      <div className="mt-2 rounded-lg border border-line bg-bg p-3 text-base">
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
        Vựa đổi ≥ 0,5% mới tính là tăng/giảm. &quot;Chưa có tín hiệu&quot; được chấm là đúng khi vựa giữ giá. &quot;Cứ đoán vựa giữ giá&quot; là cách đoán đơn giản
        nhất — trang chỉ có ích nếu đúng nhiều hơn cách này. Dưới {s.target} lần = chưa đủ để tin. Lần chưa báo lại thì chưa chấm.
        Ô &quot;–&quot; = chưa có lần báo giá nào có dự kiến đủ N ngày trước. <strong>Tính lại</strong> = dự kiến của những sáng trước khi bot bắt
        đầu ghi{H.logged_from ? ` (${dm(H.logged_from)})` : ""}, tính bằng giá thế giới có trước sáng hôm đó và giá vựa trong Sheet hôm nay
        (giá nhập trễ cũng được tính); <strong>bot đã ghi</strong> = đúng như trang đã hiện sáng hôm đó.
      </p>
    </section>
  );
}
