# Font tiếng Việt (PC + Android, 1.6.15) — 09/12/2026

## PC và Android có dùng chung font/asset không
So nội dung XNB sau giải nén (bỏ header tên reader) của 3.550 file PC 1.6.15 với APK 1.6.15.3:
- **Giống hệt 2.695 file**, gồm toàn bộ `Fonts/*` (trừ `Fonts/Chinese_round/Chinese_0`), phần lớn Strings, Dialogue, Data.
- **Khác 855 file**:
  - Ảnh (Maps 269, Characters 172, LooseSprites 139, Portraits 53…): Android độn ảnh lên kích thước lũy thừa 2 và ghi kích thước kiểu riêng (`w = độn | thật<<16`). Hình vẽ giống nhau.
  - Text: `Strings/UI*` (11 file, Android có thêm key riêng điện thoại) và 10 file `Data/*` (Buildings, Characters, FishPondData, GarbageCans, Locations, Machines, Movies, Objects, Pets, WildTrees).
- Kết luận: dùng chung một kho dịch `source/` và chung bộ sinh font. Riêng `Strings/UI` và 10 Data/* phải ghép trên file gốc của từng nền tảng. Ảnh font_bold/font_colored ghi khác header.
- MonoGame bản PC đọc được XNB nén LZ4 (cờ 0x40) và platform `a`, nên dùng LZ4 cho cả hai bản.

## Cách làm
| Font | Dùng ở đâu | Cách thêm chữ Việt |
| --- | --- | --- |
| `Fonts/SmallFont`, `Fonts/SpriteFont1` | chữ thường trong menu, mô tả, hộp thoại | `fontgen.py`: ghép dấu pixel lên chữ gốc (từ PR #1) |
| `Fonts/tinyFont` | chữ nhỏ (khử răng cưa) | `ttfmarks.py`: giữ chữ gốc của game, lấy riêng phần dấu render từ DejaVu Sans Bold rồi canh theo khung chữ |
| `LooseSprites/font_bold`, `font_colored` | SpriteText: bong bóng thoại, tiêu đề, bảng | `spritetext_font.py`: SpriteText lấy ô chữ theo `num = mã - 32`, `rect = (num*8 % W, num*8 / W * 16)`. Đổi chiều rộng ảnh 128 → 2048 (256 ô/hàng) và vẽ ô chữ Việt đúng vị trí mã Unicode (hàng 30 cho U+1EA0–1EF9). Không sửa code game. Chữ Junimo dời theo (+224 px). Ảnh 2048×512. |

Chạy: `python3 -I tools/apk_font/build_fonts.py <thân_gốc> <ra> both` (xem đầu file).

## Rủi ro
- Chưa chạy trên máy thật. Bố cục ô SpriteText đọc từ code PC 1.6.15. Bản Android là AOT nên chưa đọc được code, giả định giống PC.
- SpriteText không biết bề rộng riêng của ỉ ĩ ị, nên các chữ này cách hơi rộng.
- Chữ hoa có 2 dấu (Ấ Ầ Ẩ Ẫ Ậ Ế Ố Ộ…) bị chật trong ô 8×16. Cần người xem trong game.

## Đối chiếu quy chuẩn "Prompt việt hóa font" của sếp (09/12, vòng sửa 1)
| Tiêu chí | Kết quả |
| --- | --- |
| Đủ 134 ký tự dựng sẵn | Đạt cả 5 font (`preview_vn.py` kiểm tra tự động) |
| Giữ nguyên glyph Latin gốc, spacing, baseline | Đạt (chỉ thêm ô mới). Riêng Ư hoa của font_bold bỏ 1 cột giữa chữ U để có chỗ cho móc |
| Horn Ơ/Ư gắn vai trên bên phải, không ngang thân | Đạt sau vòng 1: SmallFont/SpriteFont1/font_bold vẽ lại horn |
| Đ/đ: gạch qua thân, nhô trái | đ đạt; Đ dùng glyph Ð gốc của game |
| Hỏi/ngã gọn | Đạt ở mức pixel 2–3 hàng |
| Dấu chồng không dính | Gần đạt; chữ hoa 2 dấu bị chật trong ô 8×16 của font_bold |
| Bám ảnh mẫu dấu | Không áp dụng: không có ảnh mẫu. Dấu lấy từ chính font game (à á â ã có sẵn) |
| Tên "[Font] VN", bảng name, xuất TTF | Không áp dụng (font bitmap XNB của game) |
| Preview đầy đủ + nhóm dễ lỗi + dòng test | Có: `preview_vn.py` |
