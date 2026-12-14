"use client";

import { Chart as ChartJS, LinearScale, LineElement, PointElement, Tooltip, type ChartOptions, type Plugin } from "chart.js";
import zoomPlugin from "chartjs-plugin-zoom";
import { useMemo, useRef, useState } from "react";
import { Line } from "react-chartjs-2";
import { midnightTicks, ts } from "@/lib/chart-index";
import { dm, dmFor, dmy, num, signed } from "@/lib/format";
import { addDays, aheadDays, bandsIn, clusterByGap, column, quotesIn, staleTail, valueAt, visibleYRange, yRange } from "@/lib/group-view";
import type { BandKind, Group, GroupPeriod, Point, WorldSeries } from "@/lib/site-data";
import { useThemeKey } from "@/lib/use-theme-key";
import { OutlookBadge } from "./outlook-badge";

ChartJS.register(LinearScale, PointElement, LineElement, Tooltip, zoomPlugin);

export interface ItemYard {
  item: string;
  unit: string;
  yard: Point[];
}

const BAND_FILL: Record<BandKind, string> = { same: "rgba(34,197,94,.16)", opp: "rgba(244,63,94,.16)",
  flat: "rgba(148,163,184,.14)", yard_flat: "rgba(148,163,184,.14)", unknown: "rgba(148,163,184,.06)" };
const KIND: Record<BandKind, string> = { same: "cùng chiều", opp: "ngược chiều", flat: "thế giới gần như đứng yên",
  yard_flat: "vựa chưa đổi giá", unknown: "chưa đo được thế giới" };
const HALF_DAY = 43_200_000;
const MIN_VISIBLE_MS = 7 * 86_400_000; // zoom in to at least 7 days
const LABEL_MIN_PX = 110; // band labels only where they fit

function readColors() {
  const css = getComputedStyle(document.documentElement);
  const v = (name: string) => css.getPropertyValue(name).trim();
  return { fg: v("--fg"), fg2: v("--fg2"), grid: v("--line"), card: v("--card"), yard: v("--yard"), world: v("--world"),
    up: v("--up-fg"), down: v("--down-fg"), lean: v("--flat-fg") };
}

const noIcon = (label: string) => label.replace(/^[▲▼◐⏱→↗↘?]+\s*/, "");

