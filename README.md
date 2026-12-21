# Visual Design for Google Workspace

> 深度整合 **Gemini DemoLab 一級來源調查蒸餾與去樣板美學**、**WCAG 2.1 AA 三層色票與像素級 Copy Pocket 對比檢測**、**Nano Banana 3 原生透明 RGBA 直出與四大資產（素材圖／配圖／背景圖／邊框）管線**、**52 款純向量 SVG 線性圖示與抽象流程視覺化**，專為 **Google Slides、Google Docs、Google Sheets** 打造的體系級 AI Agent 視覺設計與內容轉譯插件（`v2.4.0`）。

---

## 實戰成果預覽（Showcase：AI Agent 在臺灣教育的實際應用）

以下三平台完整範本皆由本技能（`v2.3.0`）**全自動原生建置並通過 PDF／PNG 視覺 QA**，共享同一套經 WCAG 2.1 AA 驗證的 **「深林墨綠 × 暖白」設計系統**與同一組 **Nano Banana Style Anchor**：

### 1. Google Slides｜6 頁精裝簡報範本（六大非樣板版型 × 去背 3D 元件 × SVG 流程圖）
> 涵蓋：`cutout_png.py check-region` 像素對比驗收通過之滿版封面（`13.71:1`、`bg_luma_std: 0.031`）、純洋紅 `#FF00FF` 零黑邊去背 3D 雕塑、640pt 寬版三列、4 節點 SVG 橫向流程圖、雙向置中斑馬紋比較表、非對稱左文右圖舞台與深色聚焦結尾頁（全頁補齊 `set-notes` 講稿）。

![Google Slides 精裝簡報封面特寫](assets/showcase/slides_cover_hero.png)

![Google Slides 六頁非樣板全覽](assets/showcase/slides_showcase_grid.png)

### 2. Google Docs｜A4 出版級教學導入指南（4:1 橫幅 × 雙語意 Callout × 雙向置中斑馬紋表）
> 涵蓋：`mutate batch` 主流程（`--auto-fit-tables=false` 鎖定 CJK 欄寬）、同 Style Anchor 的 `4:1` Nano Banana 寬幅橫幅、`raw` 左色條 Callout（森綠核心摘要＋琥珀資安紅線與資料口徑限制）、標題防孤行保護（`keepWithNext`）與兩頁零斷表平衡排版。

![Google Docs 出版級雙頁排版展示](assets/showcase/docs_showcase_spread.png)

### 3. Google Sheets｜跨學制教學試點成效儀表板（微網格 KPI × 跨分頁雙圖表 × 雙色條件格式）
> 涵蓋：`Dashboard` / `Data` / `Calc` 分離架構、隱藏格線 13 欄均勻微網格、首屏 4 張等寬動態公式 KPI 卡＋`=SPARKLINE`、6 字內零折行橫向 `BAR` 圖表、套用品牌 `themeColors` 且排除表頭佔色的甜甜圈圖、WCAG AA 雙色條件格式狀態標籤，並通過全分頁公式零錯誤稽核。

![Google Sheets 視覺化數據儀表板展示](assets/showcase/sheets_dashboard_showcase.png)

---

## 核心特色

