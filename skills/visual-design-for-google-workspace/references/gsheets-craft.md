# Google Sheets 表格美編與儀表板設計工藝規範（`gsheets`）

將原始試算表升級為具備**視覺呼吸感、頂部 KPI 指標卡片、動態公式、條件格式狀態標籤與原生配色圖表**的專業數據表格與管理儀表板。

---

## 1. 分頁架構分離原則（Dashboard / Data / Calc）

設計儀表板或中大型數據表時，嚴格分離展示層與資料層，並以分頁顏色（`tabColorStyle`）標示角色：

| 分頁名稱建議 | 分頁色 | 職責 | 視覺策略 |
| :--- | :--- | :--- | :--- |
| **`Dashboard`（儀表板）** | 主題藍 `#1A73E8` | 決策者／教師一眼掌握重點 | **隱藏格線（`hideGridlines: true`）**、頂部標題列、KPI 卡片列、2–3 張原生圖表、精選摘要表 |
| **`Data`（原始資料表）** | 沉穩灰 `#5F6368` | 原始紀錄、輸入與匯入 | 凍結表頭（`freeze --rows 1`）、自動欄寬加留白、斑馬紋、資料驗證下拉選單、篩選檢視 |
| **`Calc`（彙總計算頁，選用）** | 淺綠 `#34A853` | 中繼樞紐與圖表來源範圍 | 純淨結構化公式（`SUMIFS` / `COUNTIFS` / `QUERY`），供 Dashboard 圖表與 KPI 參照 |

---

## 2. 儀表板畫布排版藍圖（Dashboard Grid Architecture）

在 `Dashboard` 分頁中，將欄寬設計為均勻網格（搭配左右留白緩衝欄 `Col A` 寬 `24px`，卡片間隙欄寬 `16px`），並透過 `gsheets mutate raw-batch` 一次套用：

1. **Row 1（緩衝）**：高度 `16px`，淺灰畫布背景 `#F8F9FA`。
2. **Row 2–3（頂部標題列）**：合併寬幅標題區，深炭黑 `#202124` 或純白底搭底部 `2px` 主題強調線，主標 `18pt` Bold ＋ 副標／更新時間 `10pt` Muted。
3. **Row 5–8（KPI 卡片列，3–4 張並排）**：
   - 每張卡片佔 2–3 欄寬、純白底 `#FFFFFF`、細淺灰外框 `#E0E2E5`，**頂部加上 `3px` 實心強調色粗邊框**（如 Google 四色分別對應四項指標）。
   - 卡片內 3 列結構：指標名稱（`10pt` `#5F6368`）→ 核心大數值（`24pt` Bold `#202124`，綁定動態公式如 `=AVERAGE(Data!D2:D100)`，絕不寫死靜態數字）→ 趨勢副標或 `=SPARKLINE(...)` 迷你走勢圖。
4. **Row 10–24（視覺圖表區）**：
   - 透過 `gsheets mutate add-chart` 插入 2 張並排原生圖表（如長條圖 `COLUMN` / `BAR` 配趨勢折線圖 `LINE` 或圓餅圖 `PIE`），明確指定與 Design Tokens 一致的 `--colors "#4285F4,#34A853,#FBBC04,#EA4335"`。
5. **Row 26+（精選明細／異常追蹤表）**：
   - 搭配 `conditional-format` 標示狀態標籤（如「已達標」綠底深綠字 `#E6F4EA`/`#137333`、「待加強」紅底深紅字 `#FCE8E6`/`#C5221F`、「進行中」黃底深橘字 `#FEF7E0`/`#B06000`）。

---

## 3. 表格預設對齊與排版美學（Data Table Standards）

- **預設雙向置中（Horizontal `CENTER` + Vertical `MIDDLE`）**：
  - 所有表頭、序號、類別、日期、狀態標籤欄，皆設定 `horizontalAlignment: "CENTER"` 與 `verticalAlignment: "MIDDLE"`。
  - **數值／金額／百分比欄**：維持 `verticalAlignment: "MIDDLE"`，水平對齊採 `RIGHT` 並套用明確數字格式（`#,##0`、`0.0%`、`$#,##0`），確保位數上下對齊好判讀。
- **舒適列高與欄寬留白**：
  - 表頭列高 `36–40px`，資料列高 `28–32px`（絕不使用預設擠壓的 `21px`）。
  - 執行 `autosize` 後，對文字欄額外加上 `20–32px` 緩衝寬度避免貼邊。
- **格線與邊框克制**：
  - 資料表僅使用極淡水平細線（`#E8EAED`），去除厚重黑色網格線；表頭底部使用 `1.5px` 深色底線區隔。
  - 凍結表頭與關鍵識別欄：`gsheets mutate freeze SPREADSHEET_ID --sheet-id 0 --rows 1 --cols 1`。

---

## 4. `gsheets` 實戰防呆與視覺 QA

- **批次寫入欄位名稱**：使用 `gsheets mutate batch` 時，JSON 欄位必須是 **`"data"`**（二維陣列 `[[...]]`），不可寫成 `"values"`。
- **隱藏格線與進階樣式**：使用 `gsheets mutate raw-batch SPREADSHEET_ID -f raw_requests.json` 直接傳送標準 Google Sheets API `updateSheetProperties`（`hideGridlines: true`）、`repeatCell`（`verticalAlignment: "MIDDLE"` + `padding`）與 `updateDimensionProperties`（精準列高／欄寬）。
- **公式零錯誤稽核**：寫完公式後，讀取關鍵範圍檢查是否有 `#REF!`、`#DIV/0!`、`#VALUE!`、`#NAME?` 或 `#N/A`（可用 `gsheets readonly inspect-cell` 診斷）。
- **視覺 QA 匯出驗收**：
  ```bash
  gsheets readonly export SPREADSHEET_ID /tmp/workspace_visual_assets/qa_sheet_p1.png --format png --page 1
  gsheets readonly export-chart SPREADSHEET_ID --chart-id <CHART_ID> --output /tmp/workspace_visual_assets/qa_chart.png
  ```
  以 `read_file` 檢查 KPI 卡片對齊、圖表標題與座標軸是否重疊截斷、條件格式色彩對比與欄位留白。
