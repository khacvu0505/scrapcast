# Bằng chứng: giá vựa có đi theo giá thế giới không?

Cập nhật: 2026-12-20 06:30 (giờ VN). Chỉ dùng giá thế giới có TRƯỚC ngày vựa báo giá.
Vựa đổi < 0.5% coi như không đổi; thế giới phải đổi ≥ 1% mới tính là cùng chiều.
`?` = chưa có dữ liệu thế giới cho khoảng này (không đoán). "Trễ" = số ngày từ lúc thế giới đổi ≥ ngưỡng đến lúc vựa đổi giá, chỉ tính khi khớp chiều.
Lưu ý: hai lần đổi giá sát nhau có thể dùng chung cửa sổ 14 ngày (một biến động thế giới bị đếm nhiều lần), nên tỉ lệ "14 ngày" dễ trông tốt hơn thực tế.

## Nhôm

- Theo dõi: `LME_AL_3M` · 9 ngày có giá · ▓▓▓░░░░░░░░░░░░░░░░░░░░░░ 3/25 lần đổi giá (chưa đủ dữ liệu)
- Cùng chiều thế giới khi vựa đổi giá (từ lần báo giá trước): 2/3 (67%)
- Cùng chiều trong 14 ngày trước khi vựa đổi giá: 3/3 (100%)
- Theo từng nguồn: LME_AL_3M 2/3 (67%) · SHFE_AL 1/3 (33%) · COMEX_ALI 2/3 (67%)
- Độ trễ (ngày): trung vị 11.5, từ 10 đến 13
- Quy tắc ±2% đoán đúng: 4/8 (50%) · mốc "giá không đổi": 5/8 (62%)
- Giá vựa / giá thế giới (VND): 73% (lệch ±2%, n=9)

| Từ | Đến | Giá vựa | Đổi | Thế giới | Đối chiếu | Khớp | TG 14 ngày | Khớp 14n | Trễ |
|---|---|---|---|---|---|---|---|---|---|
| 2026-11-19 | 2026-11-27 | 55 → 52 | ↓ -5.5% | -1.1% | SHFE_AL:-2.7% COMEX_ALI:-2.8% | ✔ | -6.5% | ✔ | 10 |
| 2026-11-27 | 2026-11-30 | 52 → 51 | ↓ -1.9% | +0.6% | SHFE_AL:+1.5% COMEX_ALI:+0.0% | ✘ | -5.6% | ✔ | 13 |
| 2026-11-30 | 2026-12-05 | 51 → 53 | ↑ +3.9% | +1.2% | SHFE_AL:-0.1% COMEX_ALI:+4.8% | ✔ | +1.5% | ✔ | - |
| 2026-12-05 | 2026-12-11 | 53 → 53 | → +0.0% | -1.4% | SHFE_AL:-4.4% COMEX_ALI:-2.2% | - | - | - | - |
| 2026-12-11 | 2026-12-12 | 53 → 53 | → +0.0% | -1.7% | SHFE_AL:-2.0% COMEX_ALI:+1.1% | - | - | - | - |
| 2026-12-12 | 2026-12-14 | 53 → 53 | → +0.0% | +0.0% | SHFE_AL:+0.0% COMEX_ALI:+0.0% | - | - | - | - |
| 2026-12-14 | 2026-12-16 | 53 → 53 | → +0.0% | -3.2% | SHFE_AL:-2.7% COMEX_ALI:+0.2% | - | - | - | - |
| 2026-12-16 | 2026-12-17 | 53 → 53 | → +0.0% | +0.9% | SHFE_AL:-0.3% COMEX_ALI:-0.2% | - | - | - | - |

## Xingfa + sàn cont

- Theo dõi: `LME_AL_3M` · 6 ngày có giá · ▓▓▓░░░░░░░░░░░░░░░░░░░░░░ 3/25 lần đổi giá (chưa đủ dữ liệu)
- Cùng chiều thế giới khi vựa đổi giá (từ lần báo giá trước): 1/3 (33%)
- Cùng chiều trong 14 ngày trước khi vựa đổi giá: 2/3 (67%)
- Theo từng nguồn: LME_AL_3M 1/3 (33%) · SHFE_AL 1/3 (33%) · COMEX_ALI 0/3 (0%)
- Độ trễ (ngày): trung vị 8, từ 8 đến 8
- Quy tắc ±2% đoán đúng: 1/5 (20%) · mốc "giá không đổi": 2/5 (40%)
- Giá vựa / giá thế giới (VND): 97% (lệch ±1%, n=6)

