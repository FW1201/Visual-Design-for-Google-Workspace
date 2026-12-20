---
name: visual-design-for-google-workspace
description: >-
  體系級 Google Workspace 視覺設計與排版技能（v2.1），整合 Gemini DemoLab 去樣板美學、Nano Banana (image-generator / generate_image) 底圖與本機去背元件嵌入、52 款純向量 SVG 線性圖示與抽象流程視覺化、WCAG 2.1 AA 程式化對比度驗證，以及 Google Slides（精裝簡報）、Google Docs（出版級文件美編）與 Google Sheets（均勻微網格儀表板與數據表）三端原生製作與 PDF/PNG 視覺 QA。當使用者需要設計或美化 Google Slides 簡報、Google Docs 講義／企劃書／報告、Google Sheets 表格／儀表板，或跨三端產出風格一致的 Google Workspace 視覺套件時觸發。
---

# Visual Design for Google Workspace（體系級視覺設計技能 v2.1）

本技能將 **Gemini DemoLab 去樣板美學**、**Nano Banana 視覺元件生成與本機去背嵌入機制**、**52 款純向量 SVG 線性圖示庫**、**WCAG 2.1 AA 色票驗證**，與 **Google Workspace 三大工具（`gslides` / `gdocs` / `gsheets`）** 整合為單一設計體系。無論產出簡報、文件或試算表儀表板，皆遵循同一套視覺語言、嚴格人工確認閘門、既有檔案安全治理與 PDF／PNG 全頁視覺 QA。

---

## 一、環境預檢與三端能力路由

### 1. 一行式環境預檢（Preflight）與 `<skill_dir>` 路徑
開始製作前，先執行一次環境預檢（`<skill_dir>` 預設為 `~/.gemini/config/plugins/visual-design-for-google-workspace/skills/visual-design-for-google-workspace`，或目前工作區內的同名目錄）：

```bash
python3 -c "import PIL, numpy; print('OK PIL/NumPy')" && command -v gslides gdocs gsheets pdftoppm || true
```

- 若本機未安裝 `pdftoppm`（`poppler`），視覺 QA 自動切換為原生替代指令：
  - Slides：`gslides readonly export-thumbnail <PRES_ID> out.png --slide <SLIDE_ID>`
  - Docs：`gdocs readonly export <DOC_ID> -o page1.png --format png --page 1`
  - Sheets：`gsheets readonly export <SHEET_ID> page1.png --format png --page 1` ＋ `gsheets readonly export-chart`

### 2. 三端能力路由（先判別目標載體，再載入對應工藝規範）
若為跨載體專案（如「講義 Doc ＋ 簡報 Slides ＋ 評量儀表板 Sheets」），先鎖定同一套 Design Tokens 與 Style Anchor，再依序調用對應規範：

| 目標載體 | 相依 CLI | 視覺設計重點 | 必讀工藝規範 |
| :--- | :--- | :--- | :--- |
| **跨三端共同規範** | 全載體 | 三層 WCAG 2.1 AA 色票 Token、字體層級、色度去背防撞矩陣、52 款 SVG 圖示與深色徽章邊框 | [references/design-system.md](references/design-system.md) |
| **Google Slides 簡報** | `gslides` | `640 pt` 寬版構圖、CJK 欄寬／卡片高度預算、5 頁樣張先行、SVG 流程圖、去背前景 Z-order、雙向置中表格與 `raw-batch` | [references/gslides-craft.md](references/gslides-craft.md) |
| **Google Docs 文件** | `gdocs` | `mutate batch` 主流程、Named Styles 與中文 `135–145` 行距、封面 Banner、`raw` 1×1 Callout 與防孤行標題、雙向置中斑馬紋表格、多 Tab | [references/gdocs-craft.md](references/gdocs-craft.md) |
| **Google Sheets 表格／儀表板** | `gsheets` | `Dashboard`/`Data`/`Calc` 分離、均勻微網格等寬 KPI 卡、`raw-batch` 跨分頁圖表／圓餅圖／雙色條件格式、資料驗證與全分頁公式稽核 | [references/gsheets-craft.md](references/gsheets-craft.md) |

---

