# Google Sheets 表格美編與儀表板設計工藝規範（`gsheets` v2.3）

將原始試算表升級為具備**均勻微網格呼吸感、等寬頂部 KPI 卡片、動態公式、雙色條件格式標籤、跨分頁原生配色圖表與公式零錯誤稽核**的專業數據表格與管理儀表板。

---

## 1. 分頁架構分離原則（Dashboard / Data / Calc）

嚴格分離展示層、原始資料層與計算層，並以分頁色（`tabColorStyle`）標示角色：

| 分頁名稱建議 | 分頁色 | 職責 | 視覺策略 |
| :--- | :--- | :--- | :--- |
| **`Dashboard`（儀表板）** | 主題藍 `#1967D2` | 決策者／教師一眼掌握重點 | **即時工作台開屏（禁止頂部塞高聳裝飾大圖）**、隱藏格線（`hideGridlines: true`）、均勻微網格、`1–2` 列緊湊標題區、首屏等寬動態 KPI 卡片、2 張跨分頁原生圖表、精選摘要表 |
| **`Data`（原始資料表）** | 沉穩灰 `#5F6368` | 原始紀錄、調查溯源與匯入 | 凍結表頭（`freeze --rows 1`）、**分類／狀態欄加 `data-validation` 下拉選單**；若含外部調查數據，必設 **`資料來源`、`統計日期／口徑`、`備註`** 欄位；斑馬紋與舒適列高 |
| **`Calc`（彙總計算頁）** | 森林綠 `#137333` | 中繼樞紐與圖表來源範圍 | 純淨結構化公式（`SUMIFS`／`COUNTIFS`／`QUERY`），作為 `Dashboard` KPI 與圖表的單一可信來源 |

> **環境 Locale 先行檢查**：在撰寫任何陣列常數（`{...}`）或 `=SPARKLINE(..., {"charttype","line";"color","#1967D2"})` 公式前，務必先執行 `gsheets readonly get-settings SPREADSHEET_ID --json` 確認語系（例如 `zh_TW`／`en_US` 使用逗號 `,` 分隔參數；歐陸語系會改用分號 `;`，未先查驗易觸發 `#ERROR!`）。

---

## 2. 均勻微網格儀表板藍圖（Uniform Dashboard Micro-Grid）

**強制要求等寬卡片與等寬間隙欄**：切忌隨意合併不等寬欄位導致卡片大小不一、圖表錯位。以 4 張 KPI 卡片為例（全寬 `1048 px`）：

| 欄位配置 | `A`（左留白） | `B:C`（卡 1） | `D`（間隙） | `E:F`（卡 2） | `G`（間隙） | `H:I`（卡 3） | `J`（間隙） | `K:L`（卡 4） | `M`（右留白） |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **像素寬度** | `20 px` | `120 × 2 = 240 px` | `16 px` | `120 × 2 = 240 px` | `16 px` | `120 × 2 = 240 px` | `16 px` | `120 × 2 = 240 px` | `20 px` |

- **上方標題區（`Row 2–3`, `B2:L3`）**：橫跨卡片區精準對齊左右邊界；深炭黑 `#202124` 或純白底搭底部 `2 px` 主題強調線，主標 `18–20 pt` Bold ＋ 副標／更新時間 `10 pt` `#5F6368`。
- **KPI 卡片列（`Row 5–8`）**：
  - 純白底 `#FFFFFF`、細淺灰外框 `#E0E2E5`，**頂部 `3 px` 實心圖形強調色粗邊框**。
  - 3 列固定結構：指標名稱（`10 pt` `#5F6368`）→ 核心大數值（`24 pt` Bold `#202124`，**必須綁定動態公式如 `=AVERAGE(Data!D2:D100)`，嚴禁寫死靜態數字**）→ 趨勢副標或 `=SPARKLINE(...)`。
  - **`=SPARKLINE` 配色紀律（嚴禁隨意彩虹色）**：同排卡片的走勢圖須採**統一品牌主色**（如 `#1967D2`），或採**門檻語意變色**（達標 `#137333`、未達標 `#C5221F`），禁止每張卡片亂配不同亮色。
