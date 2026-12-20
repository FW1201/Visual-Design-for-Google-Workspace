# Google Docs 出版級文件美編與排版工藝規範（`gdocs`）

將傳統「純文字流水帳」的 Google Doc 升級為具備**雜誌／白皮書級別視覺層次、呼吸留白、資訊卡片、雙向置中表格與 Nano Banana 視覺插圖**的專業文件。

---

## 1. 版面模式選擇（Paginated vs. Pageless）

| 使用情境 | 建檔指令參數 | 視覺設計策略 |
| :--- | :--- | :--- |
| **列印講義、學習單、正式計畫書、PDF 交付** | `gdocs mutate create --title "..." --pageless=false` | 維持標準 A4 頁界；在重要章節前善用 `insert-page-break` 控制換頁，避免表格或標題被截斷在頁尾。 |
| **線上共編手冊、數位知識庫、寬版數據文件** | `gdocs mutate create --title "..."`（預設 `--pageless`） | 搭配多分頁（`create-tab`）切分主題章節，寬版表格與橫幅 Banner 可完整展開不折斷。 |

---

## 2. 文件級命名樣式（Named Styles）先定調

建立文件後，第一時間透過 `gdocs mutate format-named-styles` 統一全篇字體、色票與層級，絕不逐段硬改：

```bash
# 範例：Google 教育風格（Noto Sans TC）
gdocs mutate format-named-styles DOC_ID --style-type TITLE       --font-family "Noto Sans TC" --font-size 26 --text-color "#202124" --weight 700
gdocs mutate format-named-styles DOC_ID --style-type SUBTITLE    --font-family "Noto Sans TC" --font-size 13 --text-color "#5F6368" --weight 400
gdocs mutate format-named-styles DOC_ID --style-type HEADING_1   --font-family "Noto Sans TC" --font-size 18 --text-color "#1A73E8" --weight 700
gdocs mutate format-named-styles DOC_ID --style-type HEADING_2   --font-family "Noto Sans TC" --font-size 14 --text-color "#202124" --weight 700
gdocs mutate format-named-styles DOC_ID --style-type HEADING_3   --font-family "Noto Sans TC" --font-size 12 --text-color "#3C4043" --weight 700
gdocs mutate format-named-styles DOC_ID --style-type NORMAL_TEXT --font-family "Noto Sans TC" --font-size 11 --text-color "#202124" --weight 400
```

- **段落呼吸感**：透過 `gdocs mutate format-paragraph` 設定 H1 `space-above: 18pt` / `space-below: 6pt`，內文段落 `space-below: 8pt`，確保每個章節有清晰視覺停頓。

---

## 3. 四大文件視覺美編元件

### 元件 A｜Nano Banana 頂部橫幅 Banner 與去背插圖嵌入
- **文件封面／頂部橫幅（寬比例 `3:1` 或 `16:9`）**：由內建 `image-generator` 依 Style Anchor 生成無文字極簡視覺橫幅，以 `gdocs mutate insert-image-from-file DOC_ID --file banner.jpg` 置於文件最頂端（或標題下方），立即建立出版品質感。
- **概念插圖與 SVG 圖示**：針對關鍵步驟或架構圖，將 `cutout_png.py` 產出的透明 PNG 或 `svg_icons.py` 產出的 PNG 嵌入段落間，並務必補上無障礙替代文字 `gdocs mutate set-alt-text`。

### 元件 B｜Callout 重點資訊盒（以 1×1 樣式表格模擬）
Google Docs 原生不支援 Markdown blockquote，美編上最佳做法是使用 **1 列 × 1 欄無外框表格**，搭配：
- **極淡語意底色**（重點摘要藍 `#E8F0FE`、教學提示綠 `#E6F4EA`、注意事項黃 `#FEF7E0`、風險警示紅 `#FCE8E6`）
- **左邊界 `3–4 pt` 實心強調色線**（上／右／下邊界設為 `0 pt` 或透明）
- 內距（padding）上下 `10 pt`、左右 `14 pt`，第一行粗體標示主題，下方 1–3 行精簡重點。

### 元件 C｜雙向置中與斑馬紋數據表格
- 建立表格後，優先執行 `gdocs mutate auto-fit-tables DOC_ID` 自動最佳化欄寬。
- 透過 `gdocs mutate batch`（`style-table`）設定：
  - **表頭列**：深色底（`#202124` 或主題主色 `#1A73E8`）＋ 純白粗體字。
  - **資料列**：淺灰斑馬紋交替（`#FFFFFF` / `#F8F9FA`），極細淺灰格線（`#DADCE0`, `0.5pt`）。
  - **預設雙向置中**：表格欄位對齊設為 **水平置中（`CENTER`）＋ 垂直置中（`MIDDLE`）**（僅長段文字說明欄可改水平靠左、維持垂直置中）。

### 元件 D｜多 Tab 結構化手冊（大型文件適用）
若文件包含「教師手冊＋學生學習單＋評量規準」等不同受眾內容，使用 `gdocs mutate create-tab` 與 `rename-tab` 拆分為獨立分頁，避免單一長文超過 20 頁難以翻閱。

---

## 4. `gdocs` 實戰防呆與視覺 QA

- **保護既有的協作留言**：編輯既有文件前，先用 `gdocs readonly read DOC_ID --json` 檢查是否有未解決留言（comments）；若有，嚴禁整份覆寫，改用 `gdocs mutate sed`（內容比對自動計算 UTF-16 offset，避免表情符號或中文字索引偏移）或新增 Tab 進行美化。
- **內容比對樣式優先**：避免手動算 `--start`/`--end` 索引，優先使用 `gdocs mutate format-text DOC_ID --bold --text "目標文字"` 或 `mutate batch`。
- **視覺 QA 匯出驗證**：
  ```bash
  gdocs readonly export DOC_ID -o /tmp/workspace_visual_assets/qa_doc.pdf --format pdf
  pdftoppm -png -r 150 /tmp/workspace_visual_assets/qa_doc.pdf /tmp/workspace_visual_assets/doc_qa
  ```
  以 `read_file` 檢查每頁換頁位置（無孤行標題）、表格欄寬比例、圖片清晰度與 Callout 邊框對齊。
