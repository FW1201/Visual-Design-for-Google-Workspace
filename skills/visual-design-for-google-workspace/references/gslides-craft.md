# Google Slides 精裝簡報美編工藝規範（`gslides` v2.4）

畫布標準尺寸：**`720 × 405 pt`（16:9）**。
**寬版安全規範**：左右邊距 **`40 pt`**（有效寬度 **`640 pt`**），上下邊距 **`30–36 pt`**。

---

## 1. 寬版極簡字數上限與 CJK 尺寸預算（Keynote Concision & CJK Budgets）

- **單頁主標題**：1 行完成（`<= 20` 中文字，`24–28 pt` Bold）。
- **列表每項說明**：**單行精煉短句（`<= 24` 字）**，禁止出現 3 行以上的段落牆。
- **三欄／四欄卡片**：每欄小標限 1 行（`<= 10` 字），內文限 **2 行短句**。
- **比較表儲存格**：每格 **`6–12` 字**，詳細口語講稿一律寫入 **`set-notes`**（每頁內容頁必填講者備忘錄，禁止把逐字稿塞進投影片）。

### CJK 表格欄寬預算公式（防非預期折行撐爆高度）
Google Slides 表格儲存格左右內距合計約 `16 pt`，全形繁體中文字寬約 `font_size_pt × 1.05`：

```text
max_cjk_per_line ≈ floor((col_width_pt - 16) / (font_size_pt * 1.05))
```

- **驗算範例**：欄寬 `120 pt`、字級 `11 pt` → `floor((120 - 16) / 11.55) = 9` 個中文字／行。若每格寫入 13 個中文字，就會強制折成 2 行並把整張表格撐出 `y = 370 pt` 下邊界！請依公式先算字數上限或用 `updateTableColumnProperties` 調整欄寬。

### CJK 文字框與卡片高度預算
- 繁體中文（`Noto Sans TC`）實際行高約為 `font_size_pt × 1.35`（若 `line_spacing: 130` 則約 `1.45×`）。
- 每個卡片或文字框底部必須保留 **`>= 12 pt` 安全留白（bottom padding）**，不可貼底切齊文字最後一行。
- **嚴禁巢狀卡片外框（No Card-in-Card Cages）**：卡片內部以留白、淺色面塊或 `1 pt` 水平細線分層，絕不再套第二層矩形外框。
- **橫向橫幅／單行狀態列**：單行文字框或橫幅色塊一律設定 `"content_alignment": "MIDDLE"`（垂直置中），避免文字貼頂視覺失衡。

---

## 2. 六大高質感非樣板版型座標與跨頁節奏律

> **跨頁反單調節奏律（Anti-Monotony Pacing）**：嚴禁連續兩頁投影片重複完全相同的三欄卡片或純條列骨架。請於下方 6 種版型間有意識地交替編排，且凡在生成底圖上直接放置文字框，必先執行 `cutout_png.py check-region --image <plate.png> --fg "#..." --rect "x,y,w,h" --canvas "720,405"` 確認通過像素對比與最後一行防撞檢測。

1. **滿版主視覺封面（支援 Z-Sandwich 夾層景深與貼邊出血前景）**：16:9 生成底圖（`0, 0, 720, 405`，左側 60–62% 直達頁底的純淨 Copy Pocket）→ 左上 Logo（高 `28–30 pt`，依原始長寬比換算寬度）＋ 效益導向主標題（`x: 44, y: 106, w: 428`, `42 pt`）＋ 單行副標（`15 pt`）＋ 四色細線（`y: 292, h: 4`）→ 右下原生透明 3D 前景（Nano Banana 3 原生 RGBA 直出＋`clean-rgba --trim`，`x: 446, y: 148, w: 256` 或**貼齊右／下邊緣 `x + w = 720` / `y + h = 405` 出血錨定**；亦可疊加全幅 `16:9` 原生透明景深邊框［`clean-rgba` 不加 `--trim`］於 `0, 0, 720, 405` 形成 Z-Sandwich 景深，但絕不可遮擋文字筆畫辨識；若視線朝外可用 `--flip-x` 鏡像朝內）。
2. **640 pt 寬版三列式**：每列高度 `60 pt`，左色條（`w: 5, h: 44`）或 `28×28 pt` SVG 圖示 ＋ 左欄粗體關鍵詞（`w: 208`）＋ 右欄單行結論（`w: 404`），列間以 `1 pt` `#E0E2E5` 細線分隔。
3. **抽象概念橫向流程圖**：
   - 3 節點：`x = 40, 268, 496`（寬 `184 pt`，間距 `44 pt`），`ROUND_RECTANGLE`（白底＋`style-shape` 套用 `1.5 pt` 語意框）＋ 頂部 `28×28 pt` SVG 圖示徽章 ＋ `add-line`（`STRAIGHT`, `end_arrow: "FILL_ARROW"`, `line_weight: 2.0`）。
   - 4 節點：`x = 40, 206, 372, 538`（寬 `142 pt`，間距 `24 pt`）。
   - 5 節點：`x = 40, 171, 302, 433, 564`（寬 `116 pt`，間距 `15 pt`）。
