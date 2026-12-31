# ScrapCast — Handoff (đọc file này trước khi làm gì)

## ▶ Prompt để bắt đầu session mới (copy dán nguyên khối)

```
Đây là dự án ScrapCast (Mac: ~/Documents/Mine/scrapcast; Windows: D:\scrapcast) — mở Claude Code trong đúng thư mục này.
Đọc TOÀN BỘ docs/HANDOFF.md trước (nhất là "Trạng thái", "Việc tiếp theo", "Lộ trình tăng độ chính xác",
"Quyết định đã chốt", "Bẫy đã biết"), rồi docs/plans/261210-1515-phase-1-collector-evidence-alert/plan.md.

Bước 1 — Kiểm tra máy (chỉ đọc):
- (cd collector && ../.venv/bin/python -m pytest -q)  → kỳ vọng 226 test xanh (Windows: ../.venv/Scripts/python)
- (cd web && npm test && npm run lint)  → kỳ vọng 23 test xanh; thiếu gói thì `npm ci` trước
- git status + git log --oneline -8, so với mục "Trạng thái" trong HANDOFF.

Bước 2 — Kiểm tra tự động (chỉ đọc; dùng curl API công khai):
- https://api.github.com/repos/khacvu0505/scrapcast/actions/runs?per_page=5 → lượt workflow_dispatch ~06:30 VN mỗi sáng xanh?
- Web https://scrapcastcheck.vercel.app/ "Cập nhật" = hôm nay?
- data/alerts.csv: có dòng mới khi có tin Telegram (thứ Hai: kind "weekly"); tôi có nhận tin không?

Bước 3 — Tóm tắt cho tôi: đang ở đâu, cái gì OK / chưa OK (kèm bằng chứng), việc tiếp theo, hạn chót sắp tới.

Quy tắc: không bao giờ git commit/push (chuẩn bị lệnh cho tôi tự chạy); Google Sheet giá vựa: được THÊM dòng khi tôi nhờ (đưa dòng cho tôi xem, tôi ok mới ghi; không sửa/xoá dòng cũ);
làm theo Research → Plan → tôi duyệt → mới code; không bịa số liệu ("?" / "chưa đủ dữ liệu");
lệnh đưa tôi chạy trong zsh KHÔNG được có chú thích "#"; lệnh git chia nhiều dòng ngắn; không bao giờ xin/đọc token (Telegram, GitHub).

Việc tôi muốn làm hôm nay: <ghi vào đây — gợi ý xem "Việc tiếp theo">
```

Cập nhật lần cuối: **2026-12-13 chiều (giờ VN)**, máy Mac `~/Documents/Mine/scrapcast` (`.venv` Python 3.13, web đã `npm ci` 13/12).
Khi kết thúc session, cập nhật mục "Trạng thái" và "Việc tiếp theo".

---

**Sheet 12-31:** Claude thêm 7 dòng Phế Liệu Sài Gòn ngày 31/12 (dòng 114–120): Sắt 7,8, Bình Honda 21, Bình tải 20, Đồng mô tơ 316 (đều không đổi),
Đồng phế **280** (29/12 là 276, +1,4%), Nhớt **11,5** (11,4, +0,9%), Nhôm **50** (53, −5,7%).
Nhôm Trường Thành đổi giá trong ngày 31/12: **Xingfa 61** (báo trước hôm 30/12 là 66; user xác nhận) → Claude sửa ô E110 từ 66 thành 61
(không thêm dòng mới vì bot lấy trung vị cùng ngày = 63,5). F110/G110 cũng đã sửa theo giá 61 (user nhờ).
**Kiểm thuật toán 12-31 (dự kiến 5 ngày trước mỗi lần báo giá, 71 lần, phần lớn tính lại):** trang đúng 34, "giữ giá" 19, "luôn giảm" 37.
Khi báo tăng/giảm và vựa có đổi: đúng chiều 23, sai 2 (từ 14/12: 15/0). Tốt: Đồng, Nhớt. Yếu: Nhôm đúng chiều nhưng chậm (báo giảm từ 13/12, vựa giảm 31/12),
Bình không theo chì LME (vựa −7%, chì +1,4% từ 11/11). Chưa nhóm nào đủ 15 lần → **không đổi quy tắc**. Thử lại khi đủ: tỉ lệ vựa/thế giới (giúp Nhôm, hại Bình).
**Phase 22 — ĐÃ PUSH 12-31 `bcab184`, Run workflow `52934183416` (bot `c7ef3ea`), Vercel có 10 giá 31/12** (`phase-22-market-holidays.md`, `config.MARKET_HOLIDAYS`): ngày sàn LME nghỉ lễ tính như cuối tuần, không còn là
"thiếu dữ liệu". Chạy lại 18–30/12: "?" 22 → 12 (12 còn lại là phiên thật nhưng nguồn ra giá chậm → trang ghi "chưa có giá phiên dd/mm"), 133 dự kiến khác y nguyên.
Đã có lịch LME + SHFE 2027 (gồm Tết 05–13/02, SHFE 公告〔2026〕302号). Quy tắc dự đoán không đổi. 216 test Python + 23 web xanh.
Nhớ thêm lịch 2028: LME ~09/2027, SHFE ~12/2027.

**Đổi chữ 12-31 (user: "đứng yên" dễ hiểu nhầm là giá vựa không đổi):** nhãn "→ Đứng yên" → **"→ Chưa có tín hiệu"**, thêm dòng "vựa vẫn có thể đổi giá";
Telegram "đứng yên" → "chưa có tín hiệu", "về ĐỨNG YÊN" → "HẾT TÍN HIỆU tăng/giảm". Cách tính và cách chấm không đổi (vẫn đúng khi vựa giữ giá).
Lý do có số: 39 lần trang báo "đứng yên" trước 5 ngày thì vựa chỉ giữ giá 10 lần (giảm 24, tăng 5). "Thế giới gần như đứng yên" trên biểu đồ giữ nguyên.

**Sửa lỗi Yahoo 12-31 (CHỜ USER PUSH):** Yahoo bỏ `range=5d` cho hợp đồng tương lai (trả về không có giá) → HG=F, ALI=F, BZ=F FAILED từ run 30/12 23:30 UTC.
Đổi sang `1mo` (`yahoo_comex.DAILY_RANGE`); đã so: chỉ thêm giá 30/12 còn thiếu, 0 số cũ đổi. Lượt chạy tới tự bù.

**Phase 23 — user duyệt, ĐÃ PUSH + chạy OK 12-31 (`5c76031`, run 52941797070)** (`phase-23-shadow-sources.md`): chạy ngầm nguồn khác (chì SHFE cho Bình; SHFE / nhôm đúc / COMEX cho Nhôm), chỉ hiện ở `evidence.md`.
Bình nhỏ, dự kiến 5 ngày: chì SHFE đúng 8/12, chì LME (đang dùng) 3/12, "luôn giảm" 8/12. Tiêu chí đổi nguồn đã chốt trước trong plan, chỉ tính giá từ 01/01/2027.
Code: `shadow_report.py` + mục "So sánh nguồn thử nghiệm" trong `evidence.md`; `config.SHADOW_SOURCES / SHADOW_FROM / SHADOW_MIN_NEW`. Đã backfill SHFE_PB, SHFE_AD từ 26/10.
Trang, Telegram, `signals.csv` không đổi. **Xem lại khoảng 02–03/2027** (cần ≥ 15 lần đổi giá, ≥ 8 lần từ 01/01/2027); đổi nguồn phải hỏi user, từng mặt hàng một.

**Sheet 12-30:** Claude thêm 7 dòng giá ngày 29/12 (dòng 103–109): Phế Liệu Sài Gòn Bình Honda **21** (25/12 là 20, +5,0%), Bình tải **20** (19, +5,3%),
Nhớt **11,4** (17/12 là 11,2, +1,8%), Nhôm 53, Đồng mô tơ 316, Đồng phế 276 (đều không đổi); Nhôm Trường Thành **Xingfa 67** (24/12 là 68, −1,5%).
Thêm 3 dòng Nhôm Trường Thành **báo trước** ngày 30/12 cho ngày **31/12** (dòng 110–112): Xingfa **66** (29/12 là 67, −1,5%), Đà xô **62** (24/12 là 64, −3,1%),
Đà trắng (6063) **69** (24/12 là 72, −4,2%). Bộ đọc bỏ qua ngày tương lai → tính từ 31/12.
Thêm dòng 113: Phế Liệu Sài Gòn **Sắt 7,8** ngày 30/12 (16/12 là 8, −2,5%).
**Xong 12-31:** user nhờ, Claude sửa E89 (Bình Honda 21/12) từ 21 thành 20, F89 thành "Bình nhỏ: 20".

