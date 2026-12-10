"use client";

import { type Theme, useChosenTheme } from "@/lib/use-theme-key";

const LABEL: Record<Theme, string> = { system: "Tự động", light: "Sáng", dark: "Tối" };
const NEXT: Record<Theme, Theme> = { system: "light", light: "dark", dark: "system" };

/** Script run in <head> before paint so the saved theme never flashes. */
export const THEME_INIT_SCRIPT = `try{var t=localStorage.getItem("theme");if(t==="light"||t==="dark")document.documentElement.classList.add(t)}catch(e){}`;

function apply(theme: Theme) {
  const root = document.documentElement;
  root.classList.remove("light", "dark");
  if (theme !== "system") root.classList.add(theme);
  try {
    if (theme === "system") localStorage.removeItem("theme");
    else localStorage.setItem("theme", theme);
  } catch {
    /* private mode: theme just isn't remembered */
  }
  window.dispatchEvent(new Event("themechange")); // useChosenTheme / useThemeKey re-read
}

export function ThemeToggle({ className = "" }: { className?: string }) {
  const theme = useChosenTheme();
  return (
    <button
      type="button"
      onClick={() => apply(NEXT[theme])}
      className={`min-h-11 rounded-lg border border-line px-3 text-sm text-fg2 hover:text-fg ${className}`}
      aria-label={`Giao diện: ${LABEL[theme]} (bấm để đổi)`}
    >
      {theme === "dark" ? "🌙" : theme === "light" ? "☀️" : "🖥️"} {LABEL[theme]}
    </button>
  );
}