4. **雙向置中原生表格（Mandatory Default）**：
   - 位置：`x: 40, y: 96, width: 640, height: 242`（最多 4 欄 × 4–6 列）。
   - 批次中每格套用 `style-table-cell`（`alignment: "center"`），並透過 **`gslides mutate raw-batch <PRES_ID> -f raw.json`**（外層必須包 `{"requests": [...]}`）同步設定**整表垂直置中（`contentAlignment: "MIDDLE"`）**與**精準欄寬（`updateTableColumnProperties`）**：
     ```json
     {
       "requests": [
         {
           "updateTableCellProperties": {
             "objectId": "<TABLE_ID>",
             "tableRange": {"location": {"rowIndex": 0, "columnIndex": 0}, "rowSpan": 5, "columnSpan": 3},
             "tableCellProperties": {"contentAlignment": "MIDDLE"},
             "fields": "contentAlignment"
           }
         },
         {
           "updateTableColumnProperties": {
             "objectId": "<TABLE_ID>",
             "columnIndices": [0],
             "tableColumnProperties": {"columnWidth": {"magnitude": 140, "unit": "PT"}},
             "fields": "columnWidth"
           }
         },
         {
           "updateTableColumnProperties": {
             "objectId": "<TABLE_ID>",
             "columnIndices": [1, 2],
             "tableColumnProperties": {"columnWidth": {"magnitude": 250, "unit": "PT"}},
             "fields": "columnWidth"
           }
         }
       ]
     }
     ```
     > **提示**：`updateTableColumnProperties` 也可直接寫在 `gslides mutate batch` 陣列內（搭配 `"op": "updateTableColumnProperties"` 與 placeholder `"TABLE_1"`），單次批次完成建表與調欄寬。
     > **表格操作鍵名與底色防呆**：建立文字框 op 為 **`add-textbox`**；`add-table` 不吃 `"data"`，須用 **`set-table-cell`**（鍵名為 **`"table"`**，非 `"element"`）寫入文字與儲存格底色（`background_color`）。**切勿在 `style-table-cell` 傳入 `background_color`**——它會塗成「文字螢光底色」而非整個儲存格填色！補改既有表格底色時，請於 `raw-batch` 使用 `updateTableCellProperties` 的 `tableCellBackgroundFill`。
5. **左文右圖去背舞台頁**：右側 `#F1F3F4` 舞台色塊（`x: 416, y: 0, w: 304, h: 405`），左側 `40–400 pt` 放 4 項單行重點（搭圓點或 SVG 小圖示），右側舞台置中放 3D 去背 PNG 或實機截圖。
6. **深炭黑轉場／結尾頁**：`#202124` 質感底圖（僅右下角微光幾何）＋ 右上角純透明 Logo ＋ 三欄無外框焦點區（頂部 `4 pt` 實心色條、深底專用文字色 `#8AB4F8`／`#81C995`／`#FDD663`、SVG 圖示加 `--badge-border`）。

---

## 3. `gslides` 實戰防呆與常見陷阱（Critical Gotchas）

1. **新簡報預設首頁佔位框（`i0` / `i1`）必須先清除**：
   - `gslides mutate create` 建立的首頁（ID 固定為 `p`）內含置中標題框 `i0` 與副標框 `i1`。於第一份 `mutate batch` 開頭先清除，避免空白虛線框殘留於封面：
     ```json
     [
       {"op": "delete-element", "element": "i0"},
       {"op": "delete-element", "element": "i1"}
     ]
     ```
2. **`add-shape` 預設無邊框且會忽略 `outline_color` / `outline_weight`**：
   - `gslides mutate batch` 的 `add-shape` 僅建立填色圖形，傳入 `outline_color` 或 `outline_weight` 會被忽略！若卡片／流程節點需要邊框，務必指定 `"id"` 並緊接一筆 **`style-shape`** 操作：
     ```json
     [
       {"op": "add-shape", "slide": "SLIDE_1", "id": "NODE_1", "shape_type": "ROUND_RECTANGLE", "x": 40, "y": 110, "width": 184, "height": 180, "background_color": "#FFFFFF"},
       {"op": "style-shape", "element": "NODE_1", "outline_color": "#4285F4", "outline_weight": 1.5}
     ]
     ```