**Sheet 12-25:** Claude thêm 2 dòng Hoàng Huân ngày 25/12 (dòng 92–93): Xingfa 67 (16/12 là 66,5 = giữa khoảng 66–67, +0,8%), Bố 42 (41, +2,4%).
Tin không có giá bình; bỏ Máy, Bếp, Mon, Đà, Dzin, Lá báo, Niềng theo quy tắc phase 15. Chỉ tham khảo, không vào dự kiến. **Bình Honda 21/12 = 20** (user xác nhận 25/12; 14/12 là 21,5, −7,0%) → user tự sửa E89 = 20, F89 = "Bình nhỏ: 20" (Claude không sửa dòng cũ).
Thêm 3 dòng Nhôm Trường Thành ngày 24/12 (dòng 94–96): Xingfa 68, Đà xô 64, Đà trắng (6063) 72 — đều không đổi. Tin ghi "gửi lại giá nhận ngày 21/12",
user xác nhận là giá hôm qua (24/12).
Thêm 5 dòng Phế Liệu Sài Gòn ngày 25/12 (dòng 97–101): Bình Honda 20, Bình tải 19, Nhôm 53 (đều không đổi), Đồng mô tơ 316 (314, +0,6%),
Đồng phế 276 (274, +0,7%; tin ghi "Phế: 276"). Thêm dòng 102: Bố thắng xe máy 42 (27/11 là 42, không đổi).

**Sheet 12-22:** Claude thêm 2 dòng giá ngày 21/12 (dòng 90–91): Nhôm Trường Thành **Xingfa 68** (17/12 là 68, không đổi); Phế Liệu Sài Gòn
**Bình tải 19** (14/12 là 20,5, −7,3%). Bộ đọc: 89 dòng, 0 lỗi. **CHỜ USER:** cùng ngày 21/12 user báo thêm Bình nhỏ **20**, nhưng dòng 89 đang ghi **21** →
chưa thêm (bot lấy trung vị = 20,5); nếu 20 đúng thì user tự sửa ô E89 (và F89) thành 20.

**Sheet 12-21:** Claude thêm 1 dòng (dòng 89): Phế Liệu Sài Gòn **Bình Honda (bình nhỏ) 21** ngày 21/12 (giá lưu trước là 21,5 ngày 14/12, −2,3%;
Sheet không có dòng 20/12). Ghi bằng `update_values` A89:G89, đã đọc lại để kiểm tra.

**Sheet 12-17:** Claude thêm 2 dòng Hoàng Huân ngày 16/12 (dòng 75–76): Xingfa 66,5 (khoảng 66–67; 10/12 là 68,5, −2,9%), Bố 41 (không đổi).
Tin không có giá bình; bỏ Máy, Đà, Dzin… theo quy tắc phase 15.
Thêm 5 dòng giá vựa mình ngày 16/12 (dòng 77–81): Phế Liệu Sài Gòn **Đồng phế 274** (14/12 là 290, −5,5%; user xác nhận), Đồng mô tơ 314 (317),
Sắt 8, Nhôm 53 ("như cũ"); Xingfa 70 ("như cũ", nguồn Nhôm Trường Thành như mọi lần). Bộ đọc của bot: 79 dòng, 0 lỗi. Lên web ở lượt bot tới —
Đồng đổi giá nên mốc đo % thế giới của nhóm Đồng chuyển sang 16/12.
Thêm 3 dòng 17/12 (dòng 82–84, Phế Liệu Sài Gòn, "nhôm đồng không đổi giá"): Nhôm 53, Đồng mô tơ 314, Đồng phế 274. Bộ đọc: 82 dòng, 0 lỗi.
**Phân tích 12-18 (user: "đề xuất gì để chính xác hơn"):** (1) user nhập Bình + Sắt mỗi ngày (Bình chưa báo từ 14/12);
(2) **Phase 21 — CODE XONG 12-18, CHỜ USER PUSH** (`phase-21-brent-yahoo-fill.md`, `brent_fill.py`): Nhớt "?" 6/8 sáng (11–16/12)
vì FRED ra theo tuần → lấp khoảng trống bằng % đổi của Yahoo BZ=F (chỉ trong bộ nhớ, CSV không đổi), FRED về thì thay.
User duyệt: chỉ lấp (không chuyển hẳn), **có chấm điểm các sáng tạm tính — tính từ 19/12** (18/12 đã ghi nhật ký lúc 06:30 bằng code cũ; giai đoạn 2 nhớ tách trước/sau mốc này).
Đã push `58e0525`; sau đó sửa lỗi: ghi chú "tạm tính theo Yahoo" hiện ở MỌI nhóm (chỉ so ngày, không so nguồn) → `filled_after` nhận thêm `key`, chỉ Brent.
Chạy lại 12–17/12: 3/5 sáng "?" có số; 205 test Python + 23 web xanh. Sau push: xem ô Nhớt có dòng "tạm tính theo Yahoo BZ=F"; (3) thử quy tắc độ trễ trên bản sao:
giúp Nhôm (1 ngày 1/8 → 5/8) nhưng hại Nhớt (4/6 → 1/6) → **không đổi quy tắc**, chờ ≥ 15 lần (bảng số trong phase-21).

**Sheet 12-18:** thêm 3 dòng Nhôm Trường Thành 17/12 (dòng 85–87): Xingfa 68 (16/12 là 70), Đà xô 64 (25/11 là 66), Đà trắng (6063) 72 (74).
Thêm dòng 88: Phế Liệu Sài Gòn Nhớt 17/12 = 11,2 (12/12 là 11,5, −2,6%; web 17/12 dự kiến "giảm nhẹ").
Bộ đọc: 86 dòng, 0 lỗi. Nhôm máy vựa mình vẫn 53 (17/12) — chờ khoảng 21–24/12.
**Kiểm sau lượt bot 18/12:** nhóm Đồng lần đầu có điểm "đúng x/y" + độ trễ (dự kiến 16/12 "giảm" và vựa giảm cùng ngày — mới là suy đoán, chưa chạy code để xác nhận).

**Sheet 12-14:** Claude thêm 7 dòng giá 14/12 (dòng 68–74): Xingfa 70 (Nhôm Trường Thành, 11/12 là 71); Phế Liệu Sài Gòn
"giống hôm qua" = giá lưu gần nhất 12/12: Nhôm 53, Đồng mô tơ 317, Đồng phế 290, Bình Honda 21,5, Bình tải 20,5, Sắt 8 (Sheet không có dòng 13/12).
Bộ đọc của bot: 72 dòng, 0 lỗi. Đã lên web qua Run workflow 14/12 16:17.

**Phase 20 (14/12, ĐÃ PUSH `e4099f6`; Run workflow `49252440196` ✓ data/build/deploy, bot `4976037`; web có "12 tháng" — đã chụp Vercel):** giá thế giới 2025 + nút **"12 tháng"** (`phase-20-world-history-2025.md`).
User: "lấy thêm dữ liệu thế giới 2025 cũng được, giá vựa 2025 không có" → năm trước chỉ có đường thế giới, không chấm vựa.
- Westmetall có năm cũ (`&year=YYYY`, tới 2008) — comment "chỉ năm hiện tại" cũ đã sửa. `backfill` thêm LME theo năm đã qua + FRED.
- Đã chạy `backfill --from 2025-01-01` trên Mac: 651 lượt, 614 ngày lưu, 0 lỗi (37 ngày SHFE nghỉ); `world_prices.csv` +4246 dòng, 0 dòng cũ đổi.
  Mọi chuỗi chính giờ từ 01–02/01/2025 (COMEX bỏ qua: chỉ đối chiếu).
- `config.STATS_FROM = "2026-01-01"`: "rất mạnh" + "Nên xem lại" chỉ dùng phiên từ 2026 → số dự kiến/Telegram **giống hệt** trước backfill (đã so).
- Thay đổi thấy được: "Từ đầu năm" giờ đo từ phiên 31/12/2025 (trước: từ 02/01, có chữ "chỉ có từ 02/01") — Nhôm −8,9% → −8,2%; "So với kỳ trước"
  của Từ đầu năm giờ có số 2025. Ngày khác năm hiện dd/mm/yyyy (`format.dmFor`). site-data ~207 → ~219 KB. `HISTORY_DAYS` giữ 400.
- Kiểm: Python 198, web 23, lint, build ✓; ảnh chụp desktop + điện thoại (site-data dựng ở scratchpad, không ghi `data/site-data.json`).
- Mẹo đầu năm 2027: nếu lỡ ngày cuối 2026 của LME (trang Westmetall sang 2027), chạy `backfill --from 2026-12-20` (đọc trang `year=2026`).

## Trạng thái (2026-12-13 — hết session, MỌI THỨ ĐÃ PUSH)

Code cuối: `160cfc6` (tin Telegram rõ hơn, push run `49065205312` ✓); bot dữ liệu `cc6829f`. Working tree sạch. Test: Python **192**, web **20**; lint, tsc, build ✓.

**Tự động:** cron ngoài (cron-job.org) gọi Run workflow 06:30 VN — chạy đúng 13/12 (run `49040488866`). `schedule` của GitHub (06:17/07:43)
vẫn KHÔNG chạy lượt nào → mọi thứ dựa vào cron ngoài. Lượt push chỉ build web (job `data` skipped) — muốn số mới ngay sau khi push code
tính toán thì bấm Run workflow.