- **一級來源平行調查與三載體內容蒸餾漏斗（`v2.3` 新增）**：汲取 `demolab/deep-research` 精髓，複雜主題自動拆解無重疊子題平行查證一級來源（精確數據、日期、URL）並誠實揭露「待確認／資料限制」；再將同一份證據差異化蒸餾為 Slides（效益標題＋單行證據＋`set-notes` 完整引用）、Docs（首屏 2 句話高階摘要 Callout＋結構化證據表）與 Sheets（`Data` 溯源欄 → `Calc` 公式 → `Dashboard` 首屏指標），徹底告別文字牆與空泛 AI 贅詞。
- **開屏格式適配與跨頁反單調空間節奏（`v2.3` 強化）**：導入 *Hero When Earned, Immediate Workspace When Utility* 原則——Slides 封面支援 Z-Sandwich 夾層標題與貼邊出血景深且跨頁版型絕不單調重複；Docs 區分敘事出版型（`4:1` Banner）與高頻工具型（省去大圖直入速查表）；Sheets 首屏永遠維持緊湊標題與即時決策 KPI。
- **跨三端統一視覺設計系統與雙層 WCAG 2.1 AA 驗證**：Slides、Docs、Sheets 共享三層色票 Token，內建 `cutout_png.py contrast`（純色碼驗算）與 **`cutout_png.py check-region`（生成底圖文字框像素級對比、2×3 子格、底部 30% 最後一行地平線防撞與背景平靜度檢測）**。
- **強制人工確認閘門（Outline / Blueprint First）＋ 安全治理**：動工前先盤點使用者既有素材與協作留言／公式保護，產出涵蓋蒸餾文案、空間構圖與素材配置的設計藍圖；確認無誤後，簡報先做 **5 頁代表性樣張定調**，滿意後再擴充為完整簡報。
- **Nano Banana 3 原生透明 RGBA 直出與四大資產管線（`v2.4` 校正，免設 `GEMINI_API_KEY`）**：依官方 `gemini-nano-banana-3` 與 Antigravity 內建 `image-generator` 實機驗證，**去背素材圖／物件與景深邊框全面改採原生 4 通道 RGBA 透明直出**（不再多跑洋紅去背），經 `inspect` 確認真實 Alpha 後以 `cutout_png.py clean-rgba` 除微塵、3px RGB 邊緣防黑暈並精準裁切（獨立物件加 `--trim`，全幅邊框保留原座標不裁切，支援 `--flip-x`）；**背景圖與配圖**採不透明滿幅並跑 `check-region` 像素對比驗收；色度去背（`remove-bg`）退居使用者實色底圖檔或非原生透明環境的降級備援。
- **52 款純 Python 向量 SVG 圖示庫＋抽象流程視覺化**：內建 `svg_icons.py`（**52 款**教學、工程與商務線性圖示 preset ＋ **6 組常用別名**，零額外系統相依，採 4× 超採樣 `BOX` 下採樣零黑邊光暈，並支援深色模式 `--badge-border`）。
- **三端深度防呆工藝**：涵蓋 Slides CJK 表格欄寬／卡片高度預算與 `raw-batch` 雙向置中、Docs `mutate batch` 出版級排版（`raw` 1×1 Callout、標題防孤行、中文 `135–145` 行距）、Sheets 均勻微網格 KPI 卡片、跨分頁 `raw-batch` 原生圖表／圓餅圖與全分頁公式零錯誤稽核。
- **全頁 PDF / PNG 視覺 QA 閉環**：三端皆透過原生 CLI 匯出全頁 PDF／PNG（無 `pdftoppm` 時自動切換單頁 PNG／縮圖 Fallback）並逐頁目視檢查後再交付標準化線上連結。

---

## 三端美編覆蓋範圍

| 載體 | 對應插件 | 核心美編能力 |
| :--- | :--- | :--- |
| **Google Slides** | `gslides` | 滿版封面底圖、3D 去背前景 Z-order 疊合、SVG 圖示流程圖（`add-shape`＋`style-shape`）、CJK 寬度預算與 `raw-batch` 雙向置中表格、長寬比鎖定、座標去重斷點續傳、強制 `set-notes` 與全頁視覺 QA |
| **Google Docs** | `gdocs` | `mutate batch` 主流程、Named Styles 與中文 `135–145` 行距、Nano Banana 封面 Banner（精準 `image_width`）、`raw` 1×1 Callout 資訊盒與防孤行標題、雙向置中斑馬紋表格、多 Tab 手冊結構、留言保護與 `readonly get-url` |
| **Google Sheets** | `gsheets` | `Dashboard` / `Data` / `Calc` 分頁分離、隱藏格線均勻微網格、等寬頂部強調色 KPI 卡片、`=SPARKLINE` 統一／門檻配色、`raw-batch` 跨分頁圖表／無標題佔色圓餅圖／WCAG AA 雙色條件格式、分類資料驗證與全分頁公式零錯誤稽核 |

---

## 安裝方式

### 前置需求
1. 已於 Antigravity 安裝並登入以下 Google Workspace 插件（依您需要的載體啟用）：
   - `gslides`（Google Slides）
   - `gdocs`（Google Docs）
   - `gsheets`（Google Sheets）
