"use client";

import { useMemo, useState } from "react";
import type { PeriodKey } from "@/lib/group-view";
import type { Group, WorldSeries } from "@/lib/site-data";
import { GroupChart, type ItemYard } from "./group-chart";
import { GroupTable } from "./group-table";
import { OutlookPanel } from "./outlook-panel";
import { PeriodPicker } from "./period-picker";
import { PredictionHistory } from "./prediction-history";

/** Home page body (phase 09): outlook by group → period → chart of one group → group table. */
export function GroupReport({ groups, world, yards, horizons, today }: {
  groups: Group[]; world: Record<string, WorldSeries>; yards: Record<string, ItemYard>; horizons: number[]; today: string;
}) {
  const [horizon, setHorizon] = useState(horizons[0]);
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
      <OutlookPanel groups={groups} horizons={horizons} horizon={horizon} today={today}
        onHorizon={setHorizon} onSelect={(k) => { select(k); document.getElementById("group-chart")?.scrollIntoView({ behavior: "smooth" }); }} />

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
        <GroupChart group={group} world={world[group.driver]} yards={groupYards} period={group.periods[period]} horizon={horizon} />
      </section>

      <GroupTable groups={groups} horizon={horizon} period={period} compare={compare} open={open} selected={group.key}
        onToggle={(k) => { setSelected(k); setOpen(open === k ? null : k); }} />

      <PredictionHistory groups={groups} horizons={horizons} horizon={horizon} selected={group.key} today={today}
        onHorizon={setHorizon} onGroup={setSelected} />

      <p className="text-xs text-fg2">
        <strong className="text-fg">Nhóm</strong> = các loại đi theo cùng một giá thế giới. <strong className="text-fg">Mốc của nhóm</strong> = lần
        báo giá gần nhất của <strong className="text-fg">loại chính</strong> (loại vựa báo giá nhiều nhất); dự kiến so giá thế giới bây giờ
        với phiên trước ngày đó (theo VND). Mức đổi: 1–2% = <strong className="text-fg">nhẹ</strong>, từ 2% ={" "}
        <strong className="text-fg">mạnh</strong>, <strong className="text-fg">rất mạnh</strong> = lớn hơn 90% các lần dao động 2 tuần của
        chính giá thế giới đó (mỗi nhóm một mức). Nếu vựa thường đổi chậm hơn số ngày đã chọn → <strong className="text-fg">cần để ý</strong>.{" "}
        <strong className="text-fg">Độ tin</strong> = số lần loại chính đổi giá đã so được với thế giới: dưới 15 = thấp, 15–24 = vừa, từ 25 = cao.
        Chỉ dự kiến <em>chiều</em>, không đoán giá. &quot;?&quot; = không đủ dữ liệu.
      </p>
    </div>
  );
}