**Đã làm 13/12 (theo thứ tự push):**
1. `a51c3b1` + `23a3466` — **Yahoo trễ 1 ngày**: cuối tuần Yahoo vẫn để kỳ thứ Sáu trong `currentTradingPeriod` (hết 04:59 UTC thứ Bảy)
   → bar thứ Sáu bị bỏ. `yahoo_comex.parse(now=…)`: chỉ bỏ bar khi kỳ chưa hết lúc lấy (fixture `yahoo_hg_weekend.json`).
   COMEX_HG/ALI là nguồn đối chiếu Đồng/Nhôm; BZ=F chỉ lưu (BZ=F 11/12 = 84,77 vs 90,18 hôm trước, −6% — chưa kiểm vì sao, web không dùng).
   **Chart nhóm**: nét gạch mờ cùng giá từ phiên cuối tới hôm nay (ngày sàn nghỉ, tooltip "chưa có phiên mới … vẫn là giá phiên dd/mm",
   `group-view.staleTail`); vùng "các ngày tới" tới ngày Nên xem lại của nhóm +1, không có thì = độ dài khung, tối đa 10 (`aheadDays`).
2. `ac6894b` — **ô DỰ KIẾN**: "Mỗi nhóm có dự kiến và ngày nên xem lại riêng"; ô xanh liệt kê MỌI mốc Nên xem lại theo nhóm
   (`group-view.lookList`, thay `nextLook`); 06:30 chỉ còn ở dòng "Cách tính" (user: 06:30 là cách chạy, không phải điều cần xem).
3. `c54d9cc` — **Phase 18: đo % thế giới từ lần vựa ĐỔI giá, tối đa 14 ngày** (`config.BASE_MAX_DAYS`, `site_data.base_day`; user chọn,
   "đợi thêm data thì chỉnh sau"). Báo giá lặp cùng giá không còn đặt lại mốc. Kèm "vựa có thể đổi khoảng dd–dd/mm (độ trễ đo từ n lần)"
   = ngày thế giới vượt 2% + độ trễ min–max. `signals.csv` thêm cột `base_day`. Backtest (cũ → mới): trang đúng 27/89 → 36/89 (lợi ở Nhớt;
   Nhôm, Bình như cũ; mẫu nhỏ, chồng lặp). Đã lên web sau Run workflow `49061808440`: **Nhôm ▼ −3,1% từ 05/12, vựa có thể đổi khoảng
   21/12–24/12**; Đồng ↘ −1,3% (từ lần báo giá đầu 10/12); Bình/Sắt/Nhớt vựa đổi giá 12/12 → đứng yên / "?".
4. `9f86add` — **Phase 17 Telegram ĐÃ CHẠY**: bot riêng "ScrapCast" (user tạo), secrets `TELEGRAM_BOT_TOKEN` / `TELEGRAM_CHAT_ID` đã cài
   (chat riêng user). Run `49063789042` 10:53 gửi "✅ ScrapCast đã bật" — user nhận được; `data/alerts.csv` 5 dòng `first`
   (Nhôm down, Đồng/Bình/Sắt flat, Nhớt trống). Nhắn khi nhóm đổi trạng thái (tăng/giảm ±2% ↔ đứng yên, "?" bỏ qua) + tóm tắt
   **sáng thứ Hai**; tin ngắn (1 dòng/nhóm, chiều viết hoa, 1 lý do). Lỗi/thiếu secrets → không ghi log, lượt chạy vẫn xanh, không in token.
   `cli.py alert [--dry-run]`. Token lộ → BotFather `/revoke` + cập nhật secret.
   Chiều 13/12 (push `160cfc6`): tin rõ hơn theo bản user duyệt — ký hiệu đầu dòng, nhóm ▲/▼ có giá vựa + dòng lý do
   ("thế giới −3,1% từ 05/12 · vựa thường theo sau 10–13 ngày → khoảng 21–24/12"), nhóm khác có "— xem lại dd/mm" riêng. Chi tiết `phase-17-telegram-outlook-change.md` (thay phase 03).

**Trang Nguồn dữ liệu (13/12 chiều, push `175071f`):** bảng "Thị trường hôm nay" giải thích "phiên", cột "Dùng cho" (nguồn chính / đối chiếu),
chỉ còn "Phiên gần nhất" + "2 tuần" + biểu đồ 10 vạch (mỗi vạch 1 phiên; bấm dòng xem % từng ngày) — user thấy 5 cột "N phiên" khó hiểu.
`phase-19-market-table-sparkline.md`. Cột mới chỉ hiện sau lượt chạy dữ liệu kế tiếp.

**Ghi chú để xem lại khi có thêm dữ liệu:** hàng Nhôm hiện cả "vựa có thể đổi khoảng 21–24/12" (độ trễ tính từ ngày thế giới vượt 2%)
lẫn "1, 3, 5, 7 ngày tới có thể chưa kịp" (tính từ hôm nay) — hơi lặp. Giới hạn 14 ngày có thể chỉnh theo độ trễ từng nhóm (Bình 1–2 ngày).

## Trạng thái (2026-12-12)

**Lịch chạy (12-12):** GitHub `schedule` gần như không chạy: cả repo chỉ có **1** lượt schedule (`48780764179`, 11/12 lúc 19:16 VN, trễ ~13 giờ);
06:30 ngày 11/12 và 12/12 **bị bỏ** (workflow `active`, cron đúng). User phải bấm Run workflow (12/12: `48951429614` 15:17 VN, mọi nguồn OK).
Sửa (user chọn làm cả 2): (A) `daily.yml` đổi cron sang phút lẻ + 1 lượt dự phòng: `17 23 * * *` (06:17 VN) và `43 0 * * *` (07:43 VN);
(B) cron ngoài (cron-job.org) gọi `workflow_dispatch` lúc 06:30 VN bằng token fine-grained chỉ repo này, quyền Actions — **user tự tạo**, token không ghi vào repo.
A đã push `de4c52c` (run 48955464253 ✓). B đã cài 12-12: Test run → 204 → run 48957143762 (data/build/deploy ✓, bot `c23eeb6`; `signals.csv` vẫn 12 dòng 12/12 → lượt đầu thắng, đúng).
Lần đầu Test run ra 401 (header Authorization sai) → sửa thành `Bearer github_pat_…` thì 204. Token hết hạn **đầu 01/2029** (user nói) — gia hạn trước đó; hết hạn thì cron-job.org báo lỗi 401 qua email.

**Sheet 12-12:** Claude thêm 7 dòng giá 12/12 (dòng 61–67, Phế Liệu Sài Gòn; ghi thẳng vào 61–67 vì dòng 17 đang trống): Sắt 8, Bình Honda 21,5,
Bình tải 20,5, Nhôm 53, Đồng mô tơ 317, Đồng phế 290, Nhớt 11,5. Bộ đọc của bot: 65 dòng, 0 lỗi. Run tay 48958173981 ✓ (bot `dee4de0`), web có giá 12/12.
Connector Google Sheets: phải `/mcp` → claude.ai Google Sheets → Authenticate mỗi khi chưa kết nối; dùng `update_values` với range cụ thể
(không `append_values`) để tránh rơi vào dòng trống. Ngày ghi dạng chuỗi `2026-12-12` (Sheet tự hiểu là ngày, locale vi_VN), giá gửi số.

**Phase 16 (12-12, code xong, CHƯA push):** user thấy 5 nút "1/3/5/7/10 ngày tới" không khác gì nhau (đúng: mọi mốc dùng cùng một % thế giới).
Chỉ đổi web, không đổi quy tắc: ô DỰ KIẾN bỏ 5 nút → một dự báo cho 10 ngày (dòng nhóm ghi "độ tin"); ô Chi tiết: nhãn 1 lần + bảng
"chấm sau N ngày: trang đúng r/n · cứ đoán giữ giá h/n" (+ cột "vựa kịp đổi giá?" khi có tín hiệu); nút "Chấm sau" chuyển xuống mục
"Dự kiến các lần trước". Plan + mockup `phase-16-*`. test 16/16, lint, build ✓; trạng thái có tín hiệu chưa xem được trên dữ liệu thật.
Số thật 12-12 (chấm sau 3 ngày, trang vs cứ đoán giữ giá): Bình 3/7 vs 2/7, Nhôm 1/5 vs 2/5, Nhớt 0/6 vs 0/6 — mẫu nhỏ, chưa kết luận.
Sau đó user: "10 ngày max không đảm bảo được" → đổi chữ thành "DỰ KIẾN HÔM NAY" (đã push `bad845d`) — user thấy như dự báo cho hôm nay → đổi tiếp thành **"DỰ KIẾN GIÁ VỰA CÁC NGÀY TỚI —
lập sáng nay dd/mm, tính lại mỗi sáng 06:30, có thể đổi khi thế giới đổi thêm hoặc vựa báo giá mới"** (+ "Các ngày tới: …") và thêm
dòng **"còn x% nữa là ↑/↓"** (Python `group_data.threshold_gap` → khoá `gap` trong outlook, schema vẫn 4) để user biết khi nào nên xem lại.
User hỏi "ngày nào nên vào lại": dự kiến chỉ đổi khi có phiên thế giới mới (bot lấy được sáng thứ Ba–thứ Bảy; Nhớt theo EIA hằng tuần) hoặc vựa báo giá mới.
**Telegram báo khi dự kiến đổi: user muốn, nhưng để sau** (12-12) — làm lại phase 03 theo nhóm: đọc `site-data.json`, so trạng thái
nhóm (tăng/giảm/đứng yên, bỏ qua "?") với `data/alerts.csv`, chỉ nhắn khi đổi; secrets `TELEGRAM_BOT_TOKEN`/`TELEGRAM_CHAT_ID`; thiếu secrets thì bỏ qua.
Chạy nhiều lượt/ngày an toàn (`signal_log.record`: lượt đầu trong ngày thắng; concurrency `daily-data` xếp hàng — lượt đang chờ có thể bị huỷ bởi lượt mới hơn, vô hại).
Máy mới: repo giờ ở `D:\scrapcast` (Windows, Python 3.12, Node 24) — **chưa có `.venv` / gói npm** → chưa chạy test trên máy này.