| Từ | Đến | Giá vựa | Đổi | Thế giới | Đối chiếu | Khớp | TG 14 ngày | Khớp 14n | Trễ |
|---|---|---|---|---|---|---|---|---|---|
| 2026-11-25 | 2026-12-10 | 70 → 70 | → +0.0% | +1.4% | SHFE_AL:-4.5% COMEX_ALI:+1.1% | - | - | - | - |
| 2026-12-10 | 2026-12-11 | 70 → 71 | ↑ +1.4% | +0.2% | SHFE_AL:-1.0% COMEX_ALI:-0.2% | ✘ | +0.4% | ✘ | - |
| 2026-12-11 | 2026-12-14 | 71 → 70 | ↓ -1.4% | -1.7% | SHFE_AL:-2.0% COMEX_ALI:+1.1% | ✔ | -1.9% | ✔ | - |
| 2026-12-14 | 2026-12-16 | 70 → 70 | → +0.0% | -3.2% | SHFE_AL:-2.7% COMEX_ALI:+0.2% | - | - | - | - |
| 2026-12-16 | 2026-12-17 | 70 → 68 | ↓ -2.9% | +0.9% | SHFE_AL:-0.3% COMEX_ALI:-0.2% | ✘ | -5.8% | ✔ | 8 |

## Đà xô

- Theo dõi: `LME_AL_3M` · 2 ngày có giá · ▓░░░░░░░░░░░░░░░░░░░░░░░░ 1/25 lần đổi giá (chưa đủ dữ liệu)
- Cùng chiều thế giới khi vựa đổi giá (từ lần báo giá trước): 1/1 (100%)
- Cùng chiều trong 14 ngày trước khi vựa đổi giá: 1/1 (100%)
- Theo từng nguồn: LME_AL_3M 1/1 (100%) · SHFE_AL 1/1 (100%) · COMEX_ALI 0/1 (0%)
- Độ trễ (ngày): trung vị 8, từ 8 đến 8
- Quy tắc ±2% đoán đúng: 1/1 (100%) · mốc "giá không đổi": 0/1 (0%)
- Giá vựa / giá thế giới (VND): 91% (lệch ±0%, n=2)

| Từ | Đến | Giá vựa | Đổi | Thế giới | Đối chiếu | Khớp | TG 14 ngày | Khớp 14n | Trễ |
|---|---|---|---|---|---|---|---|---|---|
| 2026-11-25 | 2026-12-17 | 66 → 64 | ↓ -3.0% | -2.5% | SHFE_AL:-10.1% COMEX_ALI:+2.0% | ✔ | -5.8% | ✔ | 8 |

## Đà trắng (6063)

- Theo dõi: `LME_AL_3M` · 2 ngày có giá · ▓░░░░░░░░░░░░░░░░░░░░░░░░ 1/25 lần đổi giá (chưa đủ dữ liệu)
- Cùng chiều thế giới khi vựa đổi giá (từ lần báo giá trước): 1/1 (100%)
- Cùng chiều trong 14 ngày trước khi vựa đổi giá: 1/1 (100%)
- Theo từng nguồn: LME_AL_3M 1/1 (100%) · SHFE_AL 1/1 (100%) · COMEX_ALI 0/1 (0%)
- Độ trễ (ngày): trung vị 8, từ 8 đến 8
- Quy tắc ±2% đoán đúng: 1/1 (100%) · mốc "giá không đổi": 0/1 (0%)
- Giá vựa / giá thế giới (VND): 102% (lệch ±0%, n=2)

| Từ | Đến | Giá vựa | Đổi | Thế giới | Đối chiếu | Khớp | TG 14 ngày | Khớp 14n | Trễ |
|---|---|---|---|---|---|---|---|---|---|
| 2026-11-25 | 2026-12-17 | 74 → 72 | ↓ -2.7% | -2.5% | SHFE_AL:-10.1% COMEX_ALI:+2.0% | ✔ | -5.8% | ✔ | 8 |

## Máy xô

- Theo dõi: `LME_AL_3M` · 1 ngày có giá · ░░░░░░░░░░░░░░░░░░░░░░░░░ 0/25 lần đổi giá (chưa đủ dữ liệu)
- Mới có 1 giá, chưa so sánh được.

## Bố thắng xe máy

