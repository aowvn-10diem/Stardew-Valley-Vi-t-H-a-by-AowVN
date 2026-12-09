# Báo cáo đối chiếu source/ (RC2) với game PC 1.6.15 và xuất bộ text cho đội dịch (09/12/2026)

Bộ text (XLSX/CSV + README chỉ dẫn) nằm ở thư mục dự án `/mnt/project-files/bo-text-doi-dich-1.6.15/` (không commit vì chứa văn bản gốc của game).

| Mục | Số |
| --- | --- |
| Asset đọc được từ XNB PC 1.6.15 (bằng DLL game) | 238/238 |
| Key game ↔ source/ | khớp 100%, không thiếu, không thừa |
| File `Data/*` kiểu riêng 1.6 | 49, **không có chữ hiển thị** (mọi chữ qua `[LocalizedText Strings…]`) |
| Trường kỹ thuật trong 49 file đó bị dịch nhầm | 61 (LovedTags/DislikedTags của ConcessionTastes, AnimalIds, BuildingToUpgrade, RequiredBuilding, HarvestTool, Targets, IgnoreLocations, GlowColor…) → phải trả về EN |
| File `Data/*` chuỗi thuần kỹ thuật | 7 |
| File có chữ / chuỗi gốc / dòng làm việc | 179 / 14.720 / 16.089 |
| Trạng thái dòng | LOI_KY_THUAT 12 · CHUA_DICH 8 · CAN_BIEN_TAP 439 · GIU_NGUYEN 352 · DA_DICH 15.278 (chưa duyệt người) |
| `.es-ES.json` (tham chiếu "EN" của đội trước) so với EN thật 1.6.15 | 12.735/12.735 trùng khớp |
| Thuật ngữ | 2.771 mục; 16 lệch Notion, 20 nhiều biến thể |

## Hệ quả cho build PC/APK
- Bước "ghép 49 Data/*" không cần bộ ghi XNB kiểu riêng: giữ nguyên XNB gốc của game cho 49 file này. Bản dịch hiển thị nằm hết ở `Strings/*`, `Dialogue/*` và các `Data/*` kiểu chuỗi (đã ghép được bằng `build_apk_vi.py`/`build_pc_vi.py`).
- Đề xuất: trả 61 trường kỹ thuật trong `source/Data/*` về EN để kho dịch sạch (chưa làm, chờ duyệt).
