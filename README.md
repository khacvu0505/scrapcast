# ScrapCast

Theo dõi giá phế liệu ở vựa so với giá kim loại thế giới (LME, SHFE, COMEX, dầu Brent).
Không phải lời khuyên mua bán.

## Mỗi ngày làm gì

- **Trên máy:** `sh run-daily.sh` → lấy giá thế giới, đọc Google Sheet giá vựa, làm báo cáo, mở trang giá.
- **Trên GitHub:** workflow `daily` tự chạy lúc 06:30 (giờ VN), lưu dữ liệu vào `data/` và đăng trang lên GitHub Pages.

## Lệnh

```sh
python3 -m venv .venv && ./.venv/bin/pip install -r requirements.txt
./.venv/bin/python -m scrapcast.cli collect   # lấy giá thế giới -> data/world_prices.csv
./.venv/bin/python -m scrapcast.cli report    # so giá vựa với thế giới -> reports/evidence.md
./.venv/bin/python -m scrapcast.cli site      # trang giá -> site/index.html
./.venv/bin/python -m pytest -q               # kiểm thử
```

## Nguồn dữ liệu

| Nguồn | Dùng cho |
|---|---|
| LME qua westmetall.com (giá 3 tháng) | nhôm, đồng, chì (bình ắc quy) |
| SHFE (sàn Thượng Hải) | nhôm, đồng, thép thanh / thép cuộn (sắt) |
| COMEX qua Yahoo (không chính thức) | đối chiếu nhôm, đồng |
| FRED / EIA Brent | nhớt |
| Vietcombank | tỷ giá USD, CNY |
| Google Sheet (người dùng tự nhập) | giá vựa |

Nguyên tắc: không bao giờ tự bịa số. Nguồn lỗi thì ghi lại trong `data/fetch_log.csv`,
không đoán; chỉ dùng giá thế giới có trước ngày vựa báo giá.

Biểu đồ dùng Chart.js 4.4.1 (MIT License), nhúng sẵn trong `scrapcast/static/`.
