# Trình cài việt hóa PC (.exe)

Một file `.exe` (Windows x64, không cần cài .NET) chứa riêng phần việt hóa:
- Tự tìm game: Steam (registry + `libraryfolders.vdf`, appid 413150), GOG (registry id 1453375253), Epic (manifest `*.item`), thư mục mặc định. Không thấy thì người chơi dán đường dẫn. Có thể truyền đường dẫn làm tham số.
- Kiểm phiên bản `Stardew Valley.dll` (cảnh báo nếu khác 1.6.15).
- Sao lưu file gốc vào `Content.vihoa-goc/`, ghi `vihoa-aowvn.json`; chạy lại cho phép cài lại hoặc gỡ (khôi phục file gốc, xóa file gói đã thêm).

Build (Linux cũng được, cross-compile):
```sh
python3 -I tools/build_pc_vi.py source <than_pc> out out/rep.json <font_pc>   # ra out/Content
(cd out && zip -qr ../tools/pc_patcher/payload.zip Content)
dotnet publish tools/pc_patcher -c Release -o dist
```
`payload.zip` chứa dữ liệu game đã sửa nên không đưa lên repo.
