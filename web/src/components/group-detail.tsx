import type { ReactNode } from "react";
import { dm, num } from "@/lib/format";
import { addDays } from "@/lib/group-view";
import type { Group, GroupHistory } from "@/lib/site-data";
import { OutlookBadge } from "./outlook-badge";
import { WorldRecent } from "./world-recent";

const Hint = ({ children }: { children: ReactNode }) => <span className="mt-0.5 block text-xs text-fg2">{children}</span>;

/** Detail of the selected group under the DỰ KIẾN panel (phase 14): today's call for every horizon, the recent world
 *  price and the reasons. Every sentence comes from Python (group_data.outlook). */
export function GroupDetail({ g, H, h, horizons, today }: { g: Group; H: GroupHistory; h: number; horizons: number[]; today: string }) {
  const o = g.outlook[h];
  const lag = g.lag;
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
        Chi tiết — {g.name} · hôm nay {dm(today)}: <OutlookBadge bucket={o.bucket} label={o.label} level={o.level} levelLabel={o.level_label} />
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
        tiếp ra sao. Các lần trước đã đúng chưa: <a href="#prediction-history" className="text-accent underline">xem cuối trang ↓</a>
      </Hint>
    </div>
  );
}
