# Google Slides 精裝簡報美編工藝規範（`gslides`）

畫布標準尺寸：**`720 × 405 pt`（16:9）**。
**寬版安全規範**：左右邊距 **`40 pt`**（有效寬度 **`640 pt`**），上下邊距 **`30–36 pt`**。

---

## 1. 寬版極簡字數上限（Keynote Concision）

- 單頁主標題：1 行完成（`<= 20` 中文字，`24–28 pt` Bold）。
- 列表每項說明：**單行精煉短句（`<= 24` 字）**，禁止出現 3 行以上的段落牆。
- 三欄／四欄卡片：每欄小標限 1 行（`<= 10` 字），內文限 **2 行短句**。
- 比較表儲存格：每格 **`6–12` 字**，詳細口語講稿一律寫入 `set-notes`。

---

## 2. 六大高質感非樣板版型座標

1. **滿版主視覺封面**：16:9 生成底圖（`0, 0, 720, 405`，左側 60% 純淨 Copy Pocket）→ 左上 Logo（高 `28–30 pt`）＋ 主標題（`x: 44, y: 106, w: 428`, `42 pt`）＋ 單行副標（`15 pt`）＋ 四色細線（`y: 292, h: 4`）→ 右下 3D 去背主體（`x: 446, y: 148, w: 256`）。
2. **640 pt 寬版三列式**：每列高度 `60 pt`，左色條（`w: 5, h: 44`）或 `28×28 pt` SVG 圖示 ＋ 左欄粗體關鍵詞（`w: 208`）＋ 右欄單行結論（`w: 404`），列間以 `1 pt` `#E0E2E5` 細線分隔。
3. **抽象概念橫向流程圖**：
   - 3 節點：`x = 40, 268, 496`（寬 `184 pt`，間距 `44 pt`），`ROUND_RECTANGLE`（白底＋`1.5 pt` 語意框）＋ 頂部 `28×28 pt` SVG 圖示徽章 ＋ `add-line`（`STRAIGHT`, `end_arrow: "FILL_ARROW"`, `line_weight: 2.0`）。
   - 4 節點：`x = 40, 206, 372, 538`（寬 `142 pt`，間距 `24 pt`）。
   - 5 節點（如五大 Slash 指令）：`x = 40, 171, 302, 433, 564`（寬 `116 pt`，間距 `15 pt`）。
4. **雙向置中原生表格（Mandatory Default）**：
   - 位置：`x: 40, y: 96, width: 640, height: 242`（最多 4 欄 × 4–6 列）。
   - 批次中每格套用 `style-table-cell`（`alignment: "center"`），並透過 raw API `updateTableCellProperties` 將整個表格設為 `contentAlignment: "MIDDLE"`：
     ```json
     {
       "updateTableCellProperties": {
         "objectId": "<TABLE_ID>",
         "tableRange": {"location": {"rowIndex": 0, "columnIndex": 0}, "rowSpan": 5, "columnSpan": 3},
         "tableCellProperties": {"contentAlignment": "MIDDLE"},
         "fields": "contentAlignment"
       }
     }
     ```
5. **左文右圖去背舞台頁**：右側 `#F1F3F4` 舞台色塊（`x: 416, y: 0, w: 304, h: 405`），左側 `40–400 pt` 放 4 項單行重點（搭圓點或 SVG 小圖示），右側舞台置中放 3D 去背 PNG 或實機截圖。
6. **深炭黑轉場／結尾頁**：`#202124` 質感底圖（僅右下角微光幾何）＋ 右上角純透明 Logo ＋ 三欄無外框焦點區（頂部 `4 pt` 實心色條、雙行粗體小標、2 行短句）。

---

## 3. `gslides` 實戰防呆與 QA 管線

- **嚴禁 `move-element` 與 `resize-element`**：CLI 調整既有圖片或文字框會重設 `scaleX`/`scaleY`（導致圖片縮成極小點或文字框拉寬重疊）；若需調整座標或尺寸，一律 `delete-element` 後以正確 `(x, y, width, height)` 重建。
- **循序上傳圖片＋斷點續傳**：大量 `insert-image-from-file` 必須單執行緒循序呼叫（間隔 `2–2.5s`），遇 Drive API `403 rateLimitExceeded` 自動退避 `20s+` 重試，超過 15 張圖片時務必用佇列腳本搭配 `done.json` 記錄進度。
- **沙盒相容全頁視覺 QA**：
  ```bash
  gslides readonly export <PRES_ID> /tmp/workspace_visual_assets/qa_slides.pdf --format pdf
  pdftoppm -png -r 150 /tmp/workspace_visual_assets/qa_slides.pdf /tmp/workspace_visual_assets/slide_qa
  ```
  使用 `read_file` 逐頁檢查折行、孤字、去背邊緣與表格雙向置中。
