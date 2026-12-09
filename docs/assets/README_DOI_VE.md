# Gói asset Stardew Valley cho đội vẽ lại ảnh có chữ (AowVN)

Nguồn: bản PC 1.6.15 (GOG), giải mã từ `Content/*.xnb` ngày 09/12/2026.
**Tài sản có bản quyền của ConcernedApe.** Chỉ dùng cho dự án việt hóa AowVN theo thỏa thuận. Không đăng lại, không chia sẻ ra ngoài.

## Các file
| File | Nội dung |
|---|---|
| `goi_1_anh_can_ve.zip` (~55 MB) | Việc chính: ảnh cần vẽ (nhóm A, B, C), ảnh 11 ngôn ngữ khác của game để tham khảo, vùng chữ (ảnh cắt phóng 4x + ảnh khoanh đỏ), danh mục |
| `goi_2_toan_bo_png.zip` | Toàn bộ 1.044 PNG, giữ nguyên cây thư mục `Content/` của game |
| `danh_muc_anh.csv` / `.json` | Mỗi PNG 1 dòng: đường dẫn PNG, file XNB gốc, loại, rộng, cao, nhóm, ghi chú |
| `vung_chu_can_dich.csv` | Mỗi vùng chữ 1 dòng: tọa độ, ảnh cắt, chữ EN đọc được, gợi ý tiếng Việt, cột bản dịch chốt |

## Các nhóm (cột `nhom`)
| Nhóm | Số ảnh | Nghĩa |
|---|---|---|
| A_co_chu_ve_lai | 37 | Chắc chắn có chữ: chính game có bản riêng cho từng ngôn ngữ (Cursors, TitleButtons, Billboard, JunimoNote, bảng hiệu thị trấn, Festivals...). **Vẽ lại.** |
| B_font | 5 | Font: `Fonts/SpriteFont1`, `SmallFont`, `tinyFont` (kèm `.font.json` là bảng tọa độ glyph) và `LooseSprites/font_bold`, `font_colored` (font chữ to của tiêu đề). Cần thêm chữ có dấu tiếng Việt. |
| C_co_chu_can_xem | 15 | Soát tự động thấy có chữ (Junimo Kart, logo, LanguageButtons, Joja...). Đội vẽ quyết định có vẽ không. |
| C_nghi_co_chu | 11 | Nghi có chữ, nhỏ hoặc mờ. Cần người xem. |
| D_khong_chu | 637 | Không có chữ. Không cần đụng. |
| X_... | 339 | Bản ngôn ngữ khác hoặc font CJK. Chỉ để tham khảo, không vẽ. |

Mẹo: muốn biết chỗ nào có chữ trong một ảnh nhóm A, mở `vung_chu/preview/<ảnh>.png` (vùng khoanh đỏ). Đem so với bản `tham_khao_ban_ngon_ngu_khac/...de-DE.png` để xem nước khác vẽ lại thế nào.
Vùng khoanh đỏ được dò tự động bằng cách so ảnh EN với 11 bản ngôn ngữ, nên đôi khi khoanh rộng hoặc dính vài sprite không có chữ. Coi đó là gợi ý.

## Quy trình
1. Đội vẽ phân tích ảnh, có thể sửa hoặc bổ sung cột `text_en` trong `vung_chu_can_dich.csv`.
2. AowVN điền cột `vi_chot` (bản dịch chốt), đổi `trang_thai` thành `da_chot`. Cột `goi_y_vi` chỉ là gợi ý ghép tự động từ bản dịch, **không phải bản chốt**.
3. Đội vẽ chỉ vẽ những vùng đã `da_chot`.

## Quy tắc trả ảnh (bắt buộc, để ghép lại bằng công cụ build)
- **Giữ nguyên tên file và đường dẫn thư mục**, ví dụ `LooseSprites/Cursors.png`. Trả về theo đúng cây thư mục đó, chỉ gồm các file đã sửa.
- **Giữ nguyên kích thước ảnh (rộng × cao)**, đúng như cột `rong`, `cao`. Không cắt, không nới canvas.
- **Không xê dịch sprite**: chỉ vẽ trong vùng chữ cũ. Game cắt sprite theo tọa độ cố định, lệch 1 px là vỡ hình.
- PNG 32-bit RGBA, giữ nền trong suốt, alpha thẳng (không premultiply), không nhúng color profile, không làm mịn hay khử răng cưa (pixel art, scale 1x).
- Font (nhóm B): không đổi vị trí glyph đang có. Nếu cần chỗ cho chữ có dấu, báo AowVN trước để thống nhất cách nới ảnh và cập nhật `.font.json`.
- Không đổi tên, không đổi định dạng (không trả JPG/PSD; muốn gửi kèm PSD thì để trong thư mục `_psd/` riêng).
- Gửi kèm danh sách file đã sửa (có thể dùng lại `danh_muc_anh.csv`, thêm cột `da_ve=x`).
