# Google Docs 出版級文件美編與排版工藝規範（`gdocs` v2.3）

將傳統「純文字流水帳」的 Google Doc 升級為具備**雜誌／白皮書級別視覺層次、呼吸留白、資訊卡片、雙向置中表格與 Nano Banana 視覺插圖**的專業文件。

> **核心原則：一律以 `gdocs mutate batch` 作為出版級文件的主要建構工作流**，透過 JSON 一次精準控制 `set-default-style`、`heading`（含間距）、`rich-text`、`insert-table`（含欄寬／填色／對齊）、`insert-image-from-file`（含寬度）與 `raw`（Google Docs API 原生請求）。

---

## 1. 版面模式與開屏格式適配（Paginated vs. Pageless & Opening Format Fit）

| 使用情境 | 建檔指令參數 | 視覺設計與開屏適配策略 |
| :--- | :--- | :--- |
| **列印講義、正式企劃書、研究白皮書（敘事出版型）** | `gdocs mutate create --title "..." --pageless=false` | 維持標準 A4 頁界（有效內容寬度約 `468 pt`）；頂部配置 **`4:1` Nano Banana 橫幅 Banner（寬 `468 pt`）＋ 首屏 2 句話高階摘要 Callout**；重要章節前用 `page-break`，標題必加 `keepWithNext: true`。 |
| **SOP 檢核單、指令速查表、會議紀錄（高頻工具型）** | `--pageless=false`（列印單）或預設 `--pageless`（線上速查） | **Hero When Earned 原則：省去頂部裝飾大圖**，首屏直接以精煉標題區＋詮釋資料表／首屏速查表直入工作核心，確保打開第一眼即可查閱。 |
| **線上共編手冊、多章節數位知識庫、寬版數據文件** | `gdocs mutate create --title "..."`（預設 `--pageless`） | `page-break` 在無頁模式下無效；改以多分頁（`create-tab`）切分章節，寬版證據比較表（可達 `750 pt`）與橫幅可完整展開不折斷。 |

### 為何避免直接依賴 `import-md` 產出出版級文件（Known Pitfalls）
1. **未標語言的程式碼區塊**：Fenced code block 若無語言標籤，會渲染出突兀的灰色 **`None`** 標籤框。
2. **GitHub Alert 風格失控**：`> [!IMPORTANT]` 等區塊會轉成預設紫色或降級為純文字，破壞專案主色票。
3. **分隔線（`---`）易孤立換頁**：常在頁首或頁尾殘留一條無意義橫線。
4. **`auto-fit-tables` 低估 CJK 字寬**：全形繁體中文字寬約為英文字元 2 倍，`auto-fit-tables` 易把中文欄壓得過窄造成頻繁折行。建表請於 `insert-table` 直接指定 `table_col_widths`（並留意 `gdocs mutate batch` 預設 `--auto-fit-tables=true`，若寬度被覆蓋請明確加上 `--auto-fit-tables=false`），或匯出 PDF 檢視後以 `gdocs mutate style-table-columns DOC_ID --table 1 --col-widths 110,190,168` 修正。

---

## 2. 文件級命名樣式（Named Styles）與中文行距先定調

建立文件後，第一時間透過 `gdocs mutate format-named-styles` 統一全篇字體、色票與層級（色票須採 `design-system.md` 驗證過的 WCAG AA 文字強調色，如 `#1967D2`）：

```bash
# 範例：Google 教育風格（Noto Sans TC，全數通過 WCAG AA >= 4.5:1）
gdocs mutate format-named-styles DOC_ID --style-type TITLE       --font-family "Noto Sans TC" --font-size 26 --text-color "#202124" --weight 700
gdocs mutate format-named-styles DOC_ID --style-type SUBTITLE    --font-family "Noto Sans TC" --font-size 13 --text-color "#5F6368" --weight 400
gdocs mutate format-named-styles DOC_ID --style-type HEADING_1   --font-family "Noto Sans TC" --font-size 18 --text-color "#1967D2" --weight 700
gdocs mutate format-named-styles DOC_ID --style-type HEADING_2   --font-family "Noto Sans TC" --font-size 14 --text-color "#202124" --weight 700
gdocs mutate format-named-styles DOC_ID --style-type HEADING_3   --font-family "Noto Sans TC" --font-size 12 --text-color "#3C4043" --weight 700
gdocs mutate format-named-styles DOC_ID --style-type NORMAL_TEXT --font-family "Noto Sans TC" --font-size 11 --text-color "#202124" --weight 400
```

