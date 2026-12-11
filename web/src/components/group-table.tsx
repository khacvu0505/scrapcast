import Link from "next/link";
import { Fragment, type ReactNode } from "react";
import { dm, num, signed } from "@/lib/format";
import { byColumn, type PeriodKey } from "@/lib/group-view";
import type { Group, GroupStats } from "@/lib/site-data";
import { dirTone, OutlookBadge } from "./outlook-badge";

function Delta({ x }: { x: number | null }) {
  const arrowChar = x === null || Math.abs(x) < 0.05 ? "→" : x > 0 ? "↑" : "↓";
  return <span className={`block font-semibold ${dirTone(x)}`}>{x === null ? "?" : `${arrowChar} ${num(Math.abs(x))}%`}</span>;
}

const Prev = ({ children }: { children: ReactNode }) => <span className="block text-[11px] text-fg2">{children}</span>;

/** One row per group: yard and world change in the chosen period, outlook + why, confidence. Click = item prices. */
export function GroupTable({ groups, horizon, period, compare, open, selected, onToggle }: {
  groups: Group[]; horizon: number; period: PeriodKey; compare: boolean; open: string | null; selected: string;
  onToggle: (key: string) => void;
}) {
  const h = horizon;
  return (
    <div className="overflow-x-auto rounded-xl border border-line bg-card">
      <table className="tabular w-full min-w-[860px] text-sm">
        <thead className="bg-bg text-right text-[11px] font-semibold tracking-wide text-fg2">
          <tr>
            <th className="p-2.5 text-left">NHÓM</th>
            <th className="p-2.5">GIÁ VỰA NHÓM<span className="block font-normal tracking-normal">đổi trong kỳ</span></th>
            <th className="p-2.5">VỰA ĐỔI GIÁ<span className="block font-normal tracking-normal">số ngày đổi trong kỳ</span></th>
            <th className="p-2.5">GIÁ THẾ GIỚI<span className="block font-normal tracking-normal">đổi trong kỳ (theo VND)</span></th>
            <th className="p-2.5 text-left">DỰ KIẾN {h} NGÀY TỚI<span className="block font-normal tracking-normal">chiều · vì sao</span></th>
            <th className="p-2.5">ĐỘ TIN<span className="block font-normal tracking-normal">số lần để so</span></th>
          </tr>
        </thead>
        <tbody>
          {byColumn(groups, h).map((g) => {
            const p = g.periods[period];
            const prev: GroupStats | null = compare ? p.prev : null;
            const o = g.outlook[h];
            const isOpen = open === g.key;
            return (
              <Fragment key={g.key}>
                <tr className={`border-t border-line align-top ${selected === g.key ? "bg-bg shadow-[inset_3px_0_0_var(--accent)]" : ""}`}>
                  <td className="p-2.5 text-left">
                    <button type="button" onClick={() => onToggle(g.key)} aria-expanded={isOpen}
                      className="min-h-11 text-left hover:text-accent">
                      <strong>{g.name}</strong>{" "}
                      <span className="text-[11px] text-fg2">{isOpen ? "▾" : "▸"} {g.items.length} loại</span>
                      <span className="block text-xs text-fg2">theo {g.world_label} · loại chính: {g.main}</span>
                    </button>
                  </td>
                  <td className="p-2.5 text-right">
                    <Delta x={p.yard_pct} />
                    {p.yard_from && <Prev>từ {dm(p.yard_from)} (lần báo giá đầu)</Prev>}
                    {prev && <Prev>kỳ trước: {prev.yard_pct === null ? "?" : `${num(prev.yard_pct)}%`}</Prev>}
                  </td>
                  <td className="p-2.5 text-right">
                    <span className="font-semibold">{p.change_days}</span>
                    {prev && <Prev>kỳ trước: {prev.change_days}</Prev>}
                  </td>
                  <td className="p-2.5 text-right">
                    <Delta x={p.world_pct} />
                    {p.world_from && <Prev>chỉ có từ {dm(p.world_from)}</Prev>}
                    {p.world_pct !== null && !p.world_fx && <Prev>theo giá gốc (thiếu tỷ giá)</Prev>}
                    {p.world_src_pct !== null && p.world_fx_pct !== null && (
                      <Prev>{g.world_unit.split("/")[0]} {signed(p.world_src_pct)} · tỷ giá {signed(p.world_fx_pct)}</Prev>
                    )}
                    {prev && <Prev>kỳ trước: {prev.world_pct === null ? "?" : `${num(prev.world_pct)}%`}</Prev>}
                  </td>
                  <td className="p-2.5 text-left">
                    <OutlookBadge bucket={o.bucket} label={o.label} level={o.level} levelLabel={o.level_label} />
                    <span className="mt-0.5 block text-xs text-fg2">{o.why}</span>
                  </td>
                  <td className="p-2.5 text-right">
                    <span className="font-semibold">{g.trust.level}</span>
                    <Prev>{g.trust.n}/{g.trust.target}</Prev>
                  </td>
                </tr>
                {isOpen && (
                  <tr>
                    <td colSpan={6} className="bg-bg px-3 pt-1.5 pb-3 pl-7">
                      <p className="text-[11px] font-semibold tracking-wide text-fg2">GIÁ TỪNG LOẠI (BÁO GẦN NHẤT)</p>
                      <div className="mt-1 grid grid-cols-[repeat(auto-fill,minmax(190px,1fr))] gap-1.5">
                        {g.items.map((it) => (
                          <Link key={it.slug} href={`/item/${it.slug}/`}
                            className="rounded-lg border border-line bg-card px-2.5 py-1.5 hover:border-accent">
                            {it.item}
                            <span className="block">
                              <strong className="text-base">{num(it.last_price)}</strong>{" "}
                              <span className="text-xs text-fg2">{it.unit} · {dm(it.last_day)}</span>
                            </span>
                            <Prev>
                              {it.prev_price === null ? "mới có 1 lần báo giá"
                                : `lần trước ${num(it.prev_price)} (${signed(it.change_pct)})`}
                            </Prev>
                            {it.others?.map((o) => (
                              <Prev key={o.source}>
                                vựa {o.source}: <strong className="text-fg">{num(o.last_price)}</strong> ({dm(o.last_day)})
                              </Prev>
                            ))}
                          </Link>
                        ))}
                      </div>
                    </td>
                  </tr>
                )}
              </Fragment>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