- **視覺圖表區（`Row 10–24`）**：左右兩張圖表精準錨定於 `B10`（寬 `496 px`，切齊 `B:F`）與 `H10`（寬 `496 px`，切齊 `H:L`）。
  - **中文標籤與資料標籤紀律**：中文類別名稱若超過 6 字，一律優先選用**橫向 `BAR` 圖表**（或將 `COLUMN` 標籤精簡至 `<= 6` 個中文字），並開啟 **`dataLabel`（數值標籤）** 讓讀數免去斜角截斷與目測座標軸。
- **精選摘要／異常追蹤表（`Row 26+`, `B26:L...`）**：與上方微網格左右切齊，狀態欄套用分級 WCAG AA 雙色標籤（見下方 `raw-batch` 配方）。

---

## 3. 表格對齊、分類驗證與排版紀律

- **預設雙向置中 vs. 數值靠右對齊**：
  - 表頭、序號、類別、日期、狀態標籤欄：`horizontalAlignment: "CENTER"` ＋ `verticalAlignment: "MIDDLE"`。
  - **數值／小數／金額／百分比欄**：維持 `verticalAlignment: "MIDDLE"`，水平對齊採 **`RIGHT`** 並套用明確 `numberFormat`（`#,##0`、`0.0%`、`#,##0.0`、`$#,##0`），確保小數點與千分位上下精準對齊。
- **舒適列高、欄寬與內距（`padding`）**：
  - 表頭列高 `36–40 px`，資料列高 `28–32 px`（絕不用預設 `21 px`）；`autosize` 後文字欄多加 `20–32 px` 緩衝寬度。
- **原始資料分類欄強制資料驗證**：
  ```bash
  gsheets mutate data-validation SPREADSHEET_ID --range "Data!C2:C500" --values "已達標,進行中,待加強"
  ```
  確保使用者後續輸入不因錯字破壞 `Calc` 分頁的 `COUNTIFS`／`SUMIFS` 公式。
- **克制格線＋凍結表頭**：僅留極淡水平細線 `#E8EAED`（表頭底線 `1.5 px` 深色）；`Data` 頁執行 `gsheets mutate freeze SPREADSHEET_ID --sheet-id <DATA_ID> --rows 1 --cols 1`。

---

## 4. `raw-batch` 核心工藝配方（解決 CLI `add-chart` 與 `conditional-format` 限制）

> **關鍵限制說明**：
> 1. `gsheets mutate add-chart` 僅接受單一 `--sheet-id`（**無法**從 `Calc` 讀數並疊加顯示於 `Dashboard`），且不穩定支援 `PIE` 圓餅圖。跨分頁儀表板圖表與圓餅圖**一律使用 `gsheets mutate raw-batch SPREADSHEET_ID -f raw.json`**。
> 2. `gsheets mutate conditional-format` 僅支援 `--color`（背景填色），無法同時設定 WCAG AA 文字色與粗體；精緻狀態標籤請改用下方 `addConditionalFormatRule` 的 `raw-batch` 配方。

### 配方 A｜隱藏格線、分頁色、內距與垂直置中
```json
{
  "requests": [
    {
      "updateSheetProperties": {
        "properties": {
          "sheetId": 0,
          "gridProperties": {"hideGridlines": true},
          "tabColorStyle": {"rgbColor": {"red": 0.098, "green": 0.404, "blue": 0.824}}
        },
        "fields": "gridProperties.hideGridlines,tabColorStyle"
      }
    },
    {
      "repeatCell": {
        "range": {"sheetId": 0, "startRowIndex": 25, "endRowIndex": 40, "startColumnIndex": 1, "endColumnIndex": 12},
        "cell": {
          "userEnteredFormat": {
            "verticalAlignment": "MIDDLE",
            "padding": {"top": 6, "bottom": 6, "left": 10, "right": 10}
          }
        },
        "fields": "userEnteredFormat(verticalAlignment,padding)"
      }
    }
  ]
}
```

