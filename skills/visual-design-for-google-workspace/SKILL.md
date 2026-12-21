---
name: visual-design-for-google-workspace
description: >-
  體系級 Google Workspace 視覺設計與內容轉譯技能（v2.4），深度整合 Gemini DemoLab 一級來源平行調查與三載體內容蒸餾、開屏格式適配與跨頁反單調排版、Nano Banana 3 原生 4 通道 RGBA 透明直出與四大資產（素材圖／配圖／背景圖／邊框）完整生成管線（搭配 clean-rgba、Copy Pocket 像素對比檢測 check-region 與實色底 remove-bg 降級備援）、52 款純向量 SVG 線性圖示、WCAG 2.1 AA 三層色票驗證，以及 Google Slides、Google Docs、Google Sheets 三端原生製作與全頁 PDF/PNG 視覺 QA。當使用者需要調查歸納主題並設計或美化 Google Slides 簡報、Google Docs 講義／企劃書／報告、Google Sheets 表格／儀表板，或跨三端產出風格一致的 Google Workspace 視覺套件時觸發。
---

# Visual Design for Google Workspace（體系級視覺設計技能 v2.4）

本技能將 **Gemini DemoLab 內容調查蒸餾與去樣板美學**、**Nano Banana 3 原生透明 RGBA 直出與四大資產（素材圖／配圖／背景圖／邊框）生成管線**、**Copy Pocket 像素級對比檢測**、**52 款純向量 SVG 線性圖示庫**、**WCAG 2.1 AA 色票驗證**，與 **Google Workspace 三大工具（`gslides` / `gdocs` / `gsheets`）** 整合為單一設計體系。無論產出簡報、文件或試算表儀表板，皆遵循同一套證據蒸餾紀律、視覺語言、嚴格人工確認閘門、既有檔案安全治理與 PDF／PNG 全頁視覺 QA。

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
| **資料調查與內容蒸餾** | 全載體 | 平行子代理一級來源蒐證、待確認衝突揭露、Slides／Docs／Sheets 三載體蒸餾漏斗、效益導向標題與去 AI 贅詞 | [references/research-and-synthesis.md](references/research-and-synthesis.md) |
| **跨三端共同設計系統** | 全載體 | 三層 WCAG 2.1 AA 色票 Token、開屏格式適配、跨頁反單調節奏、視線導向生圖與 `check-region` 像素對比檢測、52 款 SVG 圖示 | [references/design-system.md](references/design-system.md) |
| **Google Slides 簡報** | `gslides` | `640 pt` 寬版構圖、Z-Sandwich 封面與貼邊出血前景、CJK 欄寬／高度預算、5 頁樣張先行、SVG 流程圖、雙向置中表格與 `raw-batch` | [references/gslides-craft.md](references/gslides-craft.md) |
| **Google Docs 文件** | `gdocs` | 敘事型 Banner vs 工具型直入開屏、`mutate batch` 主流程、中文 `135–145` 行距、`raw` 1×1 Callout 與防孤行標題、雙向置中斑馬紋表 | [references/gdocs-craft.md](references/gdocs-craft.md) |
| **Google Sheets 表格／儀表板** | `gsheets` | 首屏即時工作台（禁高聳裝飾大圖）、`Dashboard`/`Data`/`Calc` 分離、等寬微網格 KPI 卡、`raw-batch` 跨分頁圖表／雙色條件格式、全分頁公式稽核 | [references/gsheets-craft.md](references/gsheets-craft.md) |

---

## 二、體系級共通硬性規範與安全治理（全域適用）

