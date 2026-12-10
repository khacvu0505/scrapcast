# ScrapCast web (Next.js)

Giao diện xem giá. Mọi con số do phần Python tính (`../collector`), ghi vào `../data/site-data.json`;
app này chỉ hiển thị, nên sửa giao diện thoải mái mà số liệu vẫn đúng.

```sh
npm install
npm run dev      # http://localhost:3000 (đọc ../data/site-data.json)
npm test         # kiểm thử hàm vẽ biểu đồ (Node test runner)
npm run lint
npm run build    # xuất tĩnh vào out/ (GitHub Pages dùng PAGES_BASE_PATH=/scrapcast)
```

- Dữ liệu mới nhất: `cd ../collector && ../.venv/bin/python -m scrapcast.cli site` để tạo lại `../data/site-data.json`.
- Kiểu dữ liệu: `src/lib/site-data.ts` (khớp `collector/scrapcast/web_data.py`, `schema_version` 2).
- Màu sáng/tối: biến CSS trong `src/app/globals.css`.
- Đẩy lên `main` là GitHub tự build và đăng (workflow `daily`).