### 配方 B｜跨分頁原生圖表（`Calc` → `Dashboard`：`BAR`／`COLUMN`／`LINE` ＋ `dataLabel`）
```json
{
  "requests": [
    {
      "addChart": {
        "chart": {
          "spec": {
            "title": "各班級平均達成率",
            "basicChart": {
              "chartType": "BAR",
              "legendPosition": "NO_LEGEND",
              "headerCount": 1,
              "domains": [{
                "domain": {"sourceRange": {"sources": [{"sheetId": 200, "startRowIndex": 0, "endRowIndex": 6, "startColumnIndex": 0, "endColumnIndex": 1}]}}
              }],
              "series": [{
                "series": {"sourceRange": {"sources": [{"sheetId": 200, "startRowIndex": 0, "endRowIndex": 6, "startColumnIndex": 1, "endColumnIndex": 2}]}},
                "targetAxis": "BOTTOM_AXIS",
                "colorStyle": {"rgbColor": {"red": 0.259, "green": 0.522, "blue": 0.957}},
                "dataLabel": {"type": "DATA", "placement": "OUTSIDE_END"}
              }]
            }
          },
          "position": {
            "overlayPosition": {
              "anchorCell": {"sheetId": 0, "rowIndex": 9, "columnIndex": 1},
              "widthPixels": 496,
              "heightPixels": 290
            }
          }
        }
      }
    }
  ]
}
```
> **軸向提示**：橫向 `BAR` 圖表數值軸為 `"targetAxis": "BOTTOM_AXIS"`；改用直向 `COLUMN` 或折線 `LINE` 時請改為 `"targetAxis": "LEFT_AXIS"`。

### 配方 C｜跨分頁圓餅／甜甜圈圖（`pieChart` —— 避開無 `headerCount` 陷阱！）
> **極關鍵陷阱**：Google Sheets API 的 **`PieChartSpec` 沒有 `headerCount` 屬性**！因此 `domain` 與 `series` 的 `startRowIndex` **必須從第一筆資料列開始（例如 `startRowIndex: 1`，排除第 0 列標題）**！若誤填 `startRowIndex: 0`，主題第 1 色會白白消耗在標題字串上，且圖例會多出一條無效表頭。
> 若採用非 Google 預設色系（如深林墨綠、鈷藍），可先在同一批 `raw-batch` 用 `updateSpreadsheetProperties` 更新 `spreadsheetTheme.themeColors`（`ACCENT1`～`ACCENT6`），讓 `pieChart` 切片自動套用整套品牌色票。

```json
{
  "requests": [
    {
      "addChart": {
        "chart": {
          "spec": {
            "title": "作業狀態分布",
            "pieChart": {
              "legendPosition": "RIGHT_LEGEND",
              "pieHole": 0.45,
              "domain": {"sourceRange": {"sources": [{"sheetId": 200, "startRowIndex": 1, "endRowIndex": 4, "startColumnIndex": 3, "endColumnIndex": 4}]}},
              "series": {"sourceRange": {"sources": [{"sheetId": 200, "startRowIndex": 1, "endRowIndex": 4, "startColumnIndex": 4, "endColumnIndex": 5}]}}
            }
          },
          "position": {
            "overlayPosition": {
              "anchorCell": {"sheetId": 0, "rowIndex": 9, "columnIndex": 7},
              "widthPixels": 496,
              "heightPixels": 290
            }
          }
        }
      }
    }
  ]
}
```

### 配方 D｜WCAG AA 分級雙色條件格式狀態標籤（背景色 ＋ 文字色 ＋ 粗體）
```json
{
  "requests": [
    {
      "addConditionalFormatRule": {
        "index": 0,
        "rule": {
          "ranges": [{"sheetId": 0, "startRowIndex": 26, "endRowIndex": 50, "startColumnIndex": 6, "endColumnIndex": 7}],
          "booleanRule": {
            "condition": {"type": "TEXT_EQ", "values": [{"userEnteredValue": "已達標"}]},
            "format": {
              "backgroundColorStyle": {"rgbColor": {"red": 0.902, "green": 0.957, "blue": 0.918}},
              "textFormat": {
                "foregroundColorStyle": {"rgbColor": {"red": 0.075, "green": 0.451, "blue": 0.200}},
                "bold": true
              }
            }
          }
        }
      }
    }
  ]
}
```
（同理配置「進行中」淡黃 `#FEF7E0` 配琥珀字 `#9A5000`、「待加強」淡紅 `#FCE8E6` 配深紅字 `#C5221F`。）

