import type { Bucket } from "@/lib/site-data";

const TONE: Record<Bucket, string> = {
  up: "bg-up-bg text-up-fg",
  down: "bg-down-bg text-down-fg",
  watch: "bg-flat-bg text-flat-fg",
  lean: "bg-flat-bg text-flat-fg",
  quiet: "border border-line text-fg2",
  unknown: "border border-line text-fg2",
};

/** "▲ Có thể tăng" / "◐ Nghiêng giảm" / … — the text comes from Python. */
export function OutlookBadge({ bucket, label, className = "" }: { bucket: Bucket; label: string; className?: string }) {
  return (
    <span className={`inline-block rounded-md px-2 py-0.5 text-xs font-semibold whitespace-nowrap ${TONE[bucket]} ${className}`}>
      {label}
    </span>
  );
}

export const dirTone = (x: number | null) => (x === null || Math.abs(x) < 0.05 ? "text-fg2" : x > 0 ? "text-up-fg" : "text-down-fg");