### A. 內容蒸餾與視覺設計硬性紀律
1. **一級來源調查與三載體內容蒸餾（Evidence-First Distillation）**：
   - 若主題需補充外部事實、跨方案比較或最新數據，依 `research-and-synthesis.md` 拆解 3–5 個無重疊子題（長思考模型收斂為 2–3 個），分派平行 `research` 子代理（每代理 8–12 步上限）查證一級來源精確數值、日期與 URL；來源矛盾或查無實證處誠實列為 **「待確認／資料限制」**，絕不猜測捏造。
   - **禁止跨載體原封搬運長文**：Slides 畫布僅放效益導向主標（`<= 20` 字）＋單行證據（`<= 24` 字），完整脈絡與來源 URL 一律寫入 `set-notes`；Docs 首屏放 2 句話高階摘要 Callout＋結構化證據表；Sheets 於 `Data` 保留來源／口徑欄位並由 `Calc` 動態驅動 `Dashboard`。
   - **去 AI 腔調與版面克制**：標題以受眾效益／洞見領航，剔除 `無縫`、`賦能`、`重新定義`、`seamless`、`elevate` 等贅詞與無意義長破折號（使用者原文與金句 100% 保留）；英文小標一律採 **Sentence case**（禁 `ALL CAPS`）；等寬字體僅限真實程式碼／指令區塊（禁止為 KPI 數字引入第三套字體）。
2. **主題導向去樣板設計、開屏適配與反單調節奏（Anti-Slop & Pacing）**：
   - 遵從使用者指定色系或從使用者 Logo／照片以 `cutout_png.py inspect` 取色；否則依主題本質推導配色，避開預設米色＋陶土紅或深灰＋霓虹紫。
   - **三層色票分離＋WCAG 2.1 AA（`>= 4.5:1`）**：亮色圖形強調色（如 `#4285F4`、`#FBBC04`）僅限色條／圖表／框線；淺底、淡底與深底文字一律使用 `design-system.md` 驗證色票，或以 `cutout_png.py contrast --fg "#..." --bg "#..."` 驗算通過。
   - **開屏格式適配與跨頁反單調**：Slides 封面值得滿版主視覺（支援 Z-Sandwich 夾層標題與貼邊出血前景），且連續兩頁絕不重複相同卡片網格；Docs 企劃／講義配 `4:1` Banner，純工具 SOP／速查表則省去大圖直入正題；Sheets `Dashboard` 首屏永遠是緊湊標題列＋即時 KPI 卡。
   - 最多 **2 套字體**（繁體中文推薦 `Noto Sans TC` ＋ 英文數字 `Roboto`）；禁止無意義 `01 / 05` 裝飾標籤、無意義膠囊 badge 與巢狀卡片外框。
3. **使用者視覺素材盤點與納入**：
   - 動工前主動詢問並盤點使用者現有素材（Logo、產品照、截圖、圖表、品牌參考圖）。
   - 對本機圖檔執行 `scripts/cutout_png.py inspect` 取得尺寸、長寬比、透明比例、無透明汙染主色與 `recommended_chroma_bg`，並以 `read_file` 目視檢視。
4. **Nano Banana 3 原生透明直出與四大資產生成機制（素材圖／配圖／背景圖／邊框）**：
   - 一律使用內建 **`image-generator`** subagent（Antigravity Nano Banana 3）或執行環境內建 **`generate_image`** 工具（**免設外部 `GEMINI_API_KEY`**；若走官方 `google-genai` API 則帶 `response_format: { background: "transparent" | "opaque", mime_type: "image/png" }`）。
   - **原生 RGBA 透明直出優先（不再預設使用洋紅去背）**：生成**去背素材圖／物件**與**景深邊框／貼邊飾邊**時，直接於 Prompt 指定 `isolated on a native transparent background, no solid backdrop, no checkerboard, no drop shadow` 直出 4 通道 RGBA 透明 PNG，先以 `cutout_png.py inspect` 核對真實 Alpha 通道（切勿被預覽白底誤導），再跑 **`cutout_png.py clean-rgba`** 除孤立微塵與做 3px RGB 邊緣防黑暈（獨立物件加 `--trim`，全幅 `16:9` 景深邊框**不加 `--trim`**，對側角落可加 `--flip-x`）。
   - **背景圖與配圖分流（Opaque）＋ Copy Pocket 像素驗收**：**滿版背景底圖（`z-scene`）**保留直達頁底的純淨 Copy Pocket，並以 **`cutout_png.py check-region --strict`** 驗收像素對比與背景平靜度；**內容配圖／Docs `4:1` 橫幅**按實際版面比例生成並鎖定長寬比置入。
   - **色度去背僅作降級備援（Fallback Only）**：僅當處理使用者提供的實色底 JPG／Logo，或環境未回傳原生 Alpha（`inspect` 顯示 `has_alpha: false`）時，才降級使用 `design-system.md` §3D 色度防撞矩陣與 `cutout_png.py remove-bg`。
