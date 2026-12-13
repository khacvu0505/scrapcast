/** Mini chart of the last sessions (phase 19, sources page): one bar per session, up above the middle line, down below. */

export interface SparkDay {
  day: string;
  pct: number | null; // that session vs the one before, VND; null = gap (never guessed)
}

export interface SparkBar {
  day: string;
  pct: number | null;
  dir: -1 | 0 | 1; // 0 = flat or unknown
  h: number; // 0..1 share of the half height; 0 for unknown
}

const MIN_SCALE = 1; // % — a row of 0,1% wiggles must not look like big moves

/** Bar heights scaled per row to max(|%| of the row, MIN_SCALE). */
export function sparkBars(days: SparkDay[]): SparkBar[] {
  const scale = Math.max(MIN_SCALE, ...days.map((d) => (d.pct === null ? 0 : Math.abs(d.pct))));
  return days.map(({ day, pct }) => ({
    day,
    pct,
    dir: pct === null || pct === 0 ? 0 : pct > 0 ? 1 : -1,
    h: pct === null ? 0 : Math.abs(pct) / scale,
  }));
}