## Trạng thái (2026-12-11 tối — hết session)

**Mọi thứ đã push và chạy trên web** (code mới nhất `726b21e`, dữ liệu bot `fbc92b8` lúc 17:06 VN). Hôm nay: phase 13 (dự kiến + chấm đúng/sai,
3 mức mạnh), phase 14 (trang chủ gọn), phase 15 (vựa Hoàng Huân — chỉ tham khảo), kỳ nhìn lại "3 ngày", mốc dự kiến "1 ngày", sửa nhật ký
(lượt đầu trong ngày thắng), Sheet: Claude được thêm dòng (connector Google Sheets). 149 test Python, 15 test web xanh.

**Mốc 1 ngày (12-11, đã push `726b21e`; lượt tay 48760464913 ✓ → bot `fbc92b8`, web có nút "1 ngày tới"):** `signal_log.HORIZONS = (1, 3, 5, 7, 10)`; web mặc định vẫn 3 ngày. Thử trên dữ liệu thật: 1–2 ngày không đúng hơn 3 ngày
(Nhôm 1/4, Bình 3/6, Nhớt 1/4) nhưng trả lời thẳng câu "ngày mai thì sao" và hợp Bình (vựa chậm 1–2 ngày); 2 ngày bỏ (giống 1 và 3). Sửa nhỏ: thế giới 0% hiện "→ 0%" (trước là "↑ 0%").

**Kỳ "3 ngày" (12-11, đã push `75fa426`, lượt tay 48758934562 ✓, web có nút 3 ngày):** user muốn vào lại sau 2–3 ngày biết giá đã lệch thế nào → thêm nút **3 ngày** vào "Khoảng thời gian"
(`group_data.PERIODS` + `PERIOD_KEYS`; bộ chọn chỉ hiện kỳ có trong dữ liệu → build trên data cũ không lỗi). User chọn cách này thay vì ô "Từ lần bạn xem trước".

**Sửa nhật ký tín hiệu 12-11 (đã push `a651138`; 2 lượt tay sau đó không đổi `signals.csv` ✓):** mỗi lượt chạy cũ **ghi đè** dòng trong ngày của `data/signals.csv` → 2 lượt Run workflow buổi chiều
(sau khi vựa báo giá) đã thay dự kiến buổi sáng 11/12 (vd Bình +1,3% mốc 10/12 → 0% mốc 11/12). Sửa: `signal_log.record` **lượt đầu tiên trong ngày
thắng**, lượt sau chỉ thêm loại chưa có; đã khôi phục 13 dòng 11/12 từ lượt đầu `2f8f548` (09:22 VN). Từ nay bấm Run workflow buổi chiều an toàn.

**Sheet 12-11 chiều (Claude ghi theo lời user):** giá 11/12 — Xingfa 71 (Nhôm Trường Thành), Bình Honda 21,7, Bình tải 20,7, Đồng mô tơ 317, Nhớt 12,
Sắt 8,1, Nhôm 53 (= "nhôm máy", nhôm xe máy; `config.ITEM_ALIASES` thêm "nhôm máy"/"nhôm xe máy"/"nhôm lốc máy" → Nhôm, push `1059655`);
điền Nguồn = Phế Liệu Sài Gòn cho 6 dòng 10/12; **bỏ dòng Máy lốc dầu 27/11** (user: không phải giá vựa mình). Lượt tay 48743441080 ✓ (bot `2c4685a`).

**Phase 15 xong + đã push 12-11 (`7e06ed2`, run 48740320351 build + deploy ✓):** vựa thứ 2 **Phế liệu Hoàng Huân** (user vào nhóm báo giá, có giá từ đầu 12/2026, thấp hơn vựa mình
≈ 1 ở mọi loại khớp). `config.SEPARATE_SOURCES`: dòng Sheet có Nguồn = Hoàng Huân **không vào chuỗi giá chính** (mọi số, tín hiệu, điểm giữ nguyên —
đã thử trên bản sao Sheet + 4 dòng: output giống hệt), chỉ hiện để so sánh ("vựa Hoàng Huân: 21 (10/12)" ở bảng nhóm + trang mặt hàng).
**User 12-11: Hoàng Huân CHỈ ĐỂ THAM KHẢO** (user vào nhóm tạm, có thể bị kick bất cứ lúc nào) → **không** đưa vào chấm dự kiến / bằng chứng,
không xây gì phụ thuộc vào nó; ngừng có giá thì dữ liệu cũ cứ để nguyên. Plan `phase-15-second-yard.md`.
**Sheet:** sau khi code chạy, Claude đã thêm **20 dòng Hoàng Huân** (dòng 34–53: 28/11, 01/12, 05/12, 06/12, 10/12 × Xingfa · Bố · Bình tải · Bình Honda;
khoảng giá lấy giữa, chữ gốc ở "Tin gốc"); đọc lại bằng bộ đọc của bot: 52 dòng, 0 lỗi, chuỗi giá vựa mình không đổi. Hiện trên web sau lượt bot tới.
Giá Hoàng Huân mới (user gửi) → Claude thêm theo cùng quy tắc: Xingfa, Bố, "Lớn nhỏ a-b" = Bình tải a / Bình Honda b; bỏ Máy, Đà sạch, loại không theo dõi.

Mọi thứ đã push (mới nhất `9b545b8`), working tree sạch. **Sheet:** Claude đã thêm dòng 33 `2026-12-10 · Nhớt · 12` (vựa báo lại, không đổi;
user nhờ, đọc lại OK) → lượt bot tới: mốc Nhớt = 10/12, lần báo này được chấm (vựa giữ giá) → số "đúng x/y" của Nhớt sẽ đổi.

**Phase 14 xong + đã push 12-11 (`402b1c1`, chỉ web; run 48733825532 build + deploy ✓, đã thấy trên cả 2 web):** trang chủ gọn — ô DỰ KIẾN mỗi nhóm 1 dòng (badge, % thế giới, "đúng a/b"),
bấm 1 nhóm → ô **Chi tiết** ngay dưới (3/5/7/10 ngày, biểu đồ nhỏ, lý do + Độ tin); bỏ phần lặp. Mục "Dự kiến các lần trước — đã đúng
chưa?" ở cuối trang không còn nút riêng, đi theo ô DỰ KIẾN. Mockup v7 user duyệt (`phase-14-mockup-layout.html`, plan `phase-14-compact-home.md`).
Kiểm: lint, 15 test web, build ✓; bấm thử 1280 px và 500 px, không lỗi JS, không cuộn ngang.

**Phase 13 xong + đã push 12-11 chiều** (`c6e6ad1` Python + `c475ae5` web/test/docs + `e571ade` mockup; lượt tay 48731288857 ✓ → bot `15a242b` schema 4; **đã thấy trên GitHub Pages và Vercel**) — mục "Dự kiến giá vựa — hôm nay, các ngày tới, và các lần trước" dưới bảng nhóm
(plan `phase-13-prediction-history.md`, mockup v6 user duyệt; user chốt: đặt dưới bảng nhóm, **giữ dòng "tính lại"**, giữ chấm đúng/sai):
- Python `history.py` (mới): dự kiến mỗi sáng của loại chính (tính lại, không nhìn trước; ngày có trong `signals.csv` cùng mốc = "bot đã ghi"),
  chấm mỗi lần vựa báo giá **1 lần / mỗi N** bằng dự kiến đúng N ngày trước, dòng "Chưa báo lại" + gợi ý thế giới (không tính điểm),
  ~10 phiên thế giới gần nhất. `site-data.json` schema **4** (`groups[].history`, `groups[].strong`, `outlook.level/level_label/level_note`).
- **3 mức** cho mọi badge: nhẹ 1–2% (viền đứt), mạnh ≥ 2% (nền nhạt), **rất mạnh** ≥ ngưỡng riêng từng giá thế giới = 90% các lần dao động
  10 phiên trong lịch sử lưu (Nhôm 8,1% · Đồng 6,1% · Bình 2,8% · Sắt 3,0% · Nhớt 23,8%), nền đậm chữ trắng. Mốc 1% / 2% **không đổi**.