5. **純向量 SVG 線性圖示與抽象流程視覺化**：
   - 涉及抽象概念、步驟流程或系統架構時，優先繪製視覺化流程圖／分層圖取代純文字條列。
   - 透過內建零相依 `scripts/svg_icons.py`（**52 款 preset ＋ 6 組別名**）同步輸出 `.svg` 與 4× 超採樣 `BOX` 下採樣零黑邊 `.png`（深色頁加 `--badge-border`）。
6. **表格預設上下左右雙向置中（Mandatory Default）**：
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

### 階段 1｜需求對焦、資料調查歸納與素材盤點
1. 確認目標載體（Slides / Docs / Sheets 或多檔組合）、受眾、開屏適配型態（敘事型 vs 即時工具型）、規模與風格方向（若為既有檔案，先完成中繼資料安全盤點）。
2. **資料調查與三載體蒸餾**：若使用者已提供完整原文／數據則直接結構化萃取（100% 保留原文金句與關鍵數字）；若需外部調研或跨方案比較，依 [references/research-and-synthesis.md](references/research-and-synthesis.md) 執行平行一級來源查核、整理精確數據與 URL，並標註任何 **「待確認／資料限制」** 事項。
3. 盤點使用者提供的 Logo、截圖或原始資料（CSV／Markdown／既有檔案 ID）；本機圖片執行：
   ```bash
   python3 <skill_dir>/scripts/cutout_png.py inspect --input "<檔案路徑>"
   ```
4. 確立媒材契合的 **Style Anchor** 與經 `cutout_png.py contrast` 驗證過的 **Design Tokens**。

### 階段 2｜設計藍圖與大綱規劃（人工確認閘門）
依載體輸出經蒸餾後的具體藍圖（若有來源數據衝突，同步列出「待確認事項」請使用者拍板）並**暫停等待使用者確認**：
- **Slides**：完整架構配當（確保跨頁版型交替不重複）＋ **5 頁代表性樣張**詳細大綱（效益導向精簡文字、寬版構圖、SVG 圖示／流程圖、底圖 Copy Pocket 與去背對位規劃、含一級來源引用的講者備忘錄）。
- **Docs**：開屏模式判準（敘事型 `4:1` Banner＋2 句話摘要 Callout vs 工具型直入標題表）、文件結構樹（分頁／無頁模式、Named Styles 字級與色票表、證據比較表與多 Tab 規劃）。
- **Sheets**：分頁架構（`Dashboard` ＋ `Data`［含來源與口徑欄］＋ `Calc`）、首屏即時等寬微網格 KPI 卡片指標、跨分頁原生圖表種類與配色、條件格式雙色規則、資料驗證與欄位對齊表。

### 階段 3｜視覺資產產出（Nano Banana 3 原生透明直出 ＋ Copy Pocket 像素驗收 ＋ SVG 圖示）
所有中繼處理資產統一存於 `/tmp/workspace_visual_assets/`：
1. **背景底圖與配圖（Opaque）**：呼叫 `image-generator`（或 `generate_image`）以 2–3 句視線導向 Prompt 先產出主視覺（封面底圖／文件橫幅），以 `read_file` 目視檢視並對預定文字框座標執行 **Copy Pocket 像素級對比驗收**：
   ```bash
   python3 <skill_dir>/scripts/cutout_png.py check-region \
     --image "<底圖實際路徑>" --fg "#202124" --rect "44,106,428,186" --canvas "720,405" --font-size 15 --strict
   ```
   （**注意**：`image-generator` 預設將成品存於目前對話的 Artifact 目錄，後續指令請直接讀取它回傳的實際絕對路徑。）