- **繁體中文黃金行距（`135–145`）**：Google Docs API 的 `line_spacing` 以百分比表示（`100`＝單行間距）。繁體中文段落請於 `mutate batch` 開頭以 `set-default-style` 設為 **`"line_spacing": 140`**（`135–145` 區間），搭配 `"space_below": 8`，大幅提升閱讀呼吸感。
- **獨立 `format-paragraph` 降級陷阱**：單獨呼叫 `gdocs mutate format-paragraph` 時，`--level` 預設為 **`"normal"`**！若僅想調段前／段後距而未傳 `--level 1`，會把 H1 靜默降級回普通正文！**一律優先在 `mutate batch` 的 `"heading"` op 內直接寫 `"space_above": 18, "space_below": 6`**；若非得獨立呼叫 `format-paragraph`，務必明確帶上 `--level`。

---

## 3. 四大文件視覺美編元件與可直接套用的 `raw` JSON 配方

### 元件 A｜Nano Banana 頂部橫幅 Banner 與去背插圖嵌入
- **獨立 CLI 正確語法（位置參數，非 `--file`！）**：
  ```bash
  gdocs mutate insert-image-from-file DOC_ID /tmp/workspace_visual_assets/banner.jpg --index 1
  gdocs mutate insert-image-from-file DOC_ID /tmp/workspace_visual_assets/diagram.png --after "系統架構" --alt-title "架構圖" --alt-description "三階段流程架構"
  ```
- **精準控制顯示寬度（`mutate batch`）**：獨立 CLI 無法直接指定寬度；若要讓橫幅貼齊 A4 內容寬（`468 pt`）或控制插圖寬度（如 `260 pt`），請改用 `mutate batch` 內的 `insert-image-from-file`（支援 `image_width`）：
  ```json
  {"op": "insert-image-from-file", "start": 1, "image_path": "/tmp/workspace_visual_assets/banner.jpg", "image_width": 468}
  ```
- **格式與 5 張以上圖片上傳防呆**：Google Docs 僅接受 **PNG / JPEG**（不可傳 WebP／SVG）。單次批次塞入超過 4–5 張圖片易因 Drive 暫存 URI 過期或逾時失敗，請拆成每批 `<= 4` 張或循序插入。
- **安全換圖不裁切**：替換既有圖片時，一律用 **`gdocs mutate replace-image-safe DOC_ID ./new.png --image-id <OBJECT_ID>`**（刪除並於原索引重建，避免新舊長寬比不同時被強制裁切）。

### 元件 B｜Callout 重點資訊盒（1×1 表格 ＋ `raw` 左色條邊框與內距）
Google Docs 原生不支援精美左線 Callout。先用 `insert-table` 建立 1×1 表格，以 `gdocs readonly structure DOC_ID --json` 取得該表格的 `tableStartLocation.index`（例如 `120`），再於 `mutate batch` 用 `"op": "raw"` 套用 `3.5 pt` 實心左框、`0 pt` 透明三邊、語意淡底與內距：

```json
[
  {
    "op": "raw",
    "raw_request": {
      "updateTableCellStyle": {
        "tableStartLocation": {"index": 120},
        "tableCellStyle": {
          "backgroundColor": {"color": {"rgbColor": {"red": 0.910, "green": 0.941, "blue": 0.996}}},
          "borderLeft": {
            "color": {"color": {"rgbColor": {"red": 0.098, "green": 0.404, "blue": 0.824}}},
            "width": {"magnitude": 3.5, "unit": "PT"},
            "dashStyle": "SOLID"
          },
          "borderTop":    {"color": {"color": {"rgbColor": {"red": 1, "green": 1, "blue": 1}}}, "width": {"magnitude": 0, "unit": "PT"}, "dashStyle": "SOLID"},
          "borderRight":  {"color": {"color": {"rgbColor": {"red": 1, "green": 1, "blue": 1}}}, "width": {"magnitude": 0, "unit": "PT"}, "dashStyle": "SOLID"},
          "borderBottom": {"color": {"color": {"rgbColor": {"red": 1, "green": 1, "blue": 1}}}, "width": {"magnitude": 0, "unit": "PT"}, "dashStyle": "SOLID"},
          "paddingTop":    {"magnitude": 10, "unit": "PT"},
          "paddingBottom": {"magnitude": 10, "unit": "PT"},
          "paddingLeft":   {"magnitude": 14, "unit": "PT"},
          "paddingRight":  {"magnitude": 14, "unit": "PT"}
        },
        "fields": "backgroundColor,borderLeft,borderTop,borderRight,borderBottom,paddingTop,paddingBottom,paddingLeft,paddingRight"
      }
    }
  }
]
```

