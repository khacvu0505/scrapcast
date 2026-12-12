import type { ItemYard } from "@/components/group-chart";
import { GroupReport } from "@/components/group-report";
import { SourceChips } from "@/components/source-chips";
import { StaleNotice } from "@/components/stale-notice";
import { getSiteData } from "@/lib/site-data";

export default function OverviewPage() {
  const data = getSiteData();
  // only what the client part needs: the groups' world series and each item's yard prices
  const world = Object.fromEntries(data.groups.map((g) => [g.driver, data.world_series[g.driver]]));
  const yards: Record<string, ItemYard> = Object.fromEntries(
    data.items.map((i) => [i.slug, { item: i.item, unit: i.unit, yard: i.yard }]),
  );

  return (
    <div className="space-y-5">
      <section className="space-y-2">
        <h1 className="text-xl font-bold">Báo cáo giá phế liệu — theo nhóm</h1>
        <p className="text-sm text-fg2">Cập nhật: {data.generated_at} (giờ VN)</p>
        <StaleNotice generatedAt={data.generated_at} />
        <SourceChips sources={data.sources} />
      </section>

      {data.groups.length === 0 ? (
        <p className="text-fg2">Chưa có dữ liệu giá vựa.</p>
      ) : (
        <GroupReport groups={data.groups} world={world} yards={yards} horizons={data.horizons} today={data.today}
          generatedAt={data.generated_at} />
      )}

      <footer className="space-y-1 pt-4 text-xs text-fg2">
        <p>Không phải lời khuyên mua bán. Chỉ dùng giá thế giới có trước ngày vựa báo giá.</p>
        {data.skipped_count > 0 && <p>{data.skipped_count} dòng trong Sheet bị bỏ qua (giá hoặc ngày không hợp lệ).</p>}
      </footer>
    </div>
  );
}
