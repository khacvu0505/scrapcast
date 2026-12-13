import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { IntervalsTable } from "@/components/intervals-table";
import { PriceChart, type ChartSeries } from "@/components/price-chart";
import { SignalBadge } from "@/components/signal-badge";
import { HorizonScores, SignalsTable } from "@/components/signal-scores";
import { YardPriceTable } from "@/components/yard-price-table";
import { dm, num, signed } from "@/lib/format";
import { getItem, getSiteData } from "@/lib/site-data";

// Static export: every item page is built ahead of time; unknown slugs are 404.
export const dynamicParams = false;

// A static export refuses an empty list, which would stop the whole deploy when the Sheet is empty.
// The placeholder slug matches no item, so it renders the 404 page.
const EMPTY_PLACEHOLDER = "chua-co-du-lieu";

export function generateStaticParams() {
  const slugs = getSiteData().items.map((i) => ({ slug: i.slug }));
  return slugs.length ? slugs : [{ slug: EMPTY_PLACEHOLDER }];
}

export async function generateMetadata({ params }: PageProps<"/item/[slug]">): Promise<Metadata> {
  const item = getItem((await params).slug);
  return { title: item ? `${item.item} — ScrapCast` : "ScrapCast" };
}

export default async function ItemPage({ params }: PageProps<"/item/[slug]">) {
  const data = getSiteData();
  const item = getItem((await params).slug);
  if (!item) notFound();

  const world: ChartSeries[] = [item.driver, ...item.crosses]
    .filter((k): k is string => !!k && !!data.world_series[k])
    .map((k) => ({ key: k, label: data.world_series[k].label, unit: data.world_series[k].unit, points: data.world_series[k].points }));
  const label = item.driver ? (data.world_series[item.driver]?.label ?? item.driver) : "";
  const ev = item.evidence;

  return (
    <div className="space-y-6">
      <Link href="/" className="inline-flex min-h-11 items-center text-sm text-fg2 hover:text-fg">← Tổng quan</Link>

      <section className="space-y-2">
        <h1 className="text-xl font-bold">{item.item}</h1>
        <p className="tabular text-3xl font-bold">
          {num(item.last_price)} <span className="text-base font-normal text-fg2">{item.unit} · ngày {dm(item.last_day)}</span>
        </p>
        {item.others?.map((o) => (
          <p key={o.source} className="text-sm text-fg2">
            Vựa {o.source}: <strong className="tabular text-fg">{num(o.last_price)}</strong> {item.unit} · ngày {dm(o.last_day)}
            {o.prev_price !== null && <> (lần trước của vựa này {num(o.prev_price)}, {signed(o.change_pct)})</>}
            <span className="block text-xs">Chỉ để so sánh — không tính vào dự kiến.</span>
          </p>
        ))}
        {item.driver && <SignalBadge item={item} label={label} threshold={data.threshold_pct} />}
      </section>

      {world.length > 0 && (
        <section className="rounded-xl border border-line bg-card p-4">
          <h2 className="mb-2 font-semibold">Giá vựa và giá thế giới</h2>
          <PriceChart yard={item.yard} yardUnit={item.unit} world={world} today={data.today} height={320} />
          <p className="mt-2 text-xs text-fg2">
            Mọi đường = 100 tại cùng một ngày: đầu khoảng đã chọn, hoặc ngày vựa báo giá đầu tiên nếu muộn hơn.
            Nguồn chưa có dữ liệu tới ngày đó thì không vẽ. Rê chuột / chạm để xem giá thật.
          </p>
        </section>
      )}

      {ev && (
        <section className="space-y-2">
          <h2 className="font-semibold">Bằng chứng: giá vựa có đi theo thế giới không?</h2>
          <p className="text-sm text-fg2">
            {ev.changes}/{ev.targets[0]} lần đổi giá{ev.changes < ev.targets[0] ? " — chưa đủ dữ liệu để kết luận" : ""}.
            {ev.match[1] ? ` Khớp chiều (từ lần báo trước): ${ev.match[0]}/${ev.match[1]}.` : ""}
            {ev.window_match[1] ? ` Khớp chiều (14 ngày trước): ${ev.window_match[0]}/${ev.window_match[1]}.` : ""}
            {ev.lag ? ` Độ trễ: ${ev.lag.min}–${ev.lag.max} ngày.` : ""}
          </p>
          {Object.keys(ev.by_source).length > 0 && (
            <p className="text-sm text-fg2">
              Theo từng nguồn:{" "}
              {Object.entries(ev.by_source)
                .map(([k, [ok, n]]) => `${data.world_series[k]?.label ?? k} ${n ? `${ok}/${n}` : "?"}`)
                .join(" · ")}
            </p>
          )}
          <IntervalsTable rows={item.intervals} />
        </section>
      )}

      {item.driver && (
        <section className="space-y-2">
          <h2 className="font-semibold">Tín hiệu đã ghi &amp; kết quả sau {data.horizons.join(" / ")} ngày</h2>
          <p className="text-sm text-fg2">
            Mỗi ngày trang ghi lại tín hiệu, rồi kiểm tra vựa có đổi giá đúng chiều không. Một tình huống lặp lại nhiều ngày
            chỉ tính <strong>một lần</strong>. &quot;–&quot; = không có giá vựa mới (không tính); &quot;chờ&quot; = chưa đủ ngày.
            Chỉ đáng tin khi tín hiệu đúng hơn hẳn mốc &quot;không đổi&quot; trên <strong>cùng các lần đó</strong>.
          </p>
          <HorizonScores scores={item.horizon_scores} horizons={data.horizons} />
          <SignalsTable signals={item.signals} horizons={data.horizons} />
        </section>
      )}

      <section className="space-y-2">
        <h2 className="font-semibold">Lịch sử giá vựa</h2>
        <YardPriceTable points={item.yard} unit={item.unit} />
      </section>

      {item.others?.filter((o) => o.yard?.length).map((o) => (
        <section key={o.source} className="space-y-2">
          <h2 className="font-semibold">Giá vựa {o.source} <span className="text-sm font-normal text-fg2">(chỉ để so sánh)</span></h2>
          <YardPriceTable points={o.yard!} unit={item.unit} />
        </section>
      ))}
    </div>
  );
}
