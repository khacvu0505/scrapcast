import { SOURCE_NAMES } from "@/lib/format";
import type { SourceStatus } from "@/lib/site-data";

const DOT: Record<SourceStatus["state"], string> = { fresh: "text-up-fg", late: "text-flat-fg", failed: "text-down-fg" };

/** One chip per data source: green fresh, amber old, red failed. */
export function SourceChips({ sources }: { sources: SourceStatus[] }) {
  return (
    <ul className="flex flex-wrap gap-1.5" aria-label="Tình trạng nguồn dữ liệu">
      {sources.map((s) => (
        <li
          key={s.source}
          className={`rounded-full border px-2.5 py-0.5 text-xs ${s.state === "failed" ? "border-down-fg text-down-fg" : "border-line text-fg2"}`}
        >
          <span className={DOT[s.state]} aria-hidden>
            ●{" "}
          </span>
          {SOURCE_NAMES[s.source] ?? s.source}
          {s.state === "failed" ? " lỗi" : s.state === "late" ? " (cũ)" : ""}
        </li>
      ))}
    </ul>
  );
}
