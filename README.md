# ScrapCast

Theo dõi giá phế liệu ở vựa so với giá kim loại thế giới (LME, SHFE, COMEX, dầu Brent).
Không phải lời khuyên mua bán. Web: https://khacvu0505.github.io/scrapcast/

## Cấu trúc

```
collector/   Python: lấy giá thế giới, đọc Google Sheet giá vựa, tính mọi con số
data/        dữ liệu: world_prices.csv, fetch_log.csv, signals.csv, site-data.json, evidence.md
web/         Next.js: chỉ hiển thị data/site-data.json
docs/        HANDOFF.md (đọc trước khi làm) + plans/
.github/     workflow `daily`: 06:30 (giờ VN) thu thập → lưu data/ → build web → GitHub Pages
```

## Lệnh

```sh
python3 -m venv .venv && ./.venv/bin/pip install -r collector/requirements.txt
cd collector
../.venv/bin/python -m pytest -q                      # kiểm thử
../.venv/bin/python -m scrapcast.cli collect           # giá thế giới -> data/world_prices.csv
../.venv/bin/python -m scrapcast.cli report            # so giá vựa với thế giới -> data/evidence.md
../.venv/bin/python -m scrapcast.cli site              # dữ liệu cho web -> data/site-data.json
cd ../web && npm install && npm run dev               # xem web ở http://localhost:3000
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
không đoán; chỉ dùng giá thế giới có trước ngày vựa báo giá. Biểu đồ: Chart.js (MIT License).