2. 本機具備 **Python 3**（含 `Pillow`、`NumPy`）以執行本機去背、對比度驗算與 SVG 圖示腳本；建議安裝 `poppler`（提供 `pdftoppm` 進行全頁 PDF 轉 PNG 視覺 QA）：
   ```bash
   # macOS 範例
   pip3 install pillow numpy
   brew install poppler
   ```

### 方法一：使用 Antigravity CLI 一鍵安裝（推薦）
```bash
agy plugin install https://github.com/FW1201/Visual-Design-for-Google-Workspace
```

### 方法二：手動 Clone 至 Antigravity 全域插件目錄
若本機未設定 `agy` CLI，可直接 clone 至全域插件資料夾，Antigravity 會自動載入並啟用：
```bash
git clone https://github.com/FW1201/Visual-Design-for-Google-Workspace.git \
  ~/.gemini/config/plugins/visual-design-for-google-workspace
```

---

## 使用方式與實戰指令範例

安裝啟用後，在對話中提及 `@[plugin:visual-design-for-google-workspace]` 或直接描述您的簡報／文件／試算表美編需求即可觸發。

### 1. Google Slides 精裝簡報（大綱確認 → 5 頁樣張 → 完整簡報）
```text
我想製作一份 2 小時的教育者研習 Google Slides，主題是「AI 教學工作坊」，
風格採用 Google 教育四色風格，需要放上官方 Logo、SVG 圖示與流程視覺化，表格上下左右置中。
請先產出大綱與排版描述，確認後先做 5 頁代表性樣張。
```

### 2. Google Docs 出版級文件美編
```text
請幫我把這份課程企劃書整理成一份排版精緻的 Google Docs（A4 列印版）：
頂部放一張符合主題色系的 Nano Banana 極簡橫幅 Banner，章節用清晰的 Named Styles，
重點摘要做成 Callout 資訊盒，所有時程與預算表格都做斑馬紋與雙向置中，完成後匯出 PDF 檢查換頁。
```

### 3. Google Sheets 表格設計與 KPI 儀表板
```text
請幫我把這份學生評量 CSV 做成 Google Sheets 視覺化儀表板：
分出 Dashboard、Data 與 Calc 三個分頁，Dashboard 隱藏格線並用均勻微網格排版，
頂部放 4 張等寬 KPI 卡片（綁定動態公式），搭配 2 張跨分頁原生圖表，狀態欄加上 WCAG AA 雙色條件格式，
完成後執行公式稽核並匯出全頁圖片驗收版面。
```

### 4. 跨三端一體化套件（同風格同步交付）
```text
請用同一套「深林墨綠 × 暖白」視覺設計系統，為這次跨領域專題建立：
1) 5 頁教學簡報樣張（Slides）
2) 教師手冊與學生學習單（Docs，分兩個 Tab）
3) 專題進度與評量儀表板（Sheets）
請先盤點我資料夾中的校徽 Logo 與照片，給我整體視覺藍圖確認後再動工。
```

---

## 內建視覺工具腳本

本插件隨附兩支零外部系統相依的 Python 工具腳本，位於 `skills/visual-design-for-google-workspace/scripts/`：

### 1. `cutout_png.py`（素材盤點、WCAG 色碼／底圖像素區對比驗算、原生 RGBA 清理與備援去背）
```bash
# 盤點本機圖片（尺寸、長寬比、真實 Alpha 透明率、無透明汙染主色票與建議備援去背色）
python3 skills/visual-design-for-google-workspace/scripts/cutout_png.py inspect \
  --input /path/to/asset.png

# 驗算任一組文字色／背景色的 WCAG 2.1 對比度（AA / AAA）
python3 skills/visual-design-for-google-workspace/scripts/cutout_png.py contrast \
  --fg "#1967D2" --bg "#E8F0FE"

# 檢測 Nano Banana 生成底圖上預定文字框區域（直接對應 gslides 720×405 座標）的像素級對比度、
# 底部 30% 最後一行地平線防撞與 Copy Pocket 背景平靜度（bg_luma_std <= 0.20）
python3 skills/visual-design-for-google-workspace/scripts/cutout_png.py check-region \
  --image cover_plate.png \
  --fg "#202124" --rect "44,106,428,186" --canvas "720,405" \
  --font-size 15 --strict

# 【主路徑】清理 Nano Banana 3 原生 4 通道透明 RGBA 物件圖（除微塵＋3px RGB 防黑暈＋裁切多餘透明留白）
# （全幅 16:9 景深邊框請省略 --trim 以保留原座標；需水平鏡像至對側角落可加 --flip-x）
python3 skills/visual-design-for-google-workspace/scripts/cutout_png.py clean-rgba \
  --input native_rgba_object.png \
  --output clean_object.png \
  --trim --pad 4 --max-dim 1400 --strict

# 【降級備援】僅用於使用者既有實色底 JPG/Logo 或非原生透明環境的色度去背
python3 skills/visual-design-for-google-workspace/scripts/cutout_png.py remove-bg \
  --input opaque_logo.jpg \
  --output cutout_logo.png \
  --tolerance 78 --feather 0.8 --trim --max-dim 1400
```

