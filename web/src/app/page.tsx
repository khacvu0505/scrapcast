import { ItemCard } from "@/components/item-card";
import { MarketToday } from "@/components/market-today";
import { SourceChips } from "@/components/source-chips";
import { StaleNotice } from "@/components/stale-notice";
import { getSiteData } from "@/lib/site-data";

export default function OverviewPage() {
  const data = getSiteData();
  const flagged = data.items.filter((i) => i.since_last?.signal);

  return (
    <div className="space-y-5">
      <section className="space-y-2">
        <h1 className="text-xl font-bold">Giá phế liệu</h1>
        <p className="text-sm text-fg2">Cập nhật: {data.generated_at} (giờ VN)</p>
        <StaleNotice generatedAt={data.generated_at} />
        <SourceChips sources={data.sources} />
        {flagged.length > 0 && (
          <p className="text-sm">
            <strong>{flagged.length}</strong> mặt hàng có giá thế giới lệch ≥ {data.threshold_pct}% từ lần vựa báo giá:{" "}
            {flagged.map((i) => i.item).join(", ")}
          </p>
        )}
      </section>

      <MarketToday rows={data.market} horizons={data.horizons} />

      {data.items.length === 0 ? (
        <p className="text-fg2">Chưa có dữ liệu giá vựa.</p>
      ) : (
        <section className="grid grid-cols-[repeat(auto-fill,minmax(min(300px,100%),1fr))] gap-3" aria-label="Mặt hàng">
          {data.items.map((item) => (
            <ItemCard key={item.slug} item={item} data={data} />
          ))}
        </section>
      )}

      <footer className="space-y-1 pt-4 text-xs text-fg2">
        <p>Không phải lời khuyên mua bán. Chỉ dùng giá thế giới có trước ngày vựa báo giá.</p>
        {data.skipped_count > 0 && <p>{data.skipped_count} dòng trong Sheet bị bỏ qua (giá hoặc ngày không hợp lệ).</p>}
      </footer>
    </div>
  );
}
