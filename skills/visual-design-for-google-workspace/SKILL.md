---
name: visual-design-for-google-workspace
description: >-
  體系級 Google Workspace 視覺設計與排版技能，整合 Gemini DemoLab 去樣板美學、Nano Banana (image-generator) 底圖與本機去背元件嵌入、純向量 SVG 線性圖示與抽象流程視覺化，以及 Google Slides（精裝簡報）、Google Docs（出版級文件美編）與 Google Sheets（高質感數據表格與 KPI 儀表板）三端原生製作與 PDF/PNG 視覺 QA。當使用者需要設計或美化 Google Slides 簡報、Google Docs 講義／企劃書／報告、Google Sheets 表格／儀表板，或跨三端產出風格一致的 Google Workspace 視覺套件時觸發。
---

# Visual Design for Google Workspace（體系級視覺設計技能 v2.0）

本技能將 **Gemini DemoLab 去樣板美學**、**Nano Banana 視覺元件生成與本機去背嵌入機制**、**純向量 SVG 線性圖示庫**，與 **Google Workspace 三大工具（`gslides` / `gdocs` / `gsheets`）** 整合為單一設計體系。無論產出簡報、文件或試算表儀表板，皆遵循同一套視覺語言、嚴格人工確認閘門與 PDF／PNG 全頁視覺 QA。

---

## 一、三端能力路由（先判別目標載體，再載入對應工藝規範）

開始製作前，依使用者目標載入對應的參考規範（若為跨載體專案，如「講義 Doc ＋ 簡報 Slides ＋ 評量儀表板 Sheets」，則先鎖定同一套 Design Tokens 與 Style Anchor，再依序調用對應規範）：

| 目標載體 | 相依 CLI | 視覺設計重點 | 必讀工藝規範 |
| :--- | :--- | :--- | :--- |
| **跨三端共同規範** | 全載體 | 配色 Token、字體層級、Anti-Slop 紀律、Nano Banana 元件嵌入與去背規範 | [references/design-system.md](references/design-system.md) |
| **Google Slides 簡報** | `gslides` | `640 pt` 寬版精簡構圖、5 頁樣張先行、SVG 圖示＋抽象流程圖、底圖／去背 3D 前景 Z-order、表格雙向置中 | [references/gslides-craft.md](references/gslides-craft.md) |
| **Google Docs 文件** | `gdocs` | 出版級層級標題（Named Styles）、Nano Banana 封面 Banner 與章節插圖嵌入、Callout 資訊盒、雙向置中與斑馬紋數據表、分頁／無頁模式規劃 | [references/gdocs-craft.md](references/gdocs-craft.md) |
| **Google Sheets 表格／儀表板** | `gsheets` | 隱藏格線畫布、頂部 KPI 卡片列、原生效能圖表與 `=SPARKLINE`、條件格式狀態標籤、資料表／儀表板分頁分離架構、雙向置中與數字右對齊 | [references/gsheets-craft.md](references/gsheets-craft.md) |

---

## 二、體系級共通硬性規範（Slides / Docs / Sheets 全域適用）

1. **主題導向去樣板設計（Anti-Slop）**：
   - 遵從使用者指定色系（如 Google 教育訓練四色）或從使用者提供的 Logo／照片取色；否則依主題本質推導配色，避開預設米色＋陶土紅或深灰＋霓虹紫。
   - 文字與底色／底圖對比度須達 **WCAG AA（>= 4.5:1）**。
   - 最多 **2 套字體**（繁體中文推薦 `Noto Sans TC` ＋ 英文數字 `Roboto`）；禁止無意義 `01 / 05` 裝飾標籤、無意義膠囊 badge 與巢狀卡片外框。
2. **使用者視覺素材盤點與納入**：
   - 動工前主動詢問並盤點使用者現有素材（Logo、產品照、截圖、圖表、品牌參考圖）。
   - 對本機圖檔執行 `scripts/cutout_png.py inspect` 取得尺寸、比例、主色與透明通道，並用 `read_file` 目視檢視。
3. **Nano Banana 元件生成、本機去背與風格鎖定嵌入機制**：
   - 一律使用**內建 `image-generator`（Nano Banana，免設外部 `GEMINI_API_KEY`）**產出底圖、文件封面 Banner 或立體前景元件。
   - **Style Anchor（風格錨點句）＋ 主視覺先行**：先產出第 1 張主視覺確認質感與留白區（Copy Pocket），後續所有生成素材一律延續同一 Style Anchor 並以主視覺作為參考，確保跨頁／跨檔風格一致。
   - **高色距純色去背＋本機 `cutout_png.py`**：前景元件要求置中、四邊留足 `>= 15%` 安全邊距、無文字無陰影，背景依主體配色選用純洋紅 `#FF00FF`（含白與綠主體首選）、純亮綠 `#00FF00` 或純白 `#FFFFFF`；再以 `scripts/cutout_png.py remove-bg` 自動穿透封閉鏤空區並消除色邊，輸出 RGBA PNG 嵌入 Slides 或 Docs。
4. **SVG 線性圖示與抽象概念流程視覺化**：
   - 涉及抽象概念、步驟流程或系統架構時，優先繪製視覺化流程圖／分層圖取代純文字條列。
   - 透過內建零相依腳本 `scripts/svg_icons.py`（內建 35 款教學與科技線性圖示 preset）同步輸出 `.svg` 與 4× 超採樣透明底 `.png` 輔助視覺化。
