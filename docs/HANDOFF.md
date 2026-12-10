# ScrapCast — Handoff (đọc file này trước khi làm gì)

## ▶ Prompt để bắt đầu session mới (copy dán nguyên khối)

```
Đây là dự án ScrapCast ở ~/Documents/scrapcast (mở Claude Code trong đúng thư mục này).
Đọc docs/HANDOFF.md (toàn bộ) và docs/plans/261210-1515-phase-1-collector-evidence-alert/plan.md trước, rồi:
1) chạy kiểm tra nhanh: (cd collector && ../.venv/bin/python -m pytest -q) và (cd web && npm test),
2) xem `git status` + `git log --oneline -5` (chỉ đọc) và so với mục "Trạng thái" trong docs/HANDOFF.md,
3) tóm tắt cho tôi: đang ở đâu, việc tiếp theo, hạn chót sắp tới.
Quy tắc: không bao giờ git commit/push (chuẩn bị lệnh cho tôi tự chạy); làm theo
Research → Plan → tôi duyệt → mới code; không bịa số liệu.
Việc tôi muốn làm hôm nay: <ghi vào đây>
```

Cập nhật lần cuối: **2026-12-10 18:4x (giờ VN)**. Khi kết thúc session, cập nhật mục "Trạng thái" và "Việc tiếp theo".

---

## Trạng thái (2026-12-10)

| | |
|---|---|
| Repo | github.com/khacvu0505/scrapcast (**public**, branch `main`) |
| Web đang chạy | https://khacvu0505.github.io/scrapcast/ — vẫn là **bản HTML Python cũ** cho tới khi push các thay đổi dưới đây |
| Lịch chạy | GitHub Actions `daily` 06:30 VN (23:30 UTC) + chạy khi push code (`web/**`, `collector/**`, workflow) |
| Lần chạy đầu | 2026-12-10, run 48523188156, tất cả bước xanh; bot commit `99bd4ac` |

Giai đoạn (chi tiết: `docs/plans/261210-1515-phase-1-collector-evidence-alert/`):

| # | Việc | Trạng thái |
|---|---|---|
| 1 | Thu thập giá thế giới (LME, SHFE, COMEX, Brent, tỷ giá VCB) | xong, đã review |
| 2 | Đọc Sheet giá vựa + báo cáo bằng chứng `data/evidence.md` | xong, đã review |
| 3 | Cảnh báo Telegram | **hoãn** (user xem trên web trước) |
| 4 | GitHub Actions + lấy bù lịch sử | Actions **xong**; lấy bù SHFE 2026 + lịch sử tỷ giá **chưa làm** |
| 5 | Trang tĩnh HTML từ Python | **đã bỏ** 12-10 (Next.js thay thế; `site/`, `site_builder.py`, `run-daily.sh` đã xoá) |
| 6 | Web Next.js trong `web/` | **xong trên máy, đã review + sửa — CHƯA push** |
| 7 | Nhật ký tín hiệu + chấm 3/5/7/10 ngày + "Thị trường hôm nay" | **xong trên máy, đã review + sửa — CHƯA push** (chấm theo *lần/tình huống*, so với mốc "không đổi" trên cùng các lần) |
| — | Dọn cấu trúc thư mục (collector/ data/ web/ docs/) | **xong trên máy 12-10 18:4x — CHƯA push** |

**Việc user cần làm để đưa tất cả lên** (local đang chậm 1 commit so với GitHub do bot):
```sh
cd ~/Documents/scrapcast
git pull                      # lấy commit dữ liệu của bot (không đụng file đang sửa)
git add .
git status                    # kiểm tra: KHÔNG có .venv, web/out, web/.next; các file cũ hiện là "renamed"
git commit -m "feat(web): Next.js dashboard, signal log with 3/5/7/10-day scoring; restructure into collector/ data/ web/ docs/"
git push
```
Push xong, workflow tự chạy (trigger `push`) và đăng web mới. Nhật ký tín hiệu `data/signals.csv` bắt đầu từ lần
chạy `daily` 06:30 đầu tiên sau đó.

## Việc tiếp theo & hạn chót