---

## 5. 批次寫入防呆、公式零錯誤稽核與全分頁視覺 QA

1. **建檔與批次寫入防呆**：
   - `gsheets mutate create` 僅接受 `--title`，新增或更名分頁請於後續 `raw-batch`（`updateSheetProperties`＋`addSheet`）一次完成。
   - `gsheets mutate batch` 的每筆物件皆須同時包含 **`"op": "write"`**（或 `"append"`/`"clear"`）與 **`"data"`**（二維陣列 `[[...]]`，不可寫成 `"values"`）：
     ```json
     [
       {"op": "write", "range": "Data!A1", "data": [["編號", "班級", "完成率"], ["G01", "八年甲班", 0.92]]}
     ]
     ```
2. **程式化全分頁公式零錯誤稽核（Mandatory）**：
   > **注意**：`gsheets readonly read-all --json` 會在各分頁 JSON 區塊前插入純文字分隔標題（`--- Dashboard ---`），**不可直接丟給 `json.load()`**，請改用以下分段解析腳本逐分頁檢查 `#REF!`、`#DIV/0!`、`#VALUE!`、`#NAME?`、`#N/A`、`#ERROR!`、`#NUM!`：
   ```bash
   gsheets readonly read-all SPREADSHEET_ID --json > /tmp/workspace_visual_assets/sheets_audit.txt
   python3 -c '
   import json, re, sys
   raw = open("/tmp/workspace_visual_assets/sheets_audit.txt", encoding="utf-8").read()
   errs = {"#REF!", "#DIV/0!", "#VALUE!", "#NAME?", "#N/A", "#ERROR!", "#NUM!"}
   hits = []
   def walk(obj, path=""):
       if isinstance(obj, dict):
           for k, v in obj.items(): walk(v, f"{path}.{k}")
       elif isinstance(obj, list):
           for i, v in enumerate(obj): walk(v, f"{path}[{i}]")
       elif isinstance(obj, str) and obj.strip() in errs:
           hits.append((path, obj))
   parts = re.split(r"(?m)^---\s*(.+?)\s*---\s*$", raw)
   if len(parts) == 1:
       walk(json.loads(raw), "sheet")
   else:
       for i in range(1, len(parts), 2):
           tab, body = parts[i], parts[i + 1].strip()
           if body: walk(json.loads(body), tab)
   print("FORMULA ERRORS:", hits)
   sys.exit(1 if hits else 0)
   '
   ```
   若命中錯誤，立即使用 `gsheets readonly inspect-cell SPREADSHEET_ID "Calc!B2"` 定位並修復。
3. **全分頁 PDF → PNG 視覺 QA（涵蓋 `Dashboard`、`Data`、`Calc`）**：
   ```bash
   gsheets readonly export SPREADSHEET_ID /tmp/workspace_visual_assets/qa_sheets.pdf --format pdf
   pdftoppm -png -r 150 /tmp/workspace_visual_assets/qa_sheets.pdf /tmp/workspace_visual_assets/sheet_qa
   # 若無 pdftoppm，改用原生分頁 PNG ＋ 獨立圖表匯出 Fallback：
   # gsheets readonly export SPREADSHEET_ID /tmp/workspace_visual_assets/qa_sheet_p1.png --format png --page 1
   # gsheets readonly export-chart SPREADSHEET_ID --chart-id <CHART_ID> --output /tmp/workspace_visual_assets/qa_chart.png
   ```
   以 `read_file` 逐頁檢查：KPI 卡片等寬切齊、圖表標題與中文軸標籤無截斷重疊、圓餅圖無標題佔色、`=SPARKLINE` 配色統一、條件格式雙色達 WCAG AA、數值靠右對齊且零公式錯誤。