- Số thật (giống mockup): Nhôm 1/3 · 1/3 · 0/3 · 1/2; Bình 3/5 · 3/5 · 2/5 · 1/5; Nhớt 0/3 · 1/3 · 0/3 · 0/3; Đồng, Sắt chưa chấm được.
- Kiểm: 144 test Python, 15 test web, lint, `next build` trên data cũ (schema 3) ✓; bấm thử trên dev server với data schema 4 (đổi N,
  đổi nhóm, sáng/tối) không lỗi JS. Web nhận cả schema 3 và 4 (schema 3 → mục lịch sử ẩn). Bố cục sau đó đổi ở phase 14 (ô "Hôm nay" → ô Chi tiết dưới DỰ KIẾN).

### Trạng thái 2026-12-11 sáng (lịch sử — tất cả đã push, xem trên)

**Session 12-11 sáng:**
- Máy: 105 → **109 test** Python xanh, 8 test web xanh (lint chưa chạy: chưa `npm ci`). Local `main` có 1 commit merge rỗng `edfb889`
  (cây file = `f047889`); đề xuất user `git reset origin/main` (KHÔNG `--hard`: giữ file đang sửa).
- **Lượt `daily` 06:30 ngày 11/12 KHÔNG chạy:** API: 0 lượt `schedule`, không có lượt chờ (kiểm 09:20 VN). Cron đúng (`daily.yml:7`),
  workflow `active`. GitHub docs: lịch có thể trễ / **bị bỏ** khi tải cao. → user bấm **Run workflow** tay 11/12; chạy lại an toàn
  (`signal_log.record` thay dòng cùng ngày). `data/signals.csv` chưa có trên GitHub.
- **Đã sửa nhỏ:** `world_moves.py` — khi "không có phiên giao dịch nào ở giữa" thì `fx_included=True` nếu có tỷ giá (FX đọc theo ngày phiên,
  không phiên mới → % VND cũng = 0) → hết "(chưa tính tỷ giá)" giả ở 6 mặt hàng. Kiểm trên dữ liệu thật 10/12 (dựng trong bộ nhớ, không ghi file).
- **O8 (Brent) đã kiểm:** 08/12 = số gốc EIA (không bị sửa). FRED nhảy mạnh hơn Yahoo **thường xuyên** (cùng chiều 56/68 ngày, sd 4,64% vs 2,81%,
  13 ngày lệch > 3 điểm) → **phase 10** (chỉ lưu thêm Yahoo BZ=F = `BRENT_YAHOO`, không đổi quy tắc, chưa hiện trên biểu đồ). EIA ra số **theo tuần** (12/9 → kỳ tới 12/16).
- **Phase 10 code xong (chưa commit):** collect hằng ngày lấy `yahoo:BZ=F`; `backfill` lấy thêm lịch sử 1 năm (1 request). Thử thật vào file tạm: 236 dòng 01-02 → 12-09.
  User cần: pull lượt bot → chạy `backfill --from 2026-01-02` → commit cả `data/`.

- **Đã push 12-11:** `354d42d` (sửa nhỏ tỷ giá) + `75b71d9` (phase 10, Yahoo BZ=F + lịch sử 236 dòng); run 48700615369 build + deploy ✓;
  web hết "(chưa tính tỷ giá)", chip "Dầu Brent (Yahoo)" xanh. Lượt bot tay 11/12 (`2f8f548`) → `data/signals.csv` có 13 dòng đầu tiên.
- **Phase 9 code xong 12-11 (chưa commit):** trang chủ = báo cáo theo nhóm (dự kiến 3/5/7/10 ngày, kỳ nhìn lại, biểu đồ giá thật có chấm
  giá vựa, bảng nhóm); "Thị trường hôm nay" sang `/sources/`; `site-data.json` schema **3** (Python + web phải lên CÙNG một push).
  Review xong, đã sửa 8 lỗi (xem plan). SHFE trên biểu đồ giờ neo vào giá thật mới nhất (back-adjust). Chưa bấm thử chuyển tab/kỳ.

### Trạng thái 2026-12-10 tối

| | |
|---|---|
| Repo | github.com/khacvu0505/scrapcast (**public**, branch `main`) |
| Đã push | `c325c14` + merge `ac409e6` (18:05) · **`bc5c6e6` phase 8 + sửa deploy (12-10 23:11)** |
| Web đang chạy | https://scrapcastcheck.vercel.app/ (Vercel, từ 12-11) · https://khacvu0505.github.io/scrapcast/ — **bản Next.js** (đăng 12-10 23:12 VN, run 48589655279: build ✓, data skipped, **deploy ✓** → bản sửa `if:` đã chạy đúng) |
| Lịch chạy | GitHub Actions `daily` 06:30 VN (23:30 UTC) + chạy khi push code (`web/**`, `collector/**`, workflow) |

Giai đoạn (chi tiết: `docs/plans/261210-1515-phase-1-collector-evidence-alert/`):

| # | Việc | Trạng thái |
|---|---|---|
| 1 | Thu thập giá thế giới (LME, SHFE, COMEX, Brent, tỷ giá VCB) | xong, đã review |
| 2 | Đọc Sheet giá vựa + báo cáo bằng chứng `data/evidence.md` | xong, đã review |
| 3 | Cảnh báo Telegram | **hoãn** (user xem trên web trước) |
| 4 | GitHub Actions | xong; lỗi deploy khi push **đã sửa + kiểm chứng** (12-10) |
| 5 | Trang tĩnh HTML từ Python | **đã bỏ** 12-10 |
| 6 | Web Next.js trong `web/` | **đang chạy** trên GitHub Pages |
| 7 | Nhật ký tín hiệu + chấm 3/5/7/10 ngày | **đã push**; `data/signals.csv` bắt đầu từ lượt 06:30 đầu tiên |
| 8 | Lấy bù SHFE 2026 + lịch sử tỷ giá (`phase-08-…md`) | **xong + đã push `bc5c6e6`** (backfill 0 lỗi sau 1 lần chạy lại; 105 test xanh) |
| 9 | Trang báo cáo theo nhóm (`phase-09-…md`) | **xong + đã push `f0d1340`** (12-11, deploy ✓) |
| 11 | Link Vercel (`phase-11-…md`) | **chạy 12-11:** https://scrapcastcheck.vercel.app/ — còn kiểm: commit bot 12/12 có tự deploy không |
| 12 | Phóng to / kéo biểu đồ nhóm (`phase-12-…md`) | **xong + đã push `10b311e`** (12-11): cuộn = phóng, kéo = di chuyển, nút "Đặt lại"; gói `chartjs-plugin-zoom` 3.0.2 |
| — | Tách phần tỷ giá trên web (12-11, sửa nhỏ, chưa push) | "USD −8,2% · tỷ giá +1,3%" dưới % theo VND: thẻ dự kiến, dòng "Từ lần báo giá cuối", cột Giá thế giới. `site_data.split_fx`: (1+VND) = (1+USD)(1+tỷ giá), chính xác |
| 10 | Lưu Yahoo Brent BZ=F, chỉ dữ liệu (`phase-10-…md`, O8) | **xong + đã push** `75b71d9` (12-11) |
| 13 | Dự kiến hôm nay / các ngày tới / các lần trước + 3 mức mạnh (`phase-13-…md`) | **xong + đã push** `c6e6ad1` + `c475ae5` (12-11), web ✓ |
| 14 | Trang chủ gọn: ô Dự kiến 1 dòng/nhóm + ô Chi tiết, bỏ lặp (`phase-14-…md`) | **xong + đã push** `402b1c1` (12-11), web ✓ |
| 15 | Vựa thứ 2 Hoàng Huân: tách riêng, chỉ để so sánh (`phase-15-…md`) | **xong + đã push** `7e06ed2` (12-11); 20 dòng Sheet đã thêm |

Phase 8 (12-10): tỷ giá chuyển sang API web Vietcombank theo ngày (`sources/vietcombank_history.py`), chỉ lưu
**giá bán cuối ngày của ngày đã qua**; bỏ nguồn XML (giá trong ngày). Lệnh mới `backfill --from`. Đã thử thật
(file tạm): 3 ngày SHFE + 3 ngày tỷ giá OK; SHFE trùng khớp dữ liệu bot.

**Lỗi deploy khi push — đã sửa và kiểm chứng 12-10 (run 48589655279 có deploy ✓):** job `deploy` thiếu `if:`, nên khi `data` bị skip (lượt push)
thì `deploy` cũng bị skip (lượt 48531834192). Đã thêm `if: always() && needs.build.result == 'success'`
(`.github/workflows/daily.yml`). Kiểm chứng: sau lần push tới, job `deploy` phải chạy (không còn "skipped").

**Kết quả backfill 12-10 (đã push trong `bc5c6e6`):** SHFE_* 2026-01-05 → 2026-12-10 (227 phiên; 19 ngày nghỉ TQ = NO_TRADING, bình thường;
27/05 lần đầu timeout, chạy lại OK). Tỷ giá VCB cuối ngày 2026-01-02 → 2026-12-09 (+ dòng XML 10/12, bot sẽ thay bằng giá cuối ngày).
`data/evidence.md` hết "(chưa tính tỷ giá)"; % thế giới giờ theo VND → vài số đổi: Nhôm −1,6% (USD −1,1%), khớp chiều nhôm 2/3, bình 2/4.
Nhớt hiện "?" vì Brent FRED chưa có phiên sau 08/12 (EIA ra số **theo tuần**, xem 12-11) — bình thường.
Việc nhỏ ghi lại: (1) **[đã sửa 12-11, chưa push]** web vẫn hiện "(chưa tính tỷ giá)" cho mặt hàng vừa báo giá hôm nay (0%, không có phiên ở giữa → `fx_included` false) — nên ẩn khi pct = 0 và không có phiên;
(2) `backfill` chạy lại sẽ hỏi lại các ngày nghỉ SHFE (404 không được lưu) — vô hại, ~20 request.