### 2. `svg_icons.py`（52 款純向量線性圖示產生器 ＋ 6 組別名）
```bash
# 列出所有 52 款內建圖示 preset（加 --aliases 一併列出別名）
python3 skills/visual-design-for-google-workspace/scripts/svg_icons.py list --aliases

# 單張輸出 .svg 與 4× 超採樣 BOX 下採樣零黑邊 .png（深色模式支援 --badge-border）
python3 skills/visual-design-for-google-workspace/scripts/svg_icons.py render \
  --preset terminal --color "#8AB4F8" \
  --badge-bg "#2D3138" --badge-border "#5F6368" --badge-border-width 1.0 \
  --out icons/ic_terminal_dark

# 依 JSON 清單批次輸出整套同色系圖示（同時支援 badge / badge_bg、badge_border 與逐項 size）
python3 skills/visual-design-for-google-workspace/scripts/svg_icons.py batch \
  --manifest icons_manifest.json --out-dir icons/ --size 256
```

---

## 專案目錄結構

```text
Visual-Design-for-Google-Workspace/
├── plugin.json                                     # Antigravity 插件設定檔（v2.4.0）
├── README.md                                       # 繁體中文安裝、成果預覽與使用手冊
├── LICENSE                                         # Apache-2.0 授權
├── assets/
│   └── showcase/                                   # 三平台實戰成果高解析展示截圖（Slides / Docs / Sheets）
└── skills/
    └── visual-design-for-google-workspace/
        ├── SKILL.md                                # 核心總控技能、安全治理與六階段工作流
        ├── references/
        │   ├── research-and-synthesis.md           # 一級來源平行調查、衝突揭露與三載體內容蒸餾漏斗
        │   ├── design-system.md                    # WCAG 2.1 AA 三層色票、開屏適配、視線導向生圖與去背矩陣
        │   ├── gslides-craft.md                    # Google Slides 簡報美編、Z-Sandwich 景深與防呆工藝
        │   ├── gdocs-craft.md                      # Google Docs 出版級 batch 與 raw 排版工藝
        │   └── gsheets-craft.md                    # Google Sheets 微網格儀表板與 raw-batch 圖表工藝
        └── scripts/
            ├── cutout_png.py                       # 素材盤點、像素級 Copy Pocket 對比檢測與零黑邊去背腳本
            └── svg_icons.py                        # 52 款向量 SVG／零黑邊透明 PNG 圖示產生器
```

---

## 版本紀錄

- **v2.4.0**：
  - **校正 Nano Banana 3 原生透明直出與四大視覺資產（素材圖／配圖／背景圖／邊框）完整機制**：
    - 對照官方 Gemini API（`gemini-nano-banana-3` `v1beta` `background: "transparent"`）與 Antigravity 內建 `image-generator` 實機驗證，將去背物件素材與景深邊框全面改為**原生 4 通道 RGBA 透明 PNG 直出優先**，省去不必要的洋紅幕布去背步驟，並明確記錄「勿信預覽白底、必以 `inspect` 驗證真實 Alpha 通道」防呆鐵律。
    - `cutout_png.py` 新增 **`clean-rgba`** 子指令（移植並向量化 DemoLab 孤立微塵清理＋3px 邊緣 RGB 擴散防黑暈＋獨立物件 `--trim`／全幅邊框保座標／`--flip-x` 水平鏡像），將 `remove-bg` 色度去背防撞矩陣收斂定位為既有實色底圖檔與非原生透明環境的降級備援。
    - 於 `design-system.md` 建立完整的**四大資產生成矩陣（去背素材圖／內容配圖與橫幅／滿版背景底圖／景深邊框與貼邊飾邊）**與對應 Prompt 範本、排障速查表。
  - 新增「AI Agent 在臺灣教育的實際應用」三平台完整實戰範本與 4 張高解析成果展示截圖至 `README.md` 與 `assets/showcase/`。
