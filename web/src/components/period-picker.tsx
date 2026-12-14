import { dmFor, dmy } from "@/lib/format";
import { PERIOD_KEYS, type PeriodKey } from "@/lib/group-view";
import type { GroupPeriod } from "@/lib/site-data";

/** Look-back period (3 / 7 / 14 / 30 days, 3 months, since 1 Jan, 12 months) + "compare with the previous period". */
export function PeriodPicker({ periods, period, compare, onPeriod, onCompare }: {
  periods: Record<string, GroupPeriod>; period: PeriodKey; compare: boolean;
  onPeriod: (p: PeriodKey) => void; onCompare: (on: boolean) => void;
}) {
  const p = periods[period];
  return (
    <div className="flex flex-wrap items-end gap-x-6 gap-y-3">
      <div>
        <p className="text-xs font-semibold tracking-wide text-fg2">KHOẢNG THỜI GIAN (NHÌN LẠI)</p>
        <div className="mt-1 flex flex-wrap gap-1" role="group" aria-label="Khoảng thời gian">
          {/* data written before the "3" period existed has no such key: show only the periods present */}
          {PERIOD_KEYS.filter((k) => periods[k]).map((k) => (
            <button key={k} type="button" onClick={() => onPeriod(k)} aria-pressed={k === period}
              className={`min-h-11 rounded-lg border px-3 text-sm ${k === period ? "border-accent font-semibold text-accent" : "border-line text-fg2"}`}>
              {periods[k].label}
            </button>
          ))}
        </div>
        <p className="mt-1 text-xs text-fg2">{dmFor(p.start, p.end)} → {dmy(p.end)}</p>
      </div>
      <label className="flex min-h-11 cursor-pointer items-center gap-2 text-sm">
        <input type="checkbox" checked={compare} onChange={(e) => onCompare(e.target.checked)} className="size-4" />
        So với kỳ trước <span className="text-xs text-fg2">({dmFor(p.prev_start, p.end)} → {dmFor(p.start, p.end)})</span>
      </label>
    </div>
  );
}