**Sheet 12-10:** user thêm **Nhớt 09/12 = 12** (Phế Liệu Sài Gòn). So với 01/12 (11,7): vựa **+2,6%**, Brent **+2,2%**
(30/11 → 08/12) → **cùng chiều**, trễ ~8 ngày. Lần trước 30/10 → 30/11: vựa +9,5% nhưng Brent −13,3% → **ngược chiều**.
Không tính vào chấm 3/5/7/10 ngày (nhật ký tín hiệu bắt đầu 11/12), chỉ tính vào bằng chứng.

## Việc tiếp theo & hạn chót

**Mới nhất (31/12, phase 23):**
- **01/01/2027 sáng:** `fetch_log.csv` phải có `yahoo:…` = OK (sau khi push bản sửa); phiên SHFE 31/12 phải `rows=6`.
- **Hằng ngày (user):** thêm giá Bình + Sắt đều hơn; gửi giá Hoàng Huân mỗi lần có, kể cả không đổi.
- **~02–03/2027:** đọc bảng đó, xét đổi nguồn cho Bình / Nhôm theo tiêu chí trong plan phase 23.
- **~09/2027 và ~12/2027:** thêm lịch nghỉ 2028 của LME và SHFE vào `config.MARKET_HOLIDAYS`.

**14/12:**
- **02/2027:** xem lại `STATS_FROM` (dùng thêm dữ liệu 2025 cho "rất mạnh" / "Nên xem lại"?) cùng lúc với các ngưỡng khác.

**13/12 hết session:**
- **14/12 sáng (thứ Hai):** phải nhận tin Telegram đầu tiên theo mẫu mới "📋 ScrapCast 14/12 — các ngày tới" (+ "📢 … có thay đổi" nếu có nhóm đổi). Không nhận → xem bước
  "Telegram message…" trong log run 06:30 (in lý do, không in token) và `data/alerts.csv`.
- **Hằng ngày (user):** nhập Sheet mọi lần nghe giá vựa (kể cả không đổi) — giờ còn quyết định cả mốc đo (phase 18) và tin Telegram.
- **~16–17/12:** EIA ra số Brent → Nhớt hết "?"; giá nhôm vựa mới → kiểm dự kiến "Nhôm có thể giảm, khoảng 21–24/12".
- **~21–24/12:** xem vựa nhôm có giảm trong khoảng dự kiến không (lần đầu kiểm được "vựa có thể đổi khoảng").
- **28–31/12 (bắt buộc):** ít nhất 1 lần `collect` trong năm (Westmetall chỉ hiện năm hiện tại) — bot hằng ngày lo nếu còn chạy.
- **~02–03/2027:** đủ dữ liệu → chỉnh `BASE_MAX_DAYS` / độ trễ theo từng nhóm, xem lại backtest phase 18, lộ trình độ chính xác.

**Lịch sử (trước 13/12):**

Trạng thái 12-11 tối: hết session, mọi thứ đã push (code `726b21e`, bot `fbc92b8`). Web: https://scrapcastcheck.vercel.app/ · https://khacvu0505.github.io/scrapcast/
Bài học 12-11: lệnh `git add` dài bị cắt khi dán → commit thiếu file, CI fail ở test (deploy bị bỏ, web không hỏng). Đưa lệnh git thành nhiều dòng ngắn.
Vercel **đã tự deploy theo commit bot** (lượt tay 11/12 → trang có schema 4) → việc (2) ngày 12/12 coi như đã kiểm.

- **Hằng ngày (user):** nhập Sheet **mọi lần báo giá, kể cả không đổi**, đúng ngày nghe giá, mặt hàng chính (user 12-11): Đồng mô tơ, Đồng phế, Sắt, Bình nhỏ (= Bình Honda), Bình tải, Nhớt, Xingfa, **nhôm máy (= nhôm xe máy = dòng "Nhôm")**.
- **13/12 sáng (sau khi push cron mới + cài cron-job.org):** API `actions/runs?per_page=5` — phải thấy lượt `workflow_dispatch` ~06:30 VN
  (cron ngoài) và/hoặc `schedule` ~06:17 / 07:43; trang web "Cập nhật" = 13/12. cron-job.org có nhật ký từng lần gọi: mã 204 = OK,
  401/403 = token sai/hết hạn/thiếu quyền Actions, 404 = sai đường dẫn hoặc token không thấy repo. Ghi lịch gia hạn token trước ngày hết hạn.
- Vercel deploy theo commit bot: **đã chạy 11/12 và 12/12** — chỉ cần liếc ngày "Cập nhật".
- **14/12 sáng (thứ Hai):** phải nhận tin "📋 ScrapCast tuần này"; nếu Nhôm vẫn "giảm" thì không có tin "đổi". Không nhận → xem bước
  "Telegram message…" trong log run 06:30 (in lý do, không in token).
- ~~13/12 — Telegram báo khi dự kiến đổi~~ **XONG 13/12 (phase 17)**. Ghi chú gốc:
  1. Viết plan `phase-17-telegram-outlook-change.md` → user duyệt. Hai câu cần user chốt: (a) nhắn khi nào — đề xuất **chỉ khi một nhóm
     đổi trạng thái** (đứng yên ↔ tăng ↔ giảm; "?" không tính là đổi, giữ trạng thái biết gần nhất); (b) nhắn cho riêng user hay **nhóm gia đình**.
  2. User (~15 phút): @BotFather `/newbot` → token; nhắn bot 1 tin (hoặc thêm bot vào nhóm) → lấy chat id qua
     `https://api.telegram.org/bot<token>/getUpdates` (user tự mở, không dán token vào chat); GitHub → Settings → Secrets → Actions:
     `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`.
  3. Code (dự kiến): `collector/scrapcast/alert.py` đọc `data/site-data.json` vừa ghi (cùng số với web), trạng thái nhóm lấy từ
     `outlook[<mốc dài nhất>]` (up/watch + dir>0 = tăng, down/watch + dir<0 = giảm, quiet/lean = đứng yên, unknown = bỏ qua);
     so với dòng cuối mỗi nhóm trong `data/alerts.csv` (date, time, group, state, label, world); có đổi → 1 tin gộp mọi nhóm đổi +
     dòng "Chưa đổi: …" + link web + "chỉ là gợi ý theo giá thế giới". Lần đầu (chưa có alerts.csv) → 1 tin tóm tắt để user biết đã bật.
     Thiếu secrets → bỏ qua, **không ghi log** (để khi có secrets thì gửi tóm tắt). Gửi lỗi → không ghi log (lượt sau thử lại), lượt chạy
     vẫn xanh. `cli.py alert [--dry-run]` (dry-run chỉ in tin). Test với dữ liệu giả.
  4. `daily.yml` job `data`: bước `python -m scrapcast.cli alert` sau bước `site --record-signals`, trước "Save data" (để commit alerts.csv),
     `env` lấy 2 secrets, `continue-on-error: true`. Concurrency `daily-data` đã xếp hàng các lượt → không nhắn trùng.
  5. Gửi 1 tin thử (Run workflow) → user xác nhận nhận được.
  Tin mẫu đã cho user xem 12-12: "ScrapCast — dự kiến đổi (15/12) • Nhôm: đứng yên → ▼ có thể giảm (Nhôm LME ↓ 2,3% từ 12/12; vựa thường
  đổi sau 10–13 ngày) / Chưa đổi: Đồng, Bình, Sắt (đứng yên) · Nhớt (?) / Xem: https://scrapcastcheck.vercel.app/".
  Phase 03 cũ (`phase-03-telegram-seller-alert.md`, theo từng mặt hàng) thay bằng phase 17.
- **"Nên xem lại" đã lên web (phase 16, push `87c5d6c` 12-12)**; sau đó thêm lượt "cho rõ" (6 điểm, xem plan phase-16; chờ user push): lý do chung nói 1 lần, "Lập dd/mm lúc HH:MM", "so với lúc vựa báo giá dd/mm", "mới so được n/15 lần".
  User chốt: ngày "Nên xem lại" **tính lại mỗi sáng theo giá thế giới mới** (sớm lên khi gần ngưỡng, lùi dần khi đứng yên) — không giữ cố định.
  Chi tiết: ô ở đầu DỰ KIẾN "Nên xem lại sớm nhất: sáng thứ Năm 17/12 (Nhôm, Đồng)" +
  mỗi nhóm 1 dòng; Python `group_data.recheck`, quy tắc trong `config` (CHECK_WEEKDAYS, RECHECK_CHANCE 25%, RECHECK_MAX_SESSIONS 5).
  Hướng dẫn dùng đã nói với user 12-12: web chỉ đổi sáng thứ Ba–thứ Bảy
  (hoặc khi vựa báo giá mới); vào lại theo dòng "còn x%": < 1% → sáng hôm sau; "cần đổi thêm 2%": Nhôm/Đồng 2–3 ngày làm việc, Bình ~1 tuần,
  Nhớt theo lần EIA ra số. Căn cứ (đo 12-12 trên `world_prices.csv` 2026, theo USD): trung vị 1 phiên Nhôm/Đồng LME 3M ~0,7%, Chì ~0,5%,
  Brent FRED ~2,4%; tỉ lệ cửa sổ chạm ≥ 2% sau 1/3/5 phiên: Nhôm 12/31/44%, Đồng 10/34/44%, Chì 1/9/19%, Brent 57/74/81%. Sắt chưa đo.
