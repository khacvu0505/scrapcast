import type { ReactNode } from "react";
import { dm, num } from "@/lib/format";
import { addDays } from "@/lib/group-view";
import type { Group, GroupHistory } from "@/lib/site-data";
import { OutlookBadge } from "./outlook-badge";
import { WorldRecent } from "./world-recent";

const Hint = ({ children }: { children: ReactNode }) => <span className="mt-0.5 block text-xs text-fg2">{children}</span>;

/** Detail of the selected group under the DỰ KIẾN panel (phase 14): today's call ONCE (phase 16: the direction is the
 *  same for every horizon and is recomputed every morning), how far the world still is from a ↑/↓ call, then per horizon
 *  how often such calls were right vs "cứ đoán giữ giá" and — only when there is a signal — whether the yard usually
 *  reacts within N days. Every sentence and score comes from Python. */
export function GroupDetail({ g, H, h, horizons, today }: { g: Group; H: GroupHistory; h: number; horizons: number[]; today: string }) {
  const o = g.outlook[h];
  const lag = g.lag;
  const signal = o.bucket === "up" || o.bucket === "down" || o.bucket === "watch";   // ≥ threshold: "kịp?" matters
  const mainPrice = g.items.find((i) => i.item === g.main)?.last_price;
  const reasons: ReactNode[] = o.bucket === "unknown" ? [<>{o.why}</>] : [
    <><strong>Giá thế giới:</strong> {o.facts.world}{o.facts.fx && <> — theo VND, gồm <strong>{o.facts.fx}</strong></>}
      {mainPrice !== undefined && <> (lần vựa báo giá {g.main}: {num(mainPrice)})</>}.</>,
    ...(o.level_note ? [<><strong>Mức đổi:</strong> {o.level_note}</>] : []),
  ];
  reasons.push(<><strong>Vựa thường chậm:</strong> {lag ? <>vựa thường đổi giá sau <strong>{o.facts.lag}</strong> khi thế giới đổi.</> : "chưa biết vựa thường đổi giá sau bao lâu."}</>);
  reasons.push(<><strong>Trước đây:</strong> {o.facts.hist === "chưa có" ? "chưa có lần nào để so." : `vựa đi ${o.facts.hist} lần với thế giới.`}</>);
  reasons.push(<><strong>Độ tin:</strong> {g.trust.level} ({g.trust.n}/{g.trust.target} lần loại chính đổi giá đã so được với thế giới).</>);

  return (
    <div id="group-detail" className="mt-3 scroll-mt-16 rounded-lg border border-accent p-3">
      <h3 className="flex flex-wrap items-center gap-1.5 text-base font-semibold">
        Chi tiết — {g.name} · các ngày tới (lập {dm(today)}): <OutlookBadge bucket={o.bucket} label={o.label} level={o.level} levelLabel={o.level_label} />
      </h3>
      <p className="mt-2 rounded-md bg-bg px-2.5 py-1.5 text-sm">
        <strong>Một dự kiến chung cho các ngày tới</strong>, lập sáng nay và tính lại mỗi sáng. Trang chỉ dựa vào giá thế giới{" "}
        <strong>đến hôm nay</strong>, không đoán thế giới sẽ đi tiếp ra sao, nên không có dự báo riêng cho {horizons.join(", ")} ngày và
        có thể đổi ngay ngày mai.
        {o.gap && <> Hiện tại: <strong>{o.gap}</strong>.</>}
        {g.recheck && <> Nên xem lại: <strong>{g.recheck.text}</strong>, hoặc ngay khi vựa báo giá mới.</>}
      </p>
      <p className="mt-3 text-sm font-semibold">Các lần trước, dự báo kiểu này đúng bao nhiêu?</p>
      <div className="mt-1 overflow-x-auto">
        <table className={`tabular w-full text-sm ${signal ? "min-w-[640px]" : "min-w-[520px]"}`}>
          <thead className="bg-bg text-[11px] font-semibold tracking-wide text-fg2">
            <tr>
              <th className="p-2 text-left">CHẤM SAU</th>
              {signal && <th className="p-2 text-left">VỰA KỊP ĐỔI GIÁ?</th>}
              <th className="p-2 text-right">TRANG ĐÚNG</th>
              <th className="p-2 text-right">NẾU CỨ ĐOÁN &quot;GIỮ GIÁ&quot;</th>
            </tr>
          </thead>
          <tbody>
            {horizons.map((n) => {
              const s = H.summary[n];
              return (
                <tr key={n} className="border-t border-line align-top">
                  <td className="p-2"><strong>{n} ngày</strong> <Hint>lần chấm tới: nếu vựa báo giá ngày {dm(addDays(today, n))}</Hint></td>
                  {signal && (
                    <td className="p-2">
                      {g.outlook[n].bucket === "watch"
                        ? <span className="inline-block rounded-md border border-flat-fg bg-flat-bg px-2 py-0.5 text-xs font-semibold text-flat-fg">⏱ có thể chưa kịp</span>
                        : lag ? "kịp" : <span className="text-fg2">chưa biết vựa chậm bao lâu</span>}
                    </td>
                  )}
                  <td className="p-2 text-right">
                    {s.n ? <>đúng <strong>{s.right}/{s.n}</strong></> : <span className="text-fg2">chưa chấm được</span>}
                  </td>
                  <td className="p-2 text-right text-fg2">{s.n ? `${s.hold}/${s.n}` : "–"}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
      <Hint>
        Dưới {H.summary[horizons[0]].target} lần = chưa đủ để tin. Trang chỉ có ích nếu đúng nhiều hơn cột &quot;cứ đoán giữ giá&quot;.
      </Hint>
      <WorldRecent recent={H.recent} label={g.world_label} unit={g.world_unit} />
      <ul className="mt-2.5 list-disc space-y-1 pl-5 text-sm">
        {reasons.map((r, i) => <li key={i}>{r}</li>)}
      </ul>
      <Hint>
        Từng lần vựa báo giá, trang đã nói gì và đúng hay sai: <a href="#prediction-history" className="text-accent underline">xem cuối trang ↓</a>
      </Hint>
    </div>
  );
}