- Theo dõi: `LME_AL_3M` · 2 ngày có giá · ▓░░░░░░░░░░░░░░░░░░░░░░░░ 1/25 lần đổi giá (chưa đủ dữ liệu)
- Cùng chiều thế giới khi vựa đổi giá (từ lần báo giá trước): 1/1 (100%)
- Cùng chiều trong 14 ngày trước khi vựa đổi giá: 1/1 (100%)
- Theo từng nguồn: LME_AL_3M 1/1 (100%) · SHFE_AL 1/1 (100%) · COMEX_ALI 1/1 (100%)
- Độ trễ (ngày): trung vị 10, từ 10 đến 10
- Quy tắc ±2% đoán đúng: 0/1 (0%) · mốc "giá không đổi": 0/1 (0%)
- Giá vựa / giá thế giới (VND): 58% (lệch ±0%, n=2)

| Từ | Đến | Giá vựa | Đổi | Thế giới | Đối chiếu | Khớp | TG 14 ngày | Khớp 14n | Trễ |
|---|---|---|---|---|---|---|---|---|---|
| 2026-11-19 | 2026-11-27 | 43 → 42 | ↓ -2.3% | -1.1% | SHFE_AL:-2.7% COMEX_ALI:-2.8% | ✔ | -6.5% | ✔ | 10 |

## Đồng mô tơ

- Theo dõi: `LME_CU_3M` · 6 ngày có giá · ▓░░░░░░░░░░░░░░░░░░░░░░░░ 1/25 lần đổi giá (chưa đủ dữ liệu)
- Cùng chiều thế giới khi vựa đổi giá (từ lần báo giá trước): 1/1 (100%)
- Cùng chiều trong 14 ngày trước khi vựa đổi giá: 1/1 (100%)
- Theo từng nguồn: LME_CU_3M 1/1 (100%) · SHFE_CU 1/1 (100%) · COMEX_HG 1/1 (100%)
- Độ trễ (ngày): trung vị 2, từ 2 đến 2
- Quy tắc ±2% đoán đúng: 5/5 (100%) · mốc "giá không đổi": 4/5 (80%)
- Giá vựa / giá thế giới (VND): 101% (lệch ±2%, n=6)

| Từ | Đến | Giá vựa | Đổi | Thế giới | Đối chiếu | Khớp | TG 14 ngày | Khớp 14n | Trễ |
|---|---|---|---|---|---|---|---|---|---|
| 2026-12-10 | 2026-12-11 | 318 → 317 | → -0.3% | +0.4% | SHFE_CU:+0.1% COMEX_HG:-1.7% | - | - | - | - |
| 2026-12-11 | 2026-12-12 | 317 → 317 | → +0.0% | -1.7% | SHFE_CU:-0.7% COMEX_HG:-1.3% | - | - | - | - |
| 2026-12-12 | 2026-12-14 | 317 → 317 | → +0.0% | +0.0% | SHFE_CU:+0.0% COMEX_HG:+0.0% | - | - | - | - |
| 2026-12-14 | 2026-12-16 | 317 → 314 | ↓ -0.9% | -4.0% | SHFE_CU:-3.7% COMEX_HG:-2.7% | ✔ | -5.7% | ✔ | 2 |
| 2026-12-16 | 2026-12-17 | 314 → 314 | → +0.0% | +1.1% | SHFE_CU:+1.1% COMEX_HG:-0.3% | - | - | - | - |

## Đồng phế

- Theo dõi: `LME_CU_3M` · 5 ngày có giá · ▓▓░░░░░░░░░░░░░░░░░░░░░░░ 2/25 lần đổi giá (chưa đủ dữ liệu)
- Cùng chiều thế giới khi vựa đổi giá (từ lần báo giá trước): 2/2 (100%)
- Cùng chiều trong 14 ngày trước khi vựa đổi giá: 2/2 (100%)
- Theo từng nguồn: LME_CU_3M 2/2 (100%) · SHFE_CU 1/2 (50%) · COMEX_HG 2/2 (100%)
- Độ trễ (ngày): trung vị 2, từ 2 đến 2
- Quy tắc ±2% đoán đúng: 3/4 (75%) · mốc "giá không đổi": 2/4 (50%)
- Giá vựa / giá thế giới (VND): 91% (lệch ±1%, n=5)