- **Phase 16:** user bấm thử bản local rồi push. Ngày đầu tiên có nhóm hiện ↑/↓: xem ô Chi tiết có cột "vựa kịp đổi giá?" đúng không
  (Nhôm chậm 10–13 ngày → 1/3/5/7 "có thể chưa kịp", 10 "kịp").
- Máy Windows `D:\scrapcast`: đã `npm ci` và tạo `.venv` (Python 3.12 + requirements + **`tzdata`**: Windows thiếu dữ liệu múi giờ, không có
  thì 4 file test lỗi `ZoneInfoNotFoundError`). Lệnh test trên Windows: `cd collector` rồi `../.venv/Scripts/python -m pytest -q` (157 test).
  Xem web với dữ liệu khác mà không đụng `data/`: đặt `SITE_DATA_FILE=<file>` trước `npm run dev` / `next build`.
- **~16–17/12:** EIA ra số Brent mới → Nhớt hết "chưa đo được"; xem lại tín hiệu nhớt.
- **~17/12:** user gửi giá nhôm vựa mới → kiểm tra dự đoán "giữ 53 hoặc xuống 52, không tăng" (đưa ra 10/12).
- **28–31/12 (bắt buộc):** ít nhất 1 lần `collect` (Westmetall chỉ hiện năm hiện tại). Bot hằng ngày lo nếu nó vẫn chạy — kiểm lại.
- **~giữa 01/2027 (nếu muốn đo Tết 2027):** đánh dấu cửa sổ Tết trên dữ liệu (chỉ ghi, không đổi luật). User 12-11: đợi thêm dữ liệu, làm sau.
  Có giá vựa Tết các năm trước thì nhập Sheet lúc nào cũng được. Tết 2027 ≈ 06/02/2027 (chưa kiểm lịch).
- **~02–03/2027 (≥ 15 lần đổi giá / nhóm):** Giai đoạn 2–3 của "Lộ trình tăng độ chính xác"; xem lại O1–O8 trong plan.md; so FRED vs Yahoo BZ=F cho Nhớt (phase 10).
- Ý tưởng nhỏ (chưa làm): zoom cho biểu đồ trang từng mặt hàng (ý "chiều thế giới 1 lần, bỏ 5 badge" = phase 16, đã làm 12-12);
  cột "Giá thế giới" trong bảng xuống dòng chữ "USD … · tỷ giá …" (cột hẹp).
- Để sau: cảnh báo Telegram, giá thép nội địa (Sắt), giá xăng dầu trong nước (Nhớt / O4). Tác nhân không đo được (nhà máy khát hàng, chính sách): bỏ qua.

## Lộ trình tăng độ chính xác dự đoán (user chốt 12-10)

Nguyên tắc: **gom dữ liệu → đo → chỉnh từng thứ một**. Nhiều dữ liệu **không tự làm** dự đoán chính xác hơn: nó giúp
**đo được** đúng bao nhiêu và **chỉnh** được quy tắc. Nếu một nhóm không đi theo thế giới, thêm dữ liệu chỉ chứng minh điều đó
→ khi ấy ghi trung thực "không dự đoán được", không cố ép.

**Giai đoạn 1 — Gom dữ liệu (12/2026 → ~02/2027).** KHÔNG đổi quy tắc dự đoán (ngưỡng ±2%, mốc 3/5/7/10, nguồn thế giới) để phép đo công bằng. (12-11: user thêm mốc **1 ngày** = "ngày mai"; 3/5/7/10 giữ nguyên, đã kiểm số không đổi; tối đa vẫn 10 ngày. Xem lại 02/2027: cân nhắc 14 ngày cho Nhôm — vựa chậm 10–13 ngày.)
- Hệ thống: bot 06:30 ghi `data/signals.csv` mỗi ngày (từ 11/12), tự chấm sau 3/5/7/10 ngày; tỷ giá có lịch sử sau phase 8 → % theo VND.
- User nhập Sheet: (1) **mọi lần báo giá, kể cả giá không đổi** ("vẫn 53" cũng là dữ liệu); (2) ưu tiên **5 loại chính**: Nhôm, Đồng mô tơ, Bình Honda, Sắt, Nhớt;
  (3) **đúng ngày nghe giá**; (4) cố định **một vựa** nếu được, ghi cột Nguồn (2 vựa khác giá trông như đổi giá — O7).
- Ước tính (chưa chắc): nhôm ~3 lần đổi/2,5 tuần, bình ~4 lần/tháng → đủ 15 lần khoảng **02–03/2027**.

**Giai đoạn 2 — Đo (khi một nhóm có ≥ 15 lần).** Với từng nhóm × từng mốc 3/5/7/10 ngày:
- Tỉ lệ đúng của tín hiệu ↑/↓ **so với đoán "không đổi" trên cùng các lần** (đã có trong `signal_log.py`, tính theo *lần/tình huống*).
- Chỉ giữ dự đoán cho nhóm/mốc mà tín hiệu **đúng hơn rõ** mốc "không đổi"; nhóm nào không hơn → web ghi "không dự đoán được".
- Ghi kết quả đo vào plan (bảng O1–O8), có ngày đo và số lần.

**Giai đoạn 3 — Chỉnh, mỗi lần MỘT thứ, thử trên dữ liệu cũ (backtest).** Ghi quy tắc mới **trước** khi thử; chỉ giữ nếu tốt hơn rõ
trên cùng các lần; ghi lại mọi thay đổi (ngày, lý do, số liệu trước/sau). Không chỉnh cho vừa vài lần lẻ.
| Thứ cần chỉnh | Ví dụ / bằng chứng hiện có |
|---|---|
| Nguồn thế giới cho từng nhóm | Nhôm: LME vs SHFE vs COMEX (O1). Nhớt: Brent có thể không hợp (1 lần ngược chiều, 1 lần cùng chiều) → thử giá xăng dầu trong nước / Yahoo BZ=F (O4, O8) |
| Ngưỡng tín hiệu theo nhóm | Bình đổi theo bước ~1% (22,5→22,2→22→21,7→22) → 2% có thể quá cao (O3) |
| Độ trễ theo nhóm | Nhớt "4–12 ngày" (2–3 lần) → thu hẹp thành con số điển hình; nhôm 10–13 ngày (O5). **User 12-11:** "1 ngày tăng thì 10 ngày cũng tăng — không thực tế". Thử 12-11 (3–6 lần/nhóm): quy tắc "N < độ trễ → đoán giữ giá" KHÔNG tốt hơn (Nhôm 5 ngày 2/4 → 1/4, Nhớt 1 ngày 1/4 → 0/4) vì vựa vẫn đổi giá mỗi 3–8 ngày dù thế giới đứng yên. → Đợi ≥ 15 lần rồi thử lại: (a) độ trễ, (b) thế giới dịch theo độ trễ (giá N ngày tới ~ thế giới N − trễ ngày trước) |
| Tỷ giá | Sau phase 8: so % theo VND thay vì USD/CNY |
| Nhiễu vựa | Ngưỡng < 0,5% = không đổi có hợp với từng nhóm không |

**Giai đoạn 4 — Nâng cao (khi ≥ 25 lần / nhóm).**
- Kết hợp tín hiệu (vd LME và SHFE cùng chiều → độ tin cao hơn); hiện **% độ tin chỉ khi đo được**.
- Có thể dự đoán **mức** đổi (bao nhiêu %) — chỉ khi dữ liệu đủ và kiểm chứng được; trước đó chỉ dự đoán **chiều**.
- Vẫn giữ: không LLM, không database, không bịa số; thiếu dữ liệu ghi "?" / "chưa đủ dữ liệu".

## Quyết định đã chốt (đừng hỏi lại)

