import { dm, pct } from "@/lib/format";
import type { HorizonScore, LoggedSignal, SignalOutcome } from "@/lib/site-data";

const MIN_N = 15;
const rate = (ok: number, n: number) => (n ? `${ok}/${n} (${Math.round((ok / n) * 100)}%)` : "-");
const SIGNAL = { 1: "↑ có thể tăng", 0: "→ không tín hiệu", [-1]: "↓ có thể giảm" } as const;

/**
 * Per horizon: how often a ↑/↓ signal was right, next to the "no change" baseline on the SAME signal
 * episodes (the only fair comparison). Counted per episode: a situation repeated for days counts once.
 */
export function HorizonScores({ scores, horizons }: { scores: Record<string, HorizonScore>; horizons: number[] }) {
  return (
    <div className="overflow-x-auto rounded-xl border border-line">
      <table className="tabular w-full min-w-[600px] text-sm">
        <thead className="bg-bg text-left text-xs text-fg2">
          <tr>
            <th className="p-2">Sau</th>
            <th className="p-2">Tín hiệu ↑↓ đúng</th>
            <th className="p-2">&quot;Không đổi&quot; đúng (cùng các lần đó)</th>
            <th className="p-2">Mọi lần: đúng / &quot;không đổi&quot;</th>
            <th className="p-2">Không tính</th>
          </tr>
        </thead>
        <tbody>
          {horizons.map((h) => {
            const s = scores[String(h)];
            return (
              <tr key={h} className="border-t border-line align-top">
                <td className="p-2 whitespace-nowrap">{h} ngày</td>
                <td className="p-2">
                  {s ? rate(s.signal_hits, s.signals) : "-"}
                  {(!s || s.signals < MIN_N) && <span className="block text-xs text-fg2">chưa đủ dữ liệu (cần {MIN_N})</span>}
                </td>
                <td className="p-2">{s ? rate(s.signal_baseline, s.signals) : "-"}</td>
                <td className="p-2">{s ? `${rate(s.correct, s.n)} / ${rate(s.baseline, s.n)}` : "-"}</td>
                <td className="p-2 text-xs text-fg2">
                  {s ? `${s.no_quote} chưa có giá mới · ${s.excluded} không rõ / giá gốc đã sửa` : "-"}
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}

function cell(o: SignalOutcome | null) {
  if (o === null) return <span className="text-fg2">chờ</span>;
  if (o.status === "no_quote") return <span className="text-fg2" title="Không có giá vựa mới trong khoảng này">–</span>;
  if (o.status === "unknown") return <span className="text-fg2" title="Hôm đó chưa đo được giá thế giới">không rõ</span>;
  if (o.status === "base_changed") return <span className="text-fg2" title="Giá vựa gốc đã được sửa hoặc nhập muộn">giá gốc đã sửa</span>;
  return (
    <span className={o.correct ? "text-up-fg" : "text-down-fg"}>
      {o.correct ? "✔" : "✘"} <span className="text-xs">{pct(o.yard_change_pct ?? 0)}</span>
    </span>
  );
}

/** Signals the page showed each day and what the yard did 3 / 5 / 7 / 10 days later. */
export function SignalsTable({ signals, horizons }: { signals: LoggedSignal[]; horizons: number[] }) {
  if (!signals.length) return <p className="text-sm text-fg2">Chưa có tín hiệu nào được ghi (bắt đầu ghi từ lần chạy hằng ngày).</p>;
  return (
    <div className="overflow-x-auto rounded-xl border border-line">
      <table className="tabular w-full min-w-[620px] text-sm">
        <thead className="bg-bg text-left text-xs text-fg2">
          <tr>
            <th className="p-2">Ngày</th><th className="p-2">Thế giới</th><th className="p-2">Tín hiệu</th>
            {horizons.map((h) => <th key={h} className="p-2">Sau {h} ngày</th>)}
          </tr>
        </thead>
        <tbody>
          {signals.map((s) => (
            <tr key={s.date} className="border-t border-line">
              <td className="p-2">{dm(s.date)}</td>
              <td className="p-2">{pct(s.world_pct)}</td>
              <td className="p-2 whitespace-nowrap">{SIGNAL[s.signal]}</td>
              {horizons.map((h) => <td key={h} className="p-2">{cell(s.outcomes[String(h)])}</td>)}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