## 二、體系級共通硬性規範與安全治理（全域適用）

### A. 視覺設計硬性紀律
1. **主題導向去樣板設計（Anti-Slop）**：
   - 遵從使用者指定色系或從使用者 Logo／照片以 `cutout_png.py inspect` 取色；否則依主題本質推導配色，避開預設米色＋陶土紅或深灰＋霓虹紫。
   - **三層色票分離＋WCAG 2.1 AA（`>= 4.5:1`）**：亮色圖形強調色（如 `#4285F4`、`#FBBC04`）僅限色條／圖表／框線；淺底、淡底與深底文字一律使用 `design-system.md` 驗證色票，或以 `cutout_png.py contrast --fg "#..." --bg "#..."` 驗算通過。
   - 最多 **2 套字體**（繁體中文推薦 `Noto Sans TC` ＋ 英文數字 `Roboto`）；禁止無意義 `01 / 05` 裝飾標籤、無意義膠囊 badge 與巢狀卡片外框。
2. **使用者視覺素材盤點與納入**：
   - 動工前主動詢問並盤點使用者現有素材（Logo、產品照、截圖、圖表、品牌參考圖）。
   - 對本機圖檔執行 `scripts/cutout_png.py inspect` 取得尺寸、長寬比、透明比例、無透明汙染主色與 `recommended_chroma_bg`，並以 `read_file` 目視檢視。
3. **Nano Banana 元件生成、本機去背與風格鎖定嵌入**：
   - 一律使用內建 **`image-generator`** subagent（Antigravity Nano Banana）或執行環境內建 **`generate_image`** 工具（**免設外部 `GEMINI_API_KEY`**）產出底圖、文件 Banner 與去背前景。
   - **Style Anchor ＋ 主視覺先行**：先產出第 1 張主視覺確認質感與留白區（Copy Pocket）無文字雜物，後續所有生成素材一律延續同一 Style Anchor 並參考主視覺。
   - **色度去背防撞矩陣＋本機 `cutout_png.py`**：前景元件置中、留足 `>= 15%` 邊距、無文字無地板陰影，依 `design-system.md` 防撞矩陣（或 `inspect` 的 `recommended_chroma_bg`）選用純洋紅 `#FF00FF`、純亮綠 `#00FF00` 或純白 `#FFFFFF`；再以 `scripts/cutout_png.py remove-bg` 產出零黑邊、零溢色的 RGBA PNG（已透明 Logo 會自動跳過去背、僅做裁邊與縮放）。
4. **純向量 SVG 線性圖示與抽象流程視覺化**：
   - 涉及抽象概念、步驟流程或系統架構時，優先繪製視覺化流程圖／分層圖取代純文字條列。
   - 透過內建零相依 `scripts/svg_icons.py`（**52 款 preset ＋ 6 組別名**）同步輸出 `.svg` 與 4× 超採樣 `BOX` 下採樣零黑邊 `.png`（深色頁加 `--badge-border`）。
5. **表格預設上下左右雙向置中（Mandatory Default）**：
   - Slides 與 Docs 資訊表格預設**水平置中（`CENTER`）＋垂直置中（`MIDDLE`）**；Sheets 表頭、分類與狀態欄預設雙向置中，純數值／金額／小數／百分比欄採垂直置中＋水平靠右對齊。

### B. 授權、權限與既有檔案安全治理（Governance & Existing-File Safety）
1. **驗證與沙盒權限交接（Auth & Permission Handoff）**：
   - 永遠直接呼叫裸指令 `gslides` / `gdocs` / `gsheets`。若回報需登入（Antigravity Sign-in 卡片或 CLI OAuth URL），依訊息引導使用者完成登入後重試；若沙盒攔截寫入權限，透過 `ask_custom_permission` 向使用者請求授權，絕不索取裸 Token 或繞過安全原則。
2. **破壞性操作與分享護欄（Destructive & Sharing Guardrails）**：
   - 未獲使用者明確指令前，**嚴禁**執行任何不可逆刪除或清空指令（`delete-slide`、`delete-doc`、`delete-comment`、`delete-sheet`、`mutate delete`、`mutate clear` 或對既有文件執行 `--replace-all`）。
   - **嚴禁**主動對外公開分享或開放網域連結；建立於使用者帳號下的檔案使用者本人已具完整權限，交由使用者自行決定分享對象。