2. **原生透明物件與景深邊框（Native RGBA 直出 → `inspect` → `clean-rgba`）**：鎖定與底圖相同的相機仰角與光源，Prompt 指定原生透明背景直出 4 通道 PNG；先用 `inspect` 確認 `has_alpha: true` 與 `border_transparent_pct > 50%`，再執行 `clean-rgba`（獨立物件加 `--trim`，全幅 `16:9` 景深邊框不加 `--trim`，對側角落可加 `--flip-x`）：
   ```bash
   python3 <skill_dir>/scripts/cutout_png.py clean-rgba \
     --input "<原生透明PNG路徑>" \
     --output "/tmp/workspace_visual_assets/object_clean.png" \
     --trim --pad 4 --max-dim 1400 --strict
   ```
   （僅當處理使用者實色底圖檔或 `inspect` 回報無 Alpha 時，才降級改跑 `cutout_png.py remove-bg`。）
3. **批次產出主題色系 SVG 與零黑邊透明 PNG 圖示**：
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

- [ ] **字體與像素級對比度**：全檔 `<= 2` 套字體（等寬字體僅限程式碼／指令區塊）；所有淺底／淡底／深底文字達 WCAG 2.1 AA（`>= 4.5:1`），生成底圖上的文字區通過 `cutout_png.py check-region`（含底部 30% 最後一行無地平線／暗影碰撞）。
- [ ] **排版節奏、文案與 CJK 折行**：連續頁面版型有意識交替不單調；標題以效益／洞見領航、無 AI 空泛贅詞與 `ALL CAPS` 裝飾小標；無文字溢出卡片底邊（Slides 卡片底留白 `>= 12 pt`）、無孤字折行或頁尾孤行標題、無 `01 / 05` 標籤與巢狀卡片框。
- [ ] **圖片、透視去背與圖示**：所有圖片與 Logo 鎖定原始長寬比無拉伸裁切；去背元件與底圖仰角／光源一致無浮空貼紙感，且與 SVG 圖示皆無洋紅／綠／黑邊光暈；深色頁圖示有清楚 `--badge-border`。
- [ ] **表格與數據溯源紀律**：Slides／Docs 表格皆水平＋垂直雙向置中（無表頭色誤塗全表）；Sheets 首屏無高聳裝飾圖擋住 KPI、卡片等寬對齊、數值／小數／百分比靠右對齊、`=SPARKLINE` 配色統一、圓餅圖無標題佔色、全分頁公式零 `#REF!`/`#DIV/0!`/`#VALUE!`/`#NAME?`/`#N/A`/`#ERROR!`。
- [ ] **講稿引用與整潔性**：Slides 每頁皆已補齊 `set-notes`（含完整脈絡與一級來源連結）；未決數據衝突已誠實標示；Docs 頁尾置中且字級收斂；暫存備份檔已清理。

**交付時務必附上標準化可點擊 UI URL**：
- **Google Slides**：`https://docs.google.com/presentation/d/<PRES_ID>/edit`（指定單頁：`#slide=id.<SLIDE_ID>`）
- **Google Docs**：一律透過 `gdocs readonly get-url <DOC_ID> [--tab <TAB_ID>]` 取得驗證後的 `https://docs.google.com/document/d/<DOC_ID>/edit`（禁止手拼錨點）
- **Google Sheets**：`https://docs.google.com/spreadsheets/d/<SPREADSHEET_ID>/edit`（指定分頁：`#gid=<SHEET_ID>`）

### 階段 6｜樣張定稿與體系擴充
- Slides 樣張確認滿意後，鎖定同一組 Design Tokens 擴充為完整簡報（超過 15 張圖片用斷點續傳佇列腳本＋座標去重；調整頁序遵循 `reorder-slide` 前移 `target + 1` 規則）。
- 若使用者需同步產出配套文件（Docs）或數據儀表板（Sheets），直接沿用同一套 Style Anchor 與色票建置，形成完整品牌一致的 Google Workspace 視覺套件。