| Từ | Đến | Giá vựa | Đổi | Thế giới | Đối chiếu | Khớp | TG 14 ngày | Khớp 14n | Trễ |
|---|---|---|---|---|---|---|---|---|---|
| 2026-12-10 | 2026-12-12 | 293 → 290 | ↓ -1.0% | -1.3% | SHFE_CU:-0.6% COMEX_HG:-3.0% | ✔ | -1.4% | ✔ | - |
| 2026-12-12 | 2026-12-14 | 290 → 290 | → +0.0% | +0.0% | SHFE_CU:+0.0% COMEX_HG:+0.0% | - | - | - | - |
| 2026-12-14 | 2026-12-16 | 290 → 274 | ↓ -5.5% | -4.0% | SHFE_CU:-3.7% COMEX_HG:-2.7% | ✔ | -5.7% | ✔ | 2 |
| 2026-12-16 | 2026-12-17 | 274 → 274 | → +0.0% | +1.1% | SHFE_CU:+1.1% COMEX_HG:-0.3% | - | - | - | - |

## Sắt

- Theo dõi: `SHFE_RB` · 5 ngày có giá · ▓░░░░░░░░░░░░░░░░░░░░░░░░ 1/25 lần đổi giá (chưa đủ dữ liệu)
- Cùng chiều thế giới khi vựa đổi giá (từ lần báo giá trước): 0/1 (0%)
- Cùng chiều trong 14 ngày trước khi vựa đổi giá: 0/1 (0%)
- Theo từng nguồn: SHFE_RB 0/1 (0%) · SHFE_HC 0/1 (0%)
- Độ trễ (ngày): chưa đo được
- Quy tắc ±2% đoán đúng: 3/4 (75%) · mốc "giá không đổi": 3/4 (75%)
- Giá vựa / giá thế giới (VND): 68% (lệch ±0%, n=5)

| Từ | Đến | Giá vựa | Đổi | Thế giới | Đối chiếu | Khớp | TG 14 ngày | Khớp 14n | Trễ |
|---|---|---|---|---|---|---|---|---|---|
| 2026-12-10 | 2026-12-11 | 8.1 → 8.1 | → +0.0% | -0.2% | SHFE_HC:-0.1% | - | - | - | - |
| 2026-12-11 | 2026-12-12 | 8.1 → 8 | ↓ -1.2% | -0.7% | SHFE_HC:-0.8% | ✘ | -0.9% | ✘ | - |
| 2026-12-12 | 2026-12-14 | 8 → 8 | → +0.0% | +0.0% | SHFE_HC:+0.0% | - | - | - | - |
| 2026-12-14 | 2026-12-16 | 8 → 8 | → +0.0% | -1.7% | SHFE_HC:-1.4% | - | - | - | - |

## Bình Honda

- Theo dõi: `LME_PB_3M` · 9 ngày có giá · ▓▓▓▓▓▓░░░░░░░░░░░░░░░░░░░ 6/25 lần đổi giá (chưa đủ dữ liệu)
- Cùng chiều thế giới khi vựa đổi giá (từ lần báo giá trước): 3/6 (50%)
- Cùng chiều trong 14 ngày trước khi vựa đổi giá: 2/6 (33%)
- Theo từng nguồn: LME_PB_3M 3/6 (50%)
- Độ trễ (ngày): trung vị 1.5, từ 1 đến 2
- Quy tắc ±2% đoán đúng: 3/8 (38%) · mốc "giá không đổi": 2/8 (25%)
- Giá vựa / giá thế giới (VND): 45% (lệch ±1%, n=9)

| Từ | Đến | Giá vựa | Đổi | Thế giới | Đối chiếu | Khớp | TG 14 ngày | Khớp 14n | Trễ |
|---|---|---|---|---|---|---|---|---|---|
| 2026-11-11 | 2026-11-26 | 22.5 → 22.2 | ↓ -1.3% | -2.1% | - | ✔ | -2.1% | ✔ | 2 |
| 2026-11-26 | 2026-11-27 | 22.2 → 22 | ↓ -0.9% | +2.3% | - | ✘ | +0.0% | ✘ | - |
| 2026-11-27 | 2026-11-30 | 22 → 21.7 | ↓ -1.4% | +0.2% | - | ✘ | -0.3% | ✘ | - |
| 2026-11-30 | 2026-12-03 | 21.7 → 22 | ↑ +1.4% | +1.6% | - | ✔ | +2.5% | ✔ | 1 |
| 2026-12-03 | 2026-12-10 | 22 → 22 | → +0.0% | -0.1% | - | - | - | - | - |
| 2026-12-10 | 2026-12-11 | 22 → 21.7 | ↓ -1.4% | +1.3% | - | ✘ | +3.0% | ✘ | - |
| 2026-12-11 | 2026-12-12 | 21.7 → 21.5 | ↓ -0.9% | -1.1% | - | ✔ | +1.7% | ✘ | - |
| 2026-12-12 | 2026-12-14 | 21.5 → 21.5 | → +0.0% | +0.0% | - | - | - | - | - |

