"use client";

import { useSyncExternalStore } from "react";

const STALE_HOURS = 36;
const noop = () => () => {};

/**
 * The page is built once a day, so its "fresh" source chips are only true at build time.
 * In the browser, compare the build time with now and warn if the daily run seems to have stopped.
 * Server snapshot = false, so the prerendered HTML and the first client render match.
 */
export function StaleNotice({ generatedAt }: { generatedAt: string }) {
  // generated_at is Vietnam time "YYYY-MM-DD HH:MM"
  const builtMs = Date.parse(`${generatedAt.replace(" ", "T")}:00+07:00`);
  const stale = useSyncExternalStore(
    noop,
    () => Number.isFinite(builtMs) && Date.now() - builtMs > STALE_HOURS * 3_600_000,
    () => false,
  );
  if (!stale) return null;
  return (
    <p role="status" className="rounded-lg border border-down-fg bg-down-bg px-3 py-2 text-sm text-down-fg">
      Trang chưa được cập nhật từ {generatedAt} (giờ VN) — lần chạy hằng ngày có thể đã bị lỗi. Giá bên dưới có thể đã cũ.
    </p>
  );
}