5. **表格預設上下左右雙向置中（Mandatory Default）**：
   - Slides 與 Docs 的簡報／資訊表格預設**水平置中（`CENTER`）且垂直置中（`MIDDLE`）**；Sheets 的表頭、分類與狀態欄預設雙向置中（純數值／金額欄維持垂直置中＋水平靠右對齊以利對位閱讀）。

---

## 三、六階段標準執行流程

> **強制確認閘門**：未經使用者於「階段 2」確認設計藍圖／大綱與素材配置前，**絕對不要**提早生圖或建立 Google Workspace 檔案。

### 階段 1｜需求對焦、載體判別與素材盤點
1. 確認目標載體（Slides / Docs / Sheets 或多檔組合）、受眾、用途、規模與風格方向。
2. 盤點使用者提供的 Logo、截圖或原始資料（CSV／Markdown／既有檔案 ID）；本機圖片執行：
   ```bash
   python3 <skill_dir>/scripts/cutout_png.py inspect --input "<檔案路徑>"
   ```
3. 確立整套交付物的 **Style Anchor** 與 **Design Tokens**。

### 階段 2｜設計藍圖與大綱規劃（人工確認閘門）
依載體輸出具體藍圖並**暫停等待使用者確認**：
- **Slides**：完整架構配當 ＋ **5 頁代表性樣張**詳細大綱（精簡文字、寬版構圖、SVG 圖示／流程圖、底圖與去背規劃、講者備忘錄）。
- **Docs**：文件結構樹（分頁／無頁模式、Named Styles 字級表、封面 Banner 與插圖位置、Callout 盒與表格配置、若有多分頁則列出 Tab 結構）。
- **Sheets**：分頁架構（`Dashboard` 儀表板頁 ＋ `Data` 原始資料頁 ＋ `Calc` 計算頁）、頂部 KPI 卡片指標、原生圖表種類與配色、條件格式規則與欄位對齊表。

### 階段 3｜視覺資產產出（Nano Banana ＋ 本機去背 ＋ SVG 圖示）
所有產出統一存於 `/tmp/workspace_visual_assets/`：
1. 呼叫內建 `image-generator` 先產出主視覺（封面底圖／文件 Banner）並以 `read_file` 驗收，再鎖定風格生成其餘去背前景。
2. 本機去背並檢查透明比例與邊緣：
   ```bash
   python3 <skill_dir>/scripts/cutout_png.py remove-bg \
     --input "/tmp/workspace_visual_assets/raw.png" \
     --output "/tmp/workspace_visual_assets/cutout.png" \
     --tolerance 78 --feather 0.8 --trim --max-dim 1400
   ```
3. 批次產出主題色系 SVG 與透明 PNG 圖示：
   ```bash
   python3 <skill_dir>/scripts/svg_icons.py batch \
     --manifest /tmp/workspace_visual_assets/icons_manifest.json \
     --out-dir /tmp/workspace_visual_assets/icons --size 256
   ```

### 階段 4｜原生組裝（依載體工藝規範執行）
- **Slides（`gslides`）**：底圖 → 原生文字／流程圖／雙向置中表格 → 循序插入 SVG PNG 與去背素材（遇 Drive API 限流自動退避；**禁止使用 `move-element` / `resize-element`**，改位置一律刪除重建）。先產出 **5 頁樣張**。
- **Docs（`gdocs`）**：建立文件 → 設定 `format-named-styles` → 寫入結構與 Callout／雙向置中表格 → `auto-fit-tables` → `insert-image-from-file` 嵌入封面 Banner 與去背插圖。
- **Sheets（`gsheets`）**：建立分頁與表頭 → 寫入資料與動態公式（`SUMIFS` / `AVERAGE` / `SPARKLINE`）→ `raw-batch` 隱藏格線、套用 KPI 卡片、欄寬列高、邊框、字體對齊與分頁色 → `conditional-format` 與 `add-chart`。

### 階段 5｜PDF / PNG 全頁視覺 QA 與集中修正
- **Slides**：`gslides readonly export <ID> qa.pdf --format pdf` ＋ `pdftoppm -png -r 150`
- **Docs**：`gdocs readonly export <ID> -o qa.pdf --format pdf` ＋ `pdftoppm -png -r 150`（或 `--format png --page 1`）
- **Sheets**：`gsheets readonly export <ID> qa_page1.png --format png --page 1`（及 `export-chart`）
- 以 `read_file` 逐頁目視檢查：無文字溢出、無孤字折行、無去背色邊、表格雙向置中、對比度達標、公式無 `#REF!`/`#ERROR!`，完成集中修正後附上線上連結與預覽輪播。

### 階段 6｜樣張定稿與體系擴充
- Slides 樣張確認滿意後，鎖定同一組 Design Tokens 擴充為完整簡報（大量圖片採用斷點續傳佇列腳本）。
- 若使用者需同步產出配套文件（Docs）或數據儀表板（Sheets），直接沿用同一套 Style Anchor 與色票建置，形成完整品牌一致的 Google Workspace 視覺套件。
