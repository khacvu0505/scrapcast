// Vietnamese number/date formatting shared by server and client components.

export const num = (x: number, digits = 1) =>
  x.toLocaleString("vi-VN", { maximumFractionDigits: digits });

/** "2026-12-05" -> "05/12" */
export const dm = (iso: string) => `${iso.slice(8, 10)}/${iso.slice(5, 7)}`;

/** "2026-12-05" -> "05/12/2026" */
export const dmy = (iso: string) => `${iso.slice(8, 10)}/${iso.slice(5, 7)}/${iso.slice(0, 4)}`;

/** dd/mm when `iso` is in the same year as `ref`, else dd/mm/yyyy ("12 tháng" spans two years). */
export const dmFor = (iso: string, ref: string) => (iso.slice(0, 4) === ref.slice(0, 4) ? dm(iso) : dmy(iso));

export const pct = (x: number | null, digits = 1) =>
  x === null ? "?" : `${x > 0 ? "+" : ""}${num(x, digits)}%`;

/** "+2,2%" / "−13,2%" / "0%" (same style as the Python sentences); "?" when unknown. */
export const signed = (x: number | null, digits = 1) => {
  if (x === null) return "?";
  const s = num(Math.abs(x), digits);
  return s === "0" ? "0%" : `${x > 0 ? "+" : "−"}${s}%`;
};

export const arrow = (x: number | null) => (x === null ? "" : x > 0 ? "↑" : x < 0 ? "↓" : "→");

/** Days between two ISO dates (b - a). */
export const daysBetween = (a: string, b: string) => Math.round((Date.parse(b) - Date.parse(a)) / 86_400_000);

export const SOURCE_NAMES: Record<string, string> = {
  "westmetall:CU": "LME đồng",
  "westmetall:AL": "LME nhôm",
  "westmetall:PB": "LME chì",
  vietcombank: "Tỷ giá VCB",
  "fred:brent": "Dầu Brent",
  "yahoo:HG=F": "COMEX đồng",
  "yahoo:ALI=F": "COMEX nhôm",
  "yahoo:BZ=F": "Dầu Brent (Yahoo)",
  shfe: "SHFE",
  collector: "Bộ thu thập",
};