## Bình tải

- Theo dõi: `LME_PB_3M` · 9 ngày có giá · ▓▓▓▓▓▓░░░░░░░░░░░░░░░░░░░ 6/25 lần đổi giá (chưa đủ dữ liệu)
- Cùng chiều thế giới khi vựa đổi giá (từ lần báo giá trước): 3/6 (50%)
- Cùng chiều trong 14 ngày trước khi vựa đổi giá: 2/6 (33%)
- Theo từng nguồn: LME_PB_3M 3/6 (50%)
- Độ trễ (ngày): trung vị 1.5, từ 1 đến 2
- Quy tắc ±2% đoán đúng: 3/8 (38%) · mốc "giá không đổi": 2/8 (25%)
- Giá vựa / giá thế giới (VND): 43% (lệch ±1%, n=9)

| Từ | Đến | Giá vựa | Đổi | Thế giới | Đối chiếu | Khớp | TG 14 ngày | Khớp 14n | Trễ |
|---|---|---|---|---|---|---|---|---|---|
| 2026-11-11 | 2026-11-26 | 21.5 → 21.2 | ↓ -1.4% | -2.1% | - | ✔ | -2.1% | ✔ | 2 |
| 2026-11-26 | 2026-11-27 | 21.2 → 21 | ↓ -0.9% | +2.3% | - | ✘ | +0.0% | ✘ | - |
| 2026-11-27 | 2026-11-30 | 21 → 20.7 | ↓ -1.4% | +0.2% | - | ✘ | -0.3% | ✘ | - |
| 2026-11-30 | 2026-12-03 | 20.7 → 21 | ↑ +1.4% | +1.6% | - | ✔ | +2.5% | ✔ | 1 |
| 2026-12-03 | 2026-12-10 | 21 → 21 | → +0.0% | -0.1% | - | - | - | - | - |
| 2026-12-10 | 2026-12-11 | 21 → 20.7 | ↓ -1.4% | +1.3% | - | ✘ | +3.0% | ✘ | - |
| 2026-12-11 | 2026-12-12 | 20.7 → 20.5 | ↓ -1.0% | -1.1% | - | ✔ | +1.7% | ✘ | - |
| 2026-12-12 | 2026-12-14 | 20.5 → 20.5 | → +0.0% | +0.0% | - | - | - | - | - |

## Nhớt

- Theo dõi: `BRENT_FRED` · 8 ngày có giá · ▓▓▓▓▓░░░░░░░░░░░░░░░░░░░░ 5/25 lần đổi giá (chưa đủ dữ liệu)
- Cùng chiều thế giới khi vựa đổi giá (từ lần báo giá trước): 2/5 (40%)
- Cùng chiều trong 14 ngày trước khi vựa đổi giá: 5/5 (100%)
- Theo từng nguồn: BRENT_FRED 2/5 (40%)
- Độ trễ (ngày): trung vị 12, từ 4 đến 14
- Quy tắc ±2% đoán đúng: 2/7 (29%) · mốc "giá không đổi": 2/7 (29%)
- Giá vựa / giá thế giới (VND): 73% (lệch ±8%, n=8)

| Từ | Đến | Giá vựa | Đổi | Thế giới | Đối chiếu | Khớp | TG 14 ngày | Khớp 14n | Trễ |
|---|---|---|---|---|---|---|---|---|---|
| 2026-10-30 | 2026-11-30 | 10.5 → 11.5 | ↑ +9.5% | -13.3% | - | ✘ | +5.5% | ✔ | 4 |
| 2026-11-30 | 2026-12-01 | 11.5 → 11.7 | ↑ +1.7% | -0.8% | - | ✘ | +7.0% | ✔ | 12 |
| 2026-12-01 | 2026-12-09 | 11.7 → 12 | ↑ +2.6% | +3.0% | - | ✔ | +11.4% | ✔ | 14 |
| 2026-12-09 | 2026-12-10 | 12 → 12 | → +0.0% | -5.9% | - | - | - | - | - |
| 2026-12-10 | 2026-12-11 | 12 → 12 | → +0.0% | -4.9% | - | - | - | - | - |
| 2026-12-11 | 2026-12-12 | 12 → 11.5 | ↓ -4.2% | -6.9% | - | ✔ | -14.8% | ✔ | 8 |
| 2026-12-12 | 2026-12-17 | 11.5 → 11.2 | ↓ -2.6% | +2.4% | - | ✘ | -15.5% | ✔ | 13 |