- **Sau khi push:** kiểm tra lượt chạy Actions xanh + web mới ở https://khacvu0505.github.io/scrapcast/.
- **11/12 sáng:** xem chip SHFE trên web có xanh không (lần đầu SHFE chạy từ máy chủ GitHub; chưa kiểm chứng).
- **~17/12:** user gửi giá nhôm vựa mới → kiểm tra dự đoán "giữ 53 hoặc xuống 52, không tăng" (đưa ra 10/12, world −1,1% từ 05/12).
- **28–31/12 (bắt buộc):** phải có ít nhất 1 lần `collect` chạy (bảng Westmetall chỉ hiện năm hiện tại → sau Tết dương lịch mất dữ liệu LME tháng 12 nếu không lưu). Workflow hằng ngày lo việc này nếu nó vẫn chạy.
- Lấy bù lịch sử SHFE 2026 + lịch sử tỷ giá (nguồn lịch sử tỷ giá **chưa kiểm chứng**; ứng viên Yahoo `VND=X`/`CNY=X`, đánh dấu dự phòng) → hết dòng "(chưa tính tỷ giá)".
- **~03/2027 (≥ 15 lần đổi giá / mặt hàng):** xem lại quan sát O1–O8 trong plan.md, chọn nguồn thế giới tốt nhất cho từng mặt hàng, cân nhắc % độ tự tin (chỉ khi đo được).
- Để sau: cảnh báo Telegram, nguồn đối chiếu cho dầu Brent (O8), giá thép nội địa (nếu dữ liệu sắt cần).

## Quyết định đã chốt (đừng hỏi lại)

- Mục đích: giúp user **quyết định khi nào bán** phế liệu (xe máy rã). Không phải lời khuyên mua bán.
- **Giá vựa nhập trong Google Sheet** (mỗi ngày hoặc vài ngày/lần), **chỉ cần ngày, mặt hàng, giá**; nguồn không bắt buộc. Tin "đã thu hồi" → bỏ qua. Sheet để quyền "ai có link cũng sửa" (user chọn giữ nguyên, đừng nhắc lại trừ khi thấy dữ liệu bị phá).
- **Không database**, không login, không OpenAI/LLM, không tin tức RSS, không Zustand, không cron route, không form nhập giá, không nút "Chạy dự báo ngay".
- Mốc dự báo chỉ **3 / 5 / 7 / 10 ngày** (tối đa 10). Ngưỡng tín hiệu **±2%**. Nhiễu vựa < 0,5% = không đổi.
- Hosting: **1 repo public** trên tài khoản cá nhân, GitHub Pages. 12-10 user cho `docs/plans/` và `docs/HANDOFF.md` **lên git, công khai** → đừng ghi thông tin nhạy cảm vào đây.
- Cấu trúc thư mục (12-10): `collector/` (Python) · `data/` (dữ liệu chung) · `web/` (Next.js) · `docs/` (handoff + plans). Đã bỏ trang HTML Python cũ và `run-daily.sh`.
- Biểu đồ: Chart.js; mọi đường = 100 tại **cùng một ngày**; giá thế giới lấy phiên **trước** ngày vựa báo giá.
- Mặt hàng: nhôm (+ Xingfa, đà xô, đà trắng 6063, máy xô, máy lốc dầu, bố thắng xe máy), đồng mô tơ, đồng phế, sắt, bình Honda (= "bình nhỏ"), bình tải (xe tải), nhớt (đơn vị **lít**).

## Kiến trúc

```
GitHub Actions 06:30 ─ job data (ghi repo): pytest → collect → report → site --record-signals → commit data/
                     ─ job web (chỉ đọc):   pytest → (chỉ khi push code: site) → npm ci/test/lint/build → web/out
                     ─ job deploy:          GitHub Pages
Push code → chỉ chạy job web + deploy (nhóm concurrency riêng, không huỷ lượt chạy hằng ngày).
```
- Python tính mọi con số (`collector/scrapcast/`), web chỉ hiển thị (`web/`, Next.js 16.5 static export, Tailwind 4).
- Hợp đồng dữ liệu: `data/site-data.json` (`schema_version` 2) ↔ `web/src/lib/site-data.ts`.
- Đường dẫn dữ liệu Python khai báo một chỗ: `collector/scrapcast/config.py` (`DATA_DIR` = `<repo>/data`).

