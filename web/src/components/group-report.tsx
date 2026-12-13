"use client";

import { useMemo, useState } from "react";
import type { PeriodKey } from "@/lib/group-view";
import type { Group, WorldSeries } from "@/lib/site-data";
import { GroupChart, type ItemYard } from "./group-chart";
import { GroupTable } from "./group-table";
import { OutlookPanel } from "./outlook-panel";
import { PeriodPicker } from "./period-picker";
import { PredictionHistory } from "./prediction-history";

/** Home page body: outlook rows + detail of the selected group (phase 14) → period → chart → group table → past calls.
 *  Phase 16: the direction does not depend on the horizon (it only uses the world price up to today), so the outlook,
 *  chart and table show ONE call for today (read at the longest horizon, recomputed every morning); the day count is
 *  chosen only where it changes the result — how past calls are scored (PredictionHistory). */
export function GroupReport({ groups, world, yards, horizons, today, generatedAt }: {
  groups: Group[]; world: Record<string, WorldSeries>; yards: Record<string, ItemYard>; horizons: number[]; today: string;
  generatedAt: string;
}) {
  const outlookH = horizons[horizons.length - 1];
  const [period, setPeriod] = useState<PeriodKey>("91");
  const [compare, setCompare] = useState(false);
  const [selected, setSelected] = useState(groups[0].key);
  const [open, setOpen] = useState<string | null>(null);

  const group = groups.find((g) => g.key === selected) ?? groups[0];
  const select = (key: string) => {
    setSelected(key);
    setOpen(key);
  };
  const groupYards = useMemo(
    () => Object.fromEntries(group.items.filter((it) => yards[it.slug]).map((it) => [it.slug, yards[it.slug]])),
    [group, yards],
  );

  return (
    <div className="space-y-5">
      <OutlookPanel groups={groups} horizons={horizons} horizon={outlookH} today={today} generatedAt={generatedAt} selected={group.key}
        onSelect={setSelected} />

      <PeriodPicker periods={group.periods} period={period} compare={compare} onPeriod={setPeriod} onCompare={setCompare} />

      <section id="group-chart" className="scroll-mt-16 rounded-xl border border-line bg-card p-4" aria-label="Biểu đồ theo nhóm">
        <div className="flex flex-wrap gap-1" role="tablist" aria-label="Nhóm">
          {groups.map((g) => (
            <button key={g.key} type="button" role="tab" aria-selected={g.key === group.key} onClick={() => select(g.key)}
              className={`min-h-11 rounded-lg border px-3 text-sm ${g.key === group.key ? "border-accent font-semibold text-accent" : "border-line text-fg2"}`}>
              {g.name}
            </button>
          ))}
        </div>
        <GroupChart group={group} world={world[group.driver]} yards={groupYards} period={group.periods[period]} horizon={outlookH} />
      </section>

      <GroupTable groups={groups} horizon={outlookH} period={period} compare={compare} open={open} selected={group.key}
        onToggle={(k) => { setSelected(k); setOpen(open === k ? null : k); }} />

      <PredictionHistory groups={groups} horizons={horizons} selected={group.key} />

      <p className="text-xs text-fg2">
        <strong className="text-fg">Nhóm</strong> = các loại đi theo cùng một giá thế giới. <strong className="text-fg">Mốc của nhóm</strong> = lần
        báo giá gần nhất của <strong className="text-fg">loại chính</strong> (loại vựa báo giá nhiều nhất); dự kiến so giá thế giới bây giờ
        với phiên trước ngày đó (theo VND). Mức đổi: 1–2% = <strong className="text-fg">nhẹ</strong>, từ 2% ={" "}
        <strong className="text-fg">mạnh</strong>, <strong className="text-fg">rất mạnh</strong> = lớn hơn 90% các lần dao động 2 tuần của
        chính giá thế giới đó (mỗi nhóm một mức). Dự kiến chỉ dựa vào giá thế giới đến hôm nay, nên là <strong className="text-fg">một
        chiều, tính lại mỗi sáng</strong> và có thể đổi ngay ngày mai; mốc {outlookH} ngày chỉ là cách chấm, không phải lời hứa. Nếu
        vựa thường đổi giá chậm hơn N ngày thì mốc N ghi <strong className="text-fg">có thể chưa kịp</strong>.{" "}
        <strong className="text-fg">Độ tin</strong> = số lần loại chính đổi giá đã so được với thế giới: dưới 15 = thấp, 15–24 = vừa, từ 25 = cao.
        Chỉ dự kiến <em>chiều</em>, không đoán giá. &quot;?&quot; = không đủ dữ liệu.
      </p>
    </div>
  );
}