3. **垂直 `add-line` 的 `start_arrow` 方向 Bug**：
   - 垂直線條若單獨用 `(x, y, width, height)` 搭配 `start_arrow` 容易出現箭頭反轉或偏移 Bug。請改採下列兩種可靠寫法之一：
     - **形狀錨點連接線**：設定 `start_connect`／`end_connect` 指向節點 ID，並指定 `start_site`／`end_site`（`0`＝上、`1`＝左、`2`＝下、`3`＝右；垂直向下連接即 `start_site: 2, end_site: 0`）。
     - **實體箭頭形狀**：直接用 `add-shape`（`DOWN_ARROW`、`UP_ARROW`、`RIGHT_ARROW`）搭配 `background_color`，渲染 100% 穩定。
4. **嚴禁 `move-element` 與 `resize-element`**：
   - CLI 調整既有圖片或文字框會重設 `scaleX`／`scaleY`（導致圖片縮成極小點或文字框拉寬重疊）；若需調整座標或尺寸，一律 `delete-element` 後以正確 `(x, y, width, height)` 重建。
5. **圖片長寬比鎖定（Aspect-Ratio Lock）與 `replace-image --method CENTER_INSIDE`**：
   - 插入任何本機圖片前，一律先以 `cutout_png.py inspect` 取得真實 `aspect_ratio`，並鎖定尺寸公式 **`h = round(w / ratio, 1)`**（或 `w = round(h * ratio, 1)`），嚴禁硬塞不成比例的方框造成 Logo 或 3D 圖變形。
   - 若要替換既有圖片元件，`gslides mutate replace-image` 預設為 `CENTER_CROP`（會裁切 Logo／去背主體邊緣！），**務必明確加上 `--method CENTER_INSIDE`**：
     ```bash
     gslides mutate replace-image <PRES_ID> --element <ELEM_ID> --file cutout.png --method CENTER_INSIDE
     ```
6. **循序上傳圖片＋冪等座標去重（Idempotent Coordinate Dedup）＋斷點續傳**：
   - 大量 `insert-image-from-file` 必須單執行緒循序呼叫（間隔 `2–2.5s`），遇 Drive API `403 rateLimitExceeded` 自動退避 `20s+` 重試；超過 15 張圖片時務必用佇列腳本搭配 `done.json` 記錄進度。
   - **重試前防重複疊圖**：網路逾時有時在伺服器端已成功插入，重試前先讀取 `gslides readonly list-elements <PRES_ID> <SLIDE_IDX> --json`，若目標頁在相同 `(x, y, width, height)`（容許誤差 `±2 pt`）已存在圖片元件，直接跳過不再重複插入！
7. **階段 6 調整頁序（`reorder-slide` / `updateSlidesPosition`）前移索引偏移陷阱**：
   - Google Slides API 是在「**尚未移除來源頁**」的索引上計算目標插入位置：
     - **往後移（`old_idx < target_idx`）**：必須傳入 **`target_idx + 1`**（例如把 index 2 移到最終成為 index 7，要傳 `--position 8`）。
     - **往前移（`old_idx > target_idx`）**：直接傳入 **`target_idx`**。
   - 調整完畢務必執行 `gslides readonly list-slides <PRES_ID>` 核對最終頁序。
8. **每頁內容頁強制補齊 `set-notes`**：
   - 簡報頁維持極簡短句，完整教學脈絡、口語引導與提問一律透過 `set-notes` 寫入講者備忘錄（`mutate batch` 中可連同 `add-slide` 一次寫入，CLI 會自動延後執行）。

---

## 4. 全頁視覺 QA 與單頁快速縮圖 Fallback

### 標準全頁 PDF → PNG 驗收
```bash
gslides readonly export <PRES_ID> /tmp/workspace_visual_assets/qa_slides.pdf --format pdf
pdftoppm -png -r 150 /tmp/workspace_visual_assets/qa_slides.pdf /tmp/workspace_visual_assets/slide_qa
```

### 無 `pdftoppm` 或單頁微調快速驗收 Fallback
若本機未安裝 `poppler`（無 `pdftoppm`），或僅修正單一頁面欲快速覆驗，可直接呼叫原生縮圖匯出（注意 `--slide` 傳入的是**投影片物件 ID**，例如 `p` 或 `slide_xxx`，不是 0-based 頁碼）：

```bash
gslides readonly list-slides <PRES_ID> --json
gslides readonly export-thumbnail <PRES_ID> /tmp/workspace_visual_assets/slide_check.png --slide <SLIDE_ID>
```

使用 `read_file` 逐頁檢查：無折行溢出、無孤字、卡片底留白 `>= 12 pt`、無去背色邊或黑邊、表格雙向置中、Logo 無拉伸裁切、講者備忘錄齊全。