| File / thư mục | Vai trò |
|---|---|
| `collector/scrapcast/sources/*.py` | Westmetall (LME), SHFE, Vietcombank, FRED Brent, Yahoo COMEX |
| `collector/scrapcast/collector.py` | chạy từng nguồn độc lập, ghi `data/fetch_log.csv` |
| `collector/scrapcast/world_moves.py` | biến động thế giới giữa 2 ngày (SHFE nối qua đổi hợp đồng, không nhìn trước) |
| `collector/scrapcast/evidence_report.py` | bằng chứng: vựa có đi theo thế giới không → `data/evidence.md` |
| `collector/scrapcast/signal_log.py` | nhật ký tín hiệu `data/signals.csv` + chấm 3/5/7/10 ngày |
| `collector/scrapcast/site_data.py`, `web_data.py` | dữ liệu thẻ + xuất `data/site-data.json` cho web |
| `collector/scrapcast/config.py` | đường dẫn, mặt hàng → nguồn thế giới, ngưỡng, link Sheet |
| `web/src/` | trang `/`, `/item/[slug]/`, `/sources/`; components; `lib/chart-index.ts` |
| `.github/workflows/daily.yml` | lịch chạy + đăng web |
| `.vscode/settings.json` | ẩn `.venv`, build output trong cây thư mục VS Code |

## Lệnh

```sh
cd ~/Documents/scrapcast/collector
../.venv/bin/python -m pytest -q                      # 96 test Python
../.venv/bin/python -m scrapcast.cli collect           # lấy giá thế giới (đụng site thật; VCB tối đa 1 lần/5 phút)
../.venv/bin/python -m scrapcast.cli report            # data/evidence.md
../.venv/bin/python -m scrapcast.cli site              # data/site-data.json
cd ../web && npm test && npm run lint && npm run dev  # web: 8 test, xem ở localhost:3000
PAGES_BASE_PATH=/scrapcast npx next build             # build giống GitHub Pages
```
Không chạy `site --record-signals` trên máy (để bot ghi nhật ký `data/signals.csv`, tránh lệch).

Cách chấm tín hiệu (sau review 12-10): gộp các ngày lặp cùng tình huống thành **1 lần**; giá vựa báo **trong ngày
tín hiệu** vẫn tính; bỏ qua (không tính) khi thế giới "?" hoặc giá vựa gốc đã bị sửa / nhập muộn; "chưa đủ dữ liệu"
khi < 15 lần tín hiệu; luôn so với mốc "không đổi" trên **cùng các lần tín hiệu**.

## Bẫy đã biết về dữ liệu

- LME **cash** có ngày nhảy ±8% (squeeze, không phải lỗi) → tín hiệu dùng **LME 3 tháng**.
- SHFE đổi hợp đồng (vd 2701→2702) trông như nhảy ~2% → luôn nối theo `value/prev_value` cùng hợp đồng.
- Westmetall chỉ hiện **năm hiện tại**; SHFE 404 vào ngày nghỉ; Vietcombank tối đa 1 request/5 phút; Yahoo không chính thức (chỉ đối chiếu); FRED Brent trễ 1–2 ngày, lệch ~10% so với Yahoo BZ=F.
- Yahoo: ngày phải tính theo múi giờ sàn (mùa hè EDT) — từng lệch 1 ngày, đã sửa.
- Sheet xuất số dạng `"10,5"`; ngày VN `dd/mm/yyyy` được hiểu; giá ngoài 0,5–2000 (nghìn đ) và ngày tương lai bị bỏ qua.

## Quy tắc làm việc với Claude

- **Không bao giờ** `git commit` / `git push`: chuẩn bị danh sách file + lời nhắn commit + lệnh để user tự chạy.
- Repo dùng danh tính git **cá nhân** (cấu hình local của thư mục này); không đổi cấu hình global (email công ty).
- Hook trên máy chặn lệnh Bash có chứa tên một số thư mục (thư mục gói npm, thư mục build output, `.venv`…) → dùng `../.venv/bin/python` từ `collector/`, công cụ Read/Write, hoặc tránh nhắc tên đó trong lệnh.
- Mỗi giai đoạn: lập plan → user duyệt → code từng bước → test → code-reviewer → sửa → bàn giao.
- Không có dữ liệu thì ghi "chưa đủ dữ liệu" / "?" — không đoán.