- Mục đích: giúp user **quyết định khi nào bán** phế liệu (xe máy rã). Không phải lời khuyên mua bán.
- Tác nhân **không đo được** (nhà máy khát hàng cục bộ, chính sách nhập khẩu / tắc cảng): **bỏ qua** (user 12-11). Không đoán, không ghi lý do thay vựa. Tỷ giá đã tính (VND từ phase 8); độ trễ đã đo (lag). Giá xăng dầu / thép nội địa vẫn ở danh sách "để sau".
- **Giá vựa nhập trong Google Sheet** (mỗi ngày hoặc vài ngày/lần), **chỉ cần ngày, mặt hàng, giá**; nguồn không bắt buộc. Tin "đã thu hồi" → bỏ qua. Sheet để quyền "ai có link cũng sửa" (user chọn giữ nguyên, đừng nhắc lại trừ khi thấy dữ liệu bị phá).
- **Không database**, không login, không OpenAI/LLM, không tin tức RSS, không Zustand, không cron route, không form nhập giá, không nút "Chạy dự báo ngay".
- Mốc dự báo chỉ **3 / 5 / 7 / 10 ngày** (tối đa 10). Ngưỡng tín hiệu **±2%**. Nhiễu vựa < 0,5% = không đổi.
- Hosting: **1 repo public** trên tài khoản cá nhân, GitHub Pages **+ Vercel** (12-11 user muốn link Vercel; cùng repo, Root Directory `web`, không sửa code — `phase-11-vercel-link.md`). 12-10 user cho `docs/plans/` và `docs/HANDOFF.md` **lên git, công khai** → đừng ghi thông tin nhạy cảm vào đây.
- Cấu trúc thư mục (12-10): `collector/` (Python) · `data/` (dữ liệu chung) · `web/` (Next.js) · `docs/` (handoff + plans). Đã bỏ trang HTML Python cũ và `run-daily.sh`.
- Biểu đồ: Chart.js; mọi đường = 100 tại **cùng một ngày**; giá thế giới lấy phiên **trước** ngày vựa báo giá. (Mockup phase 9, 12-10: user muốn bỏ kiểu "= 100", dùng **giá thật** — đường thế giới + chấm giá vựa nằm trên đường, xem `phase-09-group-report-ui.md`.)
- Mặt hàng: nhôm (+ Xingfa, đà xô, đà trắng 6063, máy xô, máy lốc dầu, bố thắng xe máy), đồng mô tơ, đồng phế, sắt, bình Honda (= "bình nhỏ"), bình tải (xe tải), nhớt (đơn vị **lít**).

- (13/12) **Mốc đo % thế giới = lần vựa ĐỔI giá gần nhất, tối đa 14 ngày** (phase 18) — không phải lần báo giá cuối. Chỉnh lại khi có thêm dữ liệu.
- (13/12) **Telegram**: nhắn riêng user; chỉ khi nhóm đổi trạng thái (±2%) + tóm tắt sáng thứ Hai; tin ngắn; không nhắc vào ngày "Nên xem lại".
- (31/12, thay quy tắc 13/12) **Giá Hoàng Huân: thêm vào Sheet MỌI lần user gửi, kể cả không đổi** — để đo xem vựa này có báo trước vựa mình không (mới thấy 1 lần:
  Xingfa 16/12 → 17/12). Vẫn chỉ tham khảo, không vào dự kiến.
- (13/12, ĐÃ THAY bằng dòng trên) Giá Hoàng Huân: chỉ thêm vào Sheet khi CÓ mặt hàng đổi giá so với lần lưu cuối của Hoàng Huân (giá y nguyên thì bỏ qua —
  chỉ để so sánh, không ảnh hưởng dự kiến). Bảng 13/12 y hệt 10/12 → không thêm. Map như phase 15 (Xingfa giữa khoảng, Bố, Bình tải/Honda).
- (13/12) Ô DỰ KIẾN: mỗi nhóm có dự kiến + ngày Nên xem lại riêng (không có "một dự kiến chung"); 06:30 chỉ là cách máy tính lại.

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
| `collector/scrapcast/sources/*.py` | Westmetall (LME), SHFE, Vietcombank, FRED Brent, Yahoo COMEX + Brent BZ=F (chỉ lưu) |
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
../.venv/bin/python -m pytest -q                      # 127 test Python
../.venv/bin/python -m scrapcast.cli collect           # lấy giá thế giới (đụng site thật)
../.venv/bin/python -m scrapcast.cli backfill --from 2026-01-02   # lấy bù SHFE + tỷ giá (chạy 1 lần, ~30 phút, chạy lại được)
../.venv/bin/python -m scrapcast.cli report            # data/evidence.md
../.venv/bin/python -m scrapcast.cli site              # data/site-data.json
cd ../web && npm test && npm run lint && npm run dev  # web: 15 test, xem ở localhost:3000
PAGES_BASE_PATH=/scrapcast npx next build             # build giống GitHub Pages
```
Không chạy `site --record-signals` trên máy (để bot ghi nhật ký `data/signals.csv`, tránh lệch).

Cách chấm tín hiệu (sau review 12-10): gộp các ngày lặp cùng tình huống thành **1 lần**; giá vựa báo **trong ngày
tín hiệu** vẫn tính; bỏ qua (không tính) khi thế giới "?" hoặc giá vựa gốc đã bị sửa / nhập muộn; "chưa đủ dữ liệu"
khi < 15 lần tín hiệu; luôn so với mốc "không đổi" trên **cùng các lần tín hiệu**.

## Bẫy đã biết về dữ liệu

- LME **cash** có ngày nhảy ±8% (squeeze, không phải lỗi) → tín hiệu dùng **LME 3 tháng**.
- SHFE đổi hợp đồng (vd 2701→2702) trông như nhảy ~2% → luôn nối theo `value/prev_value` cùng hợp đồng.
- Westmetall chỉ hiện **năm hiện tại**; SHFE 404 vào ngày nghỉ; Vietcombank: dùng API `vietcombank.com.vn/api/exchangerates?date=` (giá bán **cuối ngày**), chỉ lấy ngày **đã qua** (giờ VN), nghỉ 5 s giữa các request; bản XML cũ (giá trong ngày) đã bỏ 12-10; Yahoo không chính thức (chỉ đối chiếu); FRED Brent = EIA spot, EIA ra số **theo tuần** (thứ Tư; 12-11 thấy "Release 12/9, Next 12/16") nên Nhớt hay "?" vài ngày; lệch ~6–12% so với Yahoo BZ=F và nhảy mạnh hơn (sd ngày 4,64% vs 2,81%) — chỉ so % đổi, không so mức giá.
- GitHub `schedule` có thể trễ hoặc **bị bỏ** khi tải cao (11/12 và 12/12 lượt 06:30 không chạy) → từ 12-12 dùng cron ngoài gọi `workflow_dispatch`, schedule phút lẻ chỉ dự phòng; vẫn có thể bấm Run workflow tay; chạy lại trong ngày an toàn.
- **Push code thay đổi Python → Vercel trễ hơn GitHub Pages:** lượt push tính lại `site-data.json` chỉ trong job build (cho Pages), không commit;
  Vercel dựng từ `data/site-data.json` đã commit → trường mới chỉ lên Vercel sau lượt bot kế tiếp (hoặc bấm Run workflow). Thấy 12-12 (`bad845d`).
- Yahoo: ngày phải tính theo múi giờ sàn (mùa hè EDT) — từng lệch 1 ngày, đã sửa.
- Sheet xuất số dạng `"10,5"`; ngày VN `dd/mm/yyyy` được hiểu; giá ngoài 0,5–2000 (nghìn đ) và ngày tương lai bị bỏ qua.

## Quy tắc làm việc với Claude

- **Không bao giờ** `git commit` / `git push`: chuẩn bị danh sách file + lời nhắn commit + lệnh để user tự chạy.
- **Google Sheet giá vựa (user cho phép 12-11):** được **thêm dòng mới** qua connector Google Sheets khi user nhờ — đưa dòng (đúng 7 cột:
  Ngày giờ tin · Ngày áp dụng · Nguồn · Mặt hàng · Giá · Tin gốc · Ghi chú) cho user xem, user ok mới ghi, ghi xong đọc lại để kiểm.
  **Không** sửa / xoá / sắp xếp dòng cũ (sai thì báo user tự sửa). Trước khi thêm: đọc Sheet, bỏ dòng đã có (cùng ngày + mặt hàng + giá).
  Connector **Google Sheets** `append_values` ghi được (đã thử 12-11: dòng 33 Nhớt 10/12); Drive báo `canEdit: false` là của connector Drive, bỏ qua.
  **Đừng xoá trắng dòng ở giữa Sheet:** `append_values` sẽ ghi vào chỗ trống đầu tiên (12-11: dòng Nhôm 11/12 rơi vào dòng 16 vừa xoá) — bot vẫn đọc đúng
  (sắp theo ngày) nhưng Sheet lộn thứ tự. Sửa/xoá dòng cũ chỉ khi user nhờ rõ (12-11: user nhờ điền Nguồn 6 dòng, bỏ dòng Máy lốc dầu 27/11).
  Thiếu quyền ghi hoặc connector chưa kết nối → báo user, đưa dòng để dán tay. (Ngoại lệ riêng cho Sheet này so với quy tắc chung "không ghi dữ liệu".)
- Repo dùng danh tính git **cá nhân** (cấu hình local của thư mục này); không đổi cấu hình global (email công ty).
- Hook trên máy chặn lệnh Bash có chứa tên một số thư mục (thư mục gói npm, thư mục build output, `.venv`…) → dùng `../.venv/bin/python` từ `collector/`, công cụ Read/Write, hoặc tránh nhắc tên đó trong lệnh.
- Mỗi giai đoạn: lập plan → user duyệt → code từng bước → test → code-reviewer → sửa → bàn giao.
- Không có dữ liệu thì ghi "chưa đủ dữ liệu" / "?" — không đoán.
