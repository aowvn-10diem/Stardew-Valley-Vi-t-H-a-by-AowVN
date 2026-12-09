# Xuất asset đồ họa cho đội vẽ

Repo chỉ giữ công cụ và danh mục. **Không commit ảnh game.** Gói ảnh nằm ở thư mục dự án `assets-export/`.

```bash
npm i xnb@1.3.0-a            # giải LZX + Texture2D/SpriteFont -> PNG
XNBJS=$PWD/node_modules/xnb/dist/xnb.cjs node extract.cjs <Content> <out>/png <out>/manifest_raw.jsonl
XNBJS=... node en_strings.cjs <Content>/Strings en_strings.json   # chuỗi EN gốc để ghép gợi ý VI
python3 regions.py <out>/png <work>/regions    # dò vùng chữ: so ảnh EN với bản xx-XX của game
S=<scratch> python3 build_catalog.py           # ra danh_muc_anh.csv + vung_chu_can_dich.csv
```
`build_catalog.py` đọc thêm `screen/out*.jsonl` (soát ảnh có chữ) và `screen/tx*.jsonl` (chữ EN trong vùng), do sub-agent đọc ảnh sinh ra.