3. **保護既有檔案中繼資料（Comments / Suggestions / Smart Chips / Formulas）**：
   - 修改**既有**文件／簡報／試算表前，必先唯讀檢查是否有未解決留言、建議模式、Smart Chips 或動態公式（`gdocs readonly list-comments --open-only` & `suggestions`、`gsheets readonly list-comments`、`read-links` & `read --value-render-option FORMULA`）。
   - 存在協作留言或建議時，停下並優先提議**新增 Tab** 或**局部精準更新（`sed`／單區段 `batch`）**，絕不整份覆寫；若過程中有產生本機暫存留言備份檔，確認交付無誤後務必刪除清理。

---

## 三、六階段標準執行流程

> **強制確認閘門**：未經使用者於「階段 2」確認設計藍圖／大綱與素材配置前，**絕對不要**提早生圖或建立 Google Workspace 檔案。

### 階段 1｜需求對焦、載體判別與素材盤點
1. 確認目標載體（Slides / Docs / Sheets 或多檔組合）、受眾、用途、規模與風格方向（若為既有檔案，先完成中繼資料安全盤點）。
2. 盤點使用者提供的 Logo、截圖或原始資料（CSV／Markdown／既有檔案 ID）；本機圖片執行：
   ```bash
   python3 <skill_dir>/scripts/cutout_png.py inspect --input "<檔案路徑>"
   ```
3. 確立整套交付物的 **Style Anchor** 與經 `cutout_png.py contrast` 驗證過的 **Design Tokens**。

### 階段 2｜設計藍圖與大綱規劃（人工確認閘門）
依載體輸出具體藍圖並**暫停等待使用者確認**：
- **Slides**：完整架構配當 ＋ **5 頁代表性樣張**詳細大綱（精簡文字、寬版構圖、SVG 圖示／流程圖、底圖與去背規劃、講者備忘錄）。
- **Docs**：文件結構樹（分頁／無頁模式、Named Styles 字級與色票表、封面 Banner 與插圖位置、Callout 盒與表格配置、多 Tab 規劃）。
- **Sheets**：分頁架構（`Dashboard` ＋ `Data` ＋ `Calc`）、均勻微網格 KPI 卡片指標、跨分頁原生圖表種類與配色、條件格式雙色規則、資料驗證與欄位對齊表。

### 階段 3｜視覺資產產出（Nano Banana ＋ 本機去背 ＋ SVG 圖示）
所有中繼處理資產統一存於 `/tmp/workspace_visual_assets/`：
1. 呼叫 `image-generator`（或 `generate_image`）先產出主視覺（封面底圖／文件 Banner）並以 `read_file` 驗收，再鎖定風格生成其餘去背前景。**注意**：`image-generator` 預設將成品存於目前對話的 Artifact 目錄，後續去背與置入請直接讀取它回傳的實際絕對路徑。
2. 本機去背並檢查透明比例與邊緣：
   ```bash
   python3 <skill_dir>/scripts/cutout_png.py remove-bg \
     --input "/tmp/workspace_visual_assets/raw.png" \
     --output "/tmp/workspace_visual_assets/cutout.png" \
     --tolerance 78 --feather 0.8 --trim --max-dim 1400
   ```
3. 批次產出主題色系 SVG 與零黑邊透明 PNG 圖示：
   ```bash
   python3 <skill_dir>/scripts/svg_icons.py batch \
     --manifest /tmp/workspace_visual_assets/icons_manifest.json \
     --out-dir /tmp/workspace_visual_assets/icons --size 256
   ```