### 元件 C｜雙向置中與斑馬紋數據表格
1. **新建表格首選 `insert-table` 一次定型（必帶 `--auto-fit-tables=false`）**：直接帶入 `table_header_bg_color`、`table_header_text_color`、`table_header_bold: true`、`table_cell_colors`（**二維陣列 `[][]string`**，斑馬紋 `#FFFFFF`／`#F8F9FA`）、`table_cell_alignments`（**二維陣列 `[][]string`**，預設 `"CENTER"`，僅長段敘述欄改 `"START"`；不可傳一維陣列否則會報型別錯誤）、`table_col_widths`（總和約 `468 pt` 供 A4 分頁版）與 `table_border_color: "#DADCE0"`, `table_border_width: 0.5`。
   > **`heading` 型別提醒**：在 `mutate batch` 中，`{"op": "heading", "level": "1", ...}` 的 `"level"` **必須是字串**（`"1"`–`"6"`，不可填數字 `1`）；且 `"title"` 會被回退為 `HEADING_1`，主標題若需真正的 `TITLE` 樣式，請以 `raw` `updateParagraphStyle` 設定 `"namedStyleType": "TITLE"`。
2. **`style-table` 兩大防呆陷阱**（調整既有表格時必看）：
   - `style-table` **只能設定儲存格背景色（`bg_color`）**，無法改文字顏色、粗體或對齊。
   - **`row_span`（`--row-span`）預設為 `0`（代表「從該列一路塗到表格最後一列」）**！為表頭列或單一斑馬紋列上色時，**永遠必須明確傳入 `"row_span": 1`**（或 `--row-span 1`），否則整張表都會被塗成表頭色！
3. **全表垂直置中（`contentAlignment: "MIDDLE"`）`raw` 配方**：
   ```json
   [
     {
       "op": "raw",
       "raw_request": {
         "updateTableCellStyle": {
           "tableRange": {
             "tableCellLocation": {
               "tableStartLocation": {"index": 240},
               "rowIndex": 0,
               "columnIndex": 0
             },
             "rowSpan": 5,
             "columnSpan": 4
           },
           "tableCellStyle": {"contentAlignment": "MIDDLE"},
           "fields": "contentAlignment"
         }
       }
     }
   ]
   ```

> **多 Tab 提醒**：若在多 Tab 文件執行下方任何 `raw_request`（`updateTableCellStyle` 或 `updateParagraphStyle`），請在 `tableStartLocation` 或 `range` 內一併帶入 `"tabId": "<TAB_ID>"`；此外 `updateTableCellStyle` 若要套用整張表，也可直接使用 `tableStartLocation` 而不必手動填寫 `rowSpan`／`columnSpan`。

### 元件 D｜標題防孤行保護（`keepWithNext: true`）與文件頁尾
- **防止標題孤懸頁尾**（A4 分頁版必加）：先以 `gdocs readonly structure DOC_ID --json` 取得各標題段落的 `startIndex`／`endIndex`，於 `mutate batch` 以 `raw` 一次套用：
  ```json
  {
    "op": "raw",
    "raw_request": {
      "updateParagraphStyle": {
        "range": {"startIndex": 45, "endIndex": 62},
        "paragraphStyle": {"keepWithNext": true, "keepLinesTogether": true},
        "fields": "keepWithNext,keepLinesTogether"
      }
    }
  }
  ```