- **v2.3.0**：
  - **深度汲取 `google-gemini/demolab` 三大模組能力完成最終體系收斂**：
    1. **資料調查與三載體內容蒸餾（新增 `references/research-and-synthesis.md`）**：整合平行子代理一級來源查核（8–12 步預算、尾端止損、誠實揭露「待確認／資料限制」）、Slides／Docs／Sheets 三載體差異化蒸餾漏斗，以及效益領航標題、去 AI 空泛贅詞、英文 Sentence case 與等寬字體限縮紀律。
    2. **開屏格式適配與跨頁反單調排版（升級 `design-system.md` 與三端工藝規範）**：導入 *Hero When Earned, Immediate Workspace When Utility* 開屏判準（Slides Z-Sandwich 夾層封面與貼邊出血前景、Docs 敘事 Banner vs 工具型直入速查、Sheets 首屏即時 KPI 工作台）與跨頁反單調空間節奏律。
    3. **Nano Banana 視線導向生圖與像素級 Copy Pocket 對比檢測（升級 `cutout_png.py`）**：提煉 6 大媒材 Style Anchor 原型、2–3 句視線導向生圖法（底圖直達最後一行的純淨 Copy Pocket＋前景相機仰角與光源鎖定防浮空貼紙感）；`cutout_png.py` 新增 **`check-region`** 子指令（檢測生成底圖文字區的整體中位數、`p15`、2×3 空間子格、底部 30% 最後一行地平線防撞與 `bg_luma_std` 背景平靜度）與 `remove-bg --flip-x` 水平鏡像選項。
- **v2.2.0**：經獨立 Session 端到端實機驗證（Slides + Docs + Sheets），補強 `gslides` 表格底色防螢光筆陷阱（`set-table-cell` vs `style-table-cell`）、`gdocs` `insert-image-from-file` 位置參數與 `style-table` `row_span: 1`／`heading.level` 字串型別防呆、`gsheets` `Sheet1` 省略 `sheetId: 0` 與 `read-all --json` 區塊標頭解析細節，以及 `cutout_png.py` LANCZOS 縮放後二次邊緣 RGB 擴散與純洋紅去背保真。
- **v2.1.0**：
  - 升級 `cutout_png.py`：修復透明 PNG `inspect` 黑色汙染、新增 `border_transparent_pct`／`recommended_chroma_bg`、已透明圖防呆（含 `--force`）、限域溢色抑制與 `--border-only`、透明邊緣 RGB 擴散除黑邊、修正 `--trim` 羽化微塵門檻（`alpha >= 12`）、通用 `--chroma` 邊緣去色混合，並新增 `contrast` WCAG 2.1 子指令。
  - 升級 `svg_icons.py`：改用邊緣色透明底＋`BOX` 下採樣消除黑邊與振鈴、新增 17 款實戰圖示（總計 52 款）與 6 組別名、新增深色模式 `--badge-border`/`--badge-border-width`、`--badge-bg` 別名與批次逐項 `size`／`badge` 相容、修正 `globe` 重複弧線與 SVG 尺寸輸出。
  - 升級設計規範與三端工藝文件：三層 WCAG 2.1 AA 驗證色票與色度防撞矩陣、Slides CJK 欄寬／高度預算與 `raw-batch`/`add-shape`/`add-line`/`reorder-slide` 實戰防呆、Docs `mutate batch` 主流程與 1×1 Callout／垂直置中／防孤行 `raw` 配方、Sheets 均勻微網格與跨分頁圖表／無標題佔色圓餅圖／雙色條件格式／全分頁公式稽核，以及 `SKILL.md` 安全治理與標準化交付 URL 規範。
- **v2.0.0**：整合 Google Slides、Google Docs、Google Sheets 三端視覺設計體系與本機去背／SVG 工具鏈。

---

## 授權

本專案採用 [Apache-2.0 License](LICENSE) 開源授權。