### 階段 4｜原生組裝（依載體工藝規範執行）
- **Slides（`gslides`）**：清除首頁 `i0`/`i1` → 底圖 → 原生文字／`add-shape`＋`style-shape` 流程圖／雙向置中表格（`raw-batch` 設定 `contentAlignment: "MIDDLE"` 與 `updateTableColumnProperties`）＋ `set-notes` → 循序插入鎖定長寬比的 SVG PNG 與去背素材（重試前先座標去重，嚴禁 `move-element`/`resize-element`）。先產出 **5 頁樣張**。
- **Docs（`gdocs`）**：建立文件 → `format-named-styles` → 以 **`mutate batch`** 為主流程寫入結構（`line_spacing: 140`、`rich-text` 顯式重置 `bold: false`、`insert-table` 雙向置中與欄寬、`insert-image-from-file` 指定 `image_width`）→ `raw` 補齊 1×1 Callout 左框內距、全表垂直置中與標題 `keepWithNext: true`。
- **Sheets（`gsheets`）**：先 `get-settings` 確認語系 → 建立 `Dashboard`/`Data`/`Calc` → `Data` 寫入資料＋`data-validation`＋凍結表頭 → `Calc` 寫入動態公式 → `raw-batch` 隱藏格線、建立等寬微網格 KPI 卡片、跨分頁 `addChart`／`pieChart`（`startRowIndex: 1` 排除表頭）與雙色 `addConditionalFormatRule` → 執行 `read-all --json` 全分頁公式零錯誤稽核。

### 階段 5｜全頁視覺 QA、Anti-Slop 稽核與標準化交付連結
匯出全頁 PDF 轉 PNG（無 `pdftoppm` 時改用原生單頁 PNG／縮圖 Fallback；若 `readonly export` 或 `insert-image-from-file` 偶遇共用 GCP 專案的 Drive API 暫時性 `403 rateLimitExceeded`，等待 15–30 秒重試或以 `--project` 切換自訂 GCP 專案配額即可），以 `read_file` **逐頁目視檢查下列完整 QA 清單**，發現瑕疵集中修正後再覆驗：

- [ ] **字體與對比度**：全檔 `<= 2` 套字體；所有淺底／淡底／深底文字達 WCAG 2.1 AA（`>= 4.5:1`），未誤將亮色圖形強調色當淺底正文。
- [ ] **排版與 CJK 折行**：無文字溢出卡片底邊（Slides 卡片底留白 `>= 12 pt`）、無醜陋孤字折行、Docs 分頁版無頁尾孤行標題、無 `01 / 05` 裝飾標籤與巢狀卡片框。
- [ ] **圖片、去背與圖示**：所有圖片與 Logo 鎖定原始長寬比無拉伸裁切；去背元件與 SVG 圖示無洋紅／綠／黑邊光暈；深色頁圖示有清楚 `--badge-border`。
- [ ] **表格與數據紀律**：Slides／Docs 表格皆水平＋垂直雙向置中（無表頭色誤塗全表）；Sheets KPI 卡片等寬對齊、數值／小數／百分比靠右對齊、`=SPARKLINE` 配色統一、圓餅圖無標題佔色、全分頁公式零 `#REF!`/`#DIV/0!`/`#VALUE!`/`#NAME?`/`#N/A`/`#ERROR!`。
- [ ] **講稿與整潔性**：Slides 每頁皆已補齊 `set-notes`；Docs 頁尾置中且字級收斂；暫存備份檔已清理。

**交付時務必附上標準化可點擊 UI URL**：
- **Google Slides**：`https://docs.google.com/presentation/d/<PRES_ID>/edit`（指定單頁：`#slide=id.<SLIDE_ID>`）
- **Google Docs**：一律透過 `gdocs readonly get-url <DOC_ID> [--tab <TAB_ID>]` 取得驗證後的 `https://docs.google.com/document/d/<DOC_ID>/edit`（禁止手拼錨點）
- **Google Sheets**：`https://docs.google.com/spreadsheets/d/<SPREADSHEET_ID>/edit`（指定分頁：`#gid=<SHEET_ID>`）

### 階段 6｜樣張定稿與體系擴充
- Slides 樣張確認滿意後，鎖定同一組 Design Tokens 擴充為完整簡報（超過 15 張圖片用斷點續傳佇列腳本＋座標去重；調整頁序遵循 `reorder-slide` 前移 `target + 1` 規則）。
- 若使用者需同步產出配套文件（Docs）或數據儀表板（Sheets），直接沿用同一套 Style Anchor 與色票建置，形成完整品牌一致的 Google Workspace 視覺套件。
