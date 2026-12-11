import type { Bucket, Level } from "@/lib/site-data";

const TONE: Record<Bucket, string> = {
  up: "bg-up-bg text-up-fg",
  down: "bg-down-bg text-down-fg",
  watch: "bg-flat-bg text-flat-fg",
  lean: "bg-flat-bg text-flat-fg",
  quiet: "border border-line text-fg2",
  unknown: "border border-line text-fg2",
};

/** One style per level (phase 13): nhẹ = dashed, mạnh = tinted, rất mạnh = solid with white text. */
const LEVEL_TONE: Record<Level, string> = {
  very_up: "border border-vup bg-vup text-white",
  up: "border border-up-fg bg-up-bg text-up-fg",
  lean_up: "border border-dashed border-up-fg text-up-fg",
  quiet: "border border-line text-fg2",
  lean_down: "border border-dashed border-down-fg text-down-fg",
  down: "border border-down-fg bg-down-bg text-down-fg",
  very_down: "border border-vdown bg-vdown text-white",
  unknown: "border border-dotted border-fg2 text-fg2",
};

const BASE = "inline-block rounded-md px-2 py-0.5 text-xs font-semibold whitespace-nowrap";

/** "▼▼ Giảm rất mạnh" / "↗ Tăng nhẹ" / … — the text comes from Python. */
export function LevelBadge({ level, label, className = "" }: { level: Level; label: string; className?: string }) {
  return <span className={`${BASE} ${LEVEL_TONE[level]} ${className}`}>{label}</span>;
}

/** Outlook of a group: the level badge (+ "⏱ có thể chưa kịp" when the yard is usually slower than the horizon).
 *  Schema 3 data has no level: falls back to the bucket colours. */
export function OutlookBadge({ bucket, label, level, levelLabel, className = "" }: {
  bucket: Bucket; label: string; level?: Level; levelLabel?: string; className?: string;
}) {
  if (!level || !levelLabel) return <span className={`${BASE} ${TONE[bucket]} ${className}`}>{label}</span>;
  return (
    <span className={`inline-flex flex-wrap gap-1 ${className}`}>
      <LevelBadge level={level} label={levelLabel} />
      {bucket === "watch" && <span className={`${BASE} border border-flat-fg bg-flat-bg text-flat-fg`}>⏱ có thể chưa kịp</span>}
    </span>
  );
}

export const dirTone = (x: number | null) => (x === null || Math.abs(x) < 0.05 ? "text-fg2" : x > 0 ? "text-up-fg" : "text-down-fg");