- **出版級置中淡灰頁尾**：於文件結尾加入一筆置中靜音註腳，呈現版本、日期與來源：
  ```json
  {"op": "append", "text": "版本 v1.0  •  最後更新：2026-12-20  •  內部教學文件", "alignment": "CENTER", "font_size": 9, "text_color": "#5F6368"}
  ```

---

## 4. `gdocs` 操作紀律、多 Tab 與實戰防呆

1. **`numbered-list` 編號重置解法**：於 `mutate batch` 連續呼叫多筆 `numbered-list` 時，Google Docs 常每項都從 `1.` 重新編號。若需連續步驟編號，請改用 `rich-text` 手動加粗步驟前綴（搭配明確的 `"bold": false` 重置）：
   ```json
   {"op": "rich-text", "runs": [{"text": "步驟 1｜", "bold": true, "text_color": "#1967D2"}, {"text": "確認目標受眾與設計系統色票。", "bold": false, "text_color": "#202124"}]}
   ```
2. **`rich-text` 務必顯式重置 `"bold": false` / `"italic": false`**：前一個 run 開啟粗體或斜體時，後續普通文字 run 必須顯式寫出 `"bold": false`（與 `"italic": false`），避免樣式滲透至句尾或下一段。
3. **`format-text` 無前景色參數**：獨立指令 `gdocs mutate format-text` 僅支援 `--background-color`（螢光底色），**沒有前景色（text color）旗標**。需要改文字顏色請用 `format-named-styles`、`mutate batch` 的 `style-text`／`rich-text`（`text_color`）或 `raw` `updateTextStyle`。
4. **行內數學式改用 Unicode 符號**：Docs API 不易原生插入方程式物件，請將簡易公式改以標準 Unicode 呈現（`×`、`÷`、`≤`、`≥`、`≠`、`≈`、`±`、`→`、`²`、`³`、`√`、`π`、`Δ`、`Σ`），避免輸出醜陋的原始 `$x^2 <= 10$`。
5. **多索引批次編輯一律由下往上排序（Bottom-Up Index Batching）**：同一份 `mutate batch` 中若含多筆指定 `start`/`end` 的操作，**必須依 `start` 索引由大到小排列**（先改文件尾端、最後改開頭），確保前筆編輯絕不位移後筆索引。
6. **多 Tab 文件（`list-tabs` ＋ `--tab`）**：大型手冊（如教師手冊＋學生學習單＋評量規準）先以 `gdocs readonly list-tabs DOC_ID --json` 取得精準 `tabId`，所有讀／寫／匯出／建連結指令一律顯式傳入 `--tab <TAB_ID>`。
7. **保護既有協作留言與建議模式**：編輯既有文件前，先執行 `gdocs readonly list-comments DOC_ID --open-only` 與 `gdocs readonly suggestions DOC_ID`（並以 `gdocs readonly structure DOC_ID --json` 盤點結構）；若存在未解決留言或建議，**嚴禁使用 `--replace-all` 或整份覆寫**，須先詢問使用者並優先建議「新增 Tab」或「`mutate sed`／局部區段更新」。若留存過暫存留言備份，完工確認無誤後務必清理暫存備份檔。
8. **交付連結一律使用 `readonly get-url`**：嚴禁手拼 `?tab=` 或 `#heading=` 錨點，務必透過 `gdocs readonly get-url DOC_ID [--tab TAB_ID]` 取得經 API 驗證的可點擊 URL。

---

## 5. 視覺 QA 匯出驗證

```bash
gdocs readonly export DOC_ID -o /tmp/workspace_visual_assets/qa_doc.pdf --format pdf
pdftoppm -png -r 150 /tmp/workspace_visual_assets/qa_doc.pdf /tmp/workspace_visual_assets/doc_qa
# 若無 pdftoppm，可改用原生單頁 PNG 匯出（逐頁確認 --page 1, 2...）：
# gdocs readonly export DOC_ID -o /tmp/workspace_visual_assets/doc_p1.png --format png --page 1
```

以 `read_file` 逐頁檢查：無孤行標題、無表頭色誤塗全表、表格欄寬未擠壓中文折行、表格雙向置中、Callout 左線與內距整齊、Banner 與插圖清晰無裁切、頁尾置中且字級收斂。
