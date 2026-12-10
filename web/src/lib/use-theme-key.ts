"use client";

import { useSyncExternalStore } from "react";

export type Theme = "system" | "light" | "dark";

function subscribe(onChange: () => void) {
  const media = window.matchMedia("(prefers-color-scheme: dark)");
  window.addEventListener("themechange", onChange);
  media.addEventListener("change", onChange);
  return () => {
    window.removeEventListener("themechange", onChange);
    media.removeEventListener("change", onChange);
  };
}

const chosenTheme = (): Theme => {
  const c = document.documentElement.classList;
  return c.contains("dark") ? "dark" : c.contains("light") ? "light" : "system";
};

/** The theme the user picked (system / light / dark). Server snapshot: "system". */
export function useChosenTheme(): Theme {
  return useSyncExternalStore(subscribe, chosenTheme, () => "system");
}

/**
 * A string that changes whenever the effective colours change (picked theme or OS dark mode).
 * "server" during prerender, so components can skip colour-dependent rendering until hydrated.
 */
export function useThemeKey(): string {
  return useSyncExternalStore(
    subscribe,
    () => `${chosenTheme()}|${window.matchMedia("(prefers-color-scheme: dark)").matches}`,
    () => "server",
  );
}