/** World price line (own unit) with the main item's yard quotes as dots ON the line, for one group. */
export function GroupChart({ group, world, yards, period, horizon }: {
  group: Group; world: WorldSeries; yards: Record<string, ItemYard>; period: GroupPeriod; horizon: number;
}) {
  const themeKey = useThemeKey();
  const colors = useMemo(() => (themeKey === "server" ? null : readColors()), [themeKey]);
  const o = group.outlook[horizon];
  const main = yards[group.main_slug];
  const { start, end } = period;
  const c = period.chart;
  const bands = useMemo(() => bandsIn(group.bands, start, end), [group.bands, start, end]);
  // react-chartjs-2 gives `plugins` to Chart.js only when the chart is created: the chart is rebuilt (key)
  // whenever what the plugins draw changes (group, period, horizon, theme) — which also resets the zoom
  const lineKey = `${group.key}|${start}|${horizon}|${themeKey}`;
  const chartRef = useRef<ChartJS<"line">>(null);
  const [zoomedKey, setZoomedKey] = useState<string | null>(null);
  const zoomed = zoomedKey === lineKey;

  const chart = useMemo(() => {
    if (!colors || !main) return null;
    const quotes = quotesIn(main.yard, start, end);
    const v0 = valueAt(world.points, start);
    const line = [
      ...(v0 === null ? [] : [{ x: ts(start), y: v0 }]),
      ...world.points.filter(([d]) => d > start && d <= end).map(([d, y]) => ({ x: ts(d), y })),
    ];
    const dots = quotes.flatMap((q) => {
      const y = valueAt(world.points, q.x);
      return y === null ? [] : [{ x: ts(q.x), y, q }];
    });
    // no session since the last point (weekend, holiday, number not out yet): same value, dashed, one point per day
    const tail = staleTail(world.points, start, end);
    const tailPts = tail ? Array.from({ length: Math.round((ts(tail.to) - ts(tail.from)) / 86_400_000) + 1 },
      (_, i) => ({ x: ts(addDays(tail.from, i)), y: tail.y })) : [];
    const y = yRange(line.map((p) => p.y));
    const ahead = aheadDays(start, end, group.recheck?.day, horizon);
    const xMin = ts(start), xMax = ts(addDays(end, ahead)) + HALF_DAY;
    const baseDay = group.since.day;   // phase 18: where the outlook's world move is measured from
    const firstWorld = world.points.find(([d]) => d >= start);
    const boxColor = { up: colors.up, down: colors.down, wait: colors.lean, quiet: colors.lean }[column(o.bucket)];

    const background: Plugin<"line"> = {
      id: "group-background",
      beforeDatasetsDraw(ch) {
        const a = ch.chartArea, x = ch.scales.x, ctx = ch.ctx;
        const px = (day: string) => x.getPixelForValue(ts(day));
        ctx.save();
        ctx.beginPath(); ctx.rect(a.left, a.top, a.right - a.left, a.bottom - a.top); ctx.clip();
        let labelEnd = -Infinity;
        for (const b of bands) {                       // cùng chiều / ngược chiều between two quotes
          const x0 = px(b.drawFrom), x1 = px(b.to);
          ctx.fillStyle = BAND_FILL[b.kind];
          ctx.fillRect(x0, a.top, x1 - x0, a.bottom - a.top);
          if (x1 - x0 >= LABEL_MIN_PX && x0 >= labelEnd) {
            labelEnd = x1;
            const mid = (x0 + x1) / 2;
            ctx.textAlign = "center";
            ctx.fillStyle = colors.fg;
            ctx.font = "600 11px system-ui";
            ctx.fillText(`Thế giới ${signed(b.world_pct)}`, mid, a.top + 14);
            ctx.fillText(`Vựa ${signed(b.yard_pct)}`, mid, a.top + 28);
            ctx.font = "11px system-ui";
            ctx.fillStyle = colors.fg2;
            ctx.fillText(KIND[b.kind], mid, a.top + 42);
          }
        }
        ctx.strokeStyle = colors.yard;                 // guide on every quote day
        ctx.globalAlpha = 0.45;
        ctx.setLineDash([3, 3]);
        for (const d of dots) {
          const p = x.getPixelForValue(d.x);
          ctx.beginPath(); ctx.moveTo(p, a.top); ctx.lineTo(p, a.bottom); ctx.stroke();
        }
        ctx.globalAlpha = 1;
        if (baseDay && baseDay < end) {                // the stretch the outlook is based on
          const p0 = px(baseDay < start ? start : baseDay), p1 = px(end);
          ctx.strokeStyle = boxColor; ctx.lineWidth = 1.5; ctx.setLineDash([5, 4]);
          ctx.strokeRect(p0, a.top + 2, Math.max(p1 - p0, 4), a.bottom - a.top - 4);
          ctx.lineWidth = 1;
        }
        ctx.setLineDash([]);
        if (firstWorld && firstWorld[0] > addDays(start, 7)) {   // world series starts later than the period
          const xe = px(firstWorld[0]);
          ctx.fillStyle = "rgba(148,163,184,.08)";
          ctx.fillRect(a.left, a.top, xe - a.left, a.bottom - a.top);
          ctx.fillStyle = colors.fg2; ctx.font = "12px system-ui"; ctx.textAlign = "center";
          ctx.fillText(`Chưa có giá ${world.label} trước ${dm(firstWorld[0])}`, (a.left + xe) / 2, (a.top + a.bottom) / 2);
        }
        const xf = x.getPixelForValue(ts(end) + HALF_DAY);   // days ahead
        ctx.fillStyle = "rgba(148,163,184,.12)";
        ctx.fillRect(xf, a.top, a.right - xf, a.bottom - a.top);
        ctx.restore();
      },
    };

    const labels: Plugin<"line"> = {
      id: "group-quote-labels",
      afterDatasetsDraw(ch) {
        const ctx = ch.ctx;
        const a = ch.chartArea;
        const pts = ch.getDatasetMeta(1).data.map((el, i) => ({ px: el.x, py: el.y, price: dots[i].q.price }))
          .filter((p) => p.px >= a.left && p.px <= a.right);   // dots zoomed out of view: no label
        ctx.save();
        ctx.beginPath(); ctx.rect(a.left, a.top - 20, a.right - a.left, a.bottom - a.top + 20); ctx.clip();
        ctx.font = "700 12px system-ui"; ctx.textAlign = "center"; ctx.fillStyle = colors.yard;
        for (const cl of clusterByGap(pts)) {             // close dots share one "a → b" label
          const text = cl.map((p) => num(p.price)).join(" → ");
          const half = ctx.measureText(text).width / 2 + 2;
          // a dot at the edge (e.g. the quote carried in from before a short period): keep the whole label inside
          const xm = Math.min(Math.max((cl[0].px + cl[cl.length - 1].px) / 2, a.left + half), a.right - half);
          ctx.fillText(text, xm, Math.min(...cl.map((p) => p.py)) - 12);
        }
        ctx.restore();
      },
    };

    const tooltipLines = (q: (typeof dots)[number]["q"]) => {
      const head = q.carried ? `Vựa (giá báo ${dm(q.day)}, trước kỳ):` : `Vựa báo giá ${dm(q.day)}:`;
      const lines = Object.values(yards).flatMap((it) => {
        const k = it.yard.findIndex(([d]) => d === q.day);
        if (k < 0) return [];
        const prev = k > 0 ? it.yard[k - 1][1] : null;
        const ch = prev === null ? " (lần đầu)" : ` (${signed((it.yard[k][1] / prev - 1) * 100)})`;
        return [`  ${it.item}: ${num(it.yard[k][1])} ${it.unit}${ch}`];
      });
      return [head, ...lines];
    };

    /** After a zoom / pan: fit the y axis to the visible part; back to the period's range when not zoomed. */
    const fitY = (ch: ChartJS) => {
      const yScale = ch.options.scales?.y as { suggestedMin?: number; suggestedMax?: number } | undefined;
      if (!yScale) return;
      const zoomedNow = ch.isZoomedOrPanned();
      // suggested bounds (as for the full period): round ticks, never two labels squeezed at the top
      const r = (zoomedNow ? visibleYRange(line, ch.scales.x.min, ch.scales.x.max) : null) ?? y;
      yScale.suggestedMin = r?.min;
      yScale.suggestedMax = r?.max;
      ch.update("none");
      setZoomedKey(zoomedNow ? lineKey : null);
    };

    const data = { datasets: [
      { label: world.label, data: line, borderColor: colors.world, backgroundColor: colors.world,
        borderWidth: 2, pointRadius: 0, tension: 0.2 },
      { label: "Giá vựa", data: dots.map(({ x, y: yv }) => ({ x, y: yv })), showLine: false,
        pointRadius: 7, pointHoverRadius: 9, pointBorderWidth: 2.5, pointBorderColor: colors.yard,
        pointBackgroundColor: dots.map((d) => (d.q.carried ? colors.card : colors.yard)) },
      { label: "Chưa có phiên mới", data: tailPts, borderColor: `${colors.world}99`, borderWidth: 1.5, borderDash: [5, 5],
        pointRadius: 0, pointHitRadius: 6, tension: 0 },
    ] };
    const options: ChartOptions<"line"> = {
      maintainAspectRatio: false, animation: false, parsing: false,
      interaction: { mode: "nearest", axis: "x", intersect: false },
      plugins: {
        legend: { display: false },
        tooltip: {
          filter: (item) => !(item.datasetIndex === 2 && item.dataIndex === 0),   // the tail's first point = the real price
          callbacks: {
          title: (items) => dmy(new Date(items[0].parsed.x as number).toISOString().slice(0, 10)),
          label: (ctx) => ctx.datasetIndex === 0
            ? `${world.label}: ${num(ctx.parsed.y as number, 2)} ${world.unit}`
            : ctx.datasetIndex === 2 && tail
              ? [`${world.label}: chưa có phiên mới (sàn nghỉ hoặc chưa ra số)`,
                `  vẫn là giá phiên ${dm(tail.from)}: ${num(tail.y, 2)} ${world.unit}`]
              : tooltipLines(dots[ctx.dataIndex].q),
        } },
        // zoom / pan along time only (phase 12). Plain wheel zooms (user 12-11); x-only also lets a vertical
        // finger swipe keep scrolling the page (the plugin sets touch-action: pan-y).
        zoom: {
          limits: { x: { min: xMin, max: xMax, minRange: MIN_VISIBLE_MS } },
          pan: { enabled: true, mode: "x", onPanComplete: ({ chart: ch }) => fitY(ch) },
          zoom: {
            mode: "x", wheel: { enabled: true, speed: 0.1 }, pinch: { enabled: true },
            // not zoomed + wheel down (= zoom out): let the PAGE scroll instead of trapping the wheel
            onZoomStart: ({ chart: ch, event }) =>
              !(event instanceof WheelEvent && event.deltaY > 0 && !ch.isZoomedOrPanned()),
            onZoomComplete: ({ chart: ch }) => fitY(ch),
          },
        },
      },
      scales: {
        x: { type: "linear", min: xMin, max: xMax,
          afterBuildTicks: (axis) => { axis.ticks = midnightTicks(axis.min, axis.max, 8).map((value) => ({ value })); },
          ticks: { color: colors.fg2, callback: (v) => dmFor(new Date(Number(v)).toISOString().slice(0, 10), end) },
          grid: { display: false } },
        // suggested (not hard) bounds: Chart.js keeps round ticks and never squeezes two labels at the top
        y: { suggestedMin: y?.min, suggestedMax: y?.max,
          ticks: { color: colors.fg2, maxTicksLimit: 5, callback: (v) => num(Number(v), 0) },
          grid: { color: colors.grid } },
      },
    };

    return { data, options, plugins: [background, labels], fitY };
  }, [colors, main, world, start, end, horizon, group.recheck?.day, group.since.day, bands, o.bucket, yards, lineKey]);

  const yardTxt = c.yard_first === null ? `vựa chưa báo giá ${group.main}`
    : c.quotes === 0 ? `vựa chưa báo giá ${group.main} trong kỳ (giá gần nhất ${numQ(c.yard_last)} ${group.unit})`
    : `vựa báo giá ${group.main} ${c.quotes} lần, ${numQ(c.yard_first)} → ${numQ(c.yard_last)} ${group.unit}`;

  return (
    <div>
      <p className="mt-2 text-[15px]">
        <strong>Trong {period.label.toLowerCase()}:</strong> {yardTxt}
        {c.yard_pct !== null && c.quotes > 0 && <> (<strong className={toneOf(c.yard_pct)}>{signed(c.yard_pct)}</strong>)</>}
        {" · "}{world.label} {numQ(c.world_first, 0)} → {numQ(c.world_last, 0)}{" "}
        (<strong className={toneOf(c.world_pct)}>{signed(c.world_pct)}</strong>)
        {c.world_from && <span className="text-xs text-fg2"> (chỉ có từ {dm(c.world_from)})</span>}
        {c.direction ? <> → <strong>{KIND[c.direction]}</strong>.</> : "."}
      </p>
      <p className="mt-1 text-sm">
        <span className="rounded border-[1.5px] border-dashed border-flat-fg px-1.5">
          Từ {group.since.text ?? `lần báo giá cuối (${dm(group.since.day)})`} đến nay
        </span>{" "}
        {group.since.pct === null ? o.quiet
          : <>{world.label} <strong className={toneOf(group.since.pct)}>{signed(group.since.pct)}</strong>
            {group.since.fx_note && <span className="text-xs text-fg2"> (theo VND: {group.since.fx_note})</span>} → {noIcon(o.label)}</>}
      </p>
      <p className="mt-2.5 text-sm font-semibold">
        {world.label} ({world.unit}) · chấm = vựa báo giá {group.main} ({group.unit})
        <span className="ml-2 text-xs font-normal text-fg2">dự kiến các ngày tới:</span>{" "}
        <OutlookBadge bucket={o.bucket} label={o.label} level={o.level} levelLabel={o.level_label} />
      </p>
      <div className="mt-1 flex flex-wrap items-center justify-between gap-2 text-xs text-fg2">
        <span>Kéo ngang để xem trước/sau · cuộn chuột (điện thoại: chụm 2 ngón) để phóng to / thu nhỏ.</span>
        {zoomed && (
          <button type="button" className="min-h-9 rounded-lg border border-line px-3 font-semibold text-accent hover:border-accent"
            onClick={() => { const ch = chartRef.current; if (ch && chart) { ch.resetZoom("none"); chart.fitY(ch); } setZoomedKey(null); }}>
            Đặt lại
          </button>
        )}
      </div>
      <div className="relative mt-1 h-[300px] cursor-grab active:cursor-grabbing">
        {chart && colors && (
          <Line
            ref={chartRef}
            key={lineKey}
            aria-label={`Biểu đồ ${world.label} và giá vựa ${group.main}, ${dm(start)} → ${dmy(end)}`}
            data={chart.data}
            plugins={chart.plugins}
            options={chart.options}
          />
        )}
      </div>
      <div className="mt-2 flex flex-wrap gap-1.5">
        {bands.length ? bands.map((b) => (
          <span key={`${b.from}-${b.to}`} className="rounded-md border border-line px-2 py-0.5 text-xs"
            style={{ background: BAND_FILL[b.kind] }}>
            {dm(b.from)}→{dm(b.to)}: thế giới {signed(b.world_pct)}, vựa {signed(b.yard_pct)} · <strong>{KIND[b.kind]}</strong>
          </span>
        )) : <span className="text-xs text-fg2">Trong kỳ này chưa có 2 lần báo giá liên tiếp để so.</span>}
      </div>
      <p className="mt-2 text-xs text-fg2">
        <Swatch c={BAND_FILL.same} /> cùng chiều · <Swatch c={BAND_FILL.opp} /> ngược chiều ·{" "}
        <Swatch c={BAND_FILL.flat} /> thế giới gần như đứng yên (&lt; 1%) hoặc vựa chưa đổi giá ·{" "}
        <span className="inline-block size-2.5 rounded-full bg-yard align-middle" /> chấm = ngày vựa báo giá, số cạnh chấm ={" "}
        <strong>giá vựa</strong> (chấm nằm trên đường giá thế giới của ngày đó; chấm rỗng = giá báo trước kỳ) · nét gạch mờ = chưa có
        phiên thế giới mới (sàn nghỉ hoặc chưa ra số), vẫn là giá phiên gần nhất · vùng xám bên phải = các ngày tới (tới ngày nên xem lại).
        Thế giới trong dải màu tính theo VND, phiên trước mỗi ngày báo giá.
        {world.chained && ` ${world.label}: đường nối qua các lần đổi hợp đồng — giá mới nhất là giá thật, giá cũ hơn đã điều chỉnh theo.`}
      </p>
    </div>
  );
}

const numQ = (x: number | null, digits = 1) => (x === null ? "?" : num(x, digits));
const toneOf = (x: number | null) => (x === null || Math.abs(x) < 0.05 ? "" : x > 0 ? "text-up-fg" : "text-down-fg");
const Swatch = ({ c }: { c: string }) => <span className="inline-block h-2.5 w-3.5 rounded-sm align-middle" style={{ background: c }} />;
