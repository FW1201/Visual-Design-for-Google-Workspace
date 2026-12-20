# Visual Design for Google Workspace

> 結合 **Gemini DemoLab 去樣板美學**、**WCAG 2.1 AA 三層色票體系**、**Nano Banana 視覺元件嵌入與零黑邊本機去背**、**52 款純向量 SVG 線性圖示與抽象流程視覺化**，專為 **Google Slides、Google Docs、Google Sheets** 打造的體系級 AI Agent 視覺設計與排版插件（`v2.1.0`）。

---

## 核心特色

- **跨三端統一視覺設計系統與 WCAG 2.1 AA 驗證**：Slides、Docs、Sheets 共享同一套三層色票 Token（圖形強調色 `>= 3:1`、淺底與淡底文字強調色 `>= 4.5:1`、深色畫布專用文字強調色 `>= 4.5:1`），並內建 `cutout_png.py contrast` 程式化驗算自訂品牌色。
- **強制人工確認閘門（Outline / Blueprint First）＋ 安全治理**：動工前先盤點使用者既有素材與協作留言／公式保護，產出涵蓋文字、空間構圖與素材配置的設計藍圖；確認無誤後，簡報先做 **5 頁代表性樣張定調**，滿意後再擴充為完整簡報。
- **Nano Banana 底圖與零黑邊去背嵌入（免設 `GEMINI_API_KEY`）**：支援內建 `image-generator`（Antigravity）或 `generate_image` 先生成主視覺底圖／文件 Banner 鎖定跨頁風格；前景立體元件搭配「色度去背防撞矩陣（`#FF00FF` / `#00FF00` / `#FFFFFF`）」與本機 `cutout_png.py`，具備透明圖防呆、限域溢色抑制（不傷內部品牌色）與邊緣 RGB 擴散防黑邊。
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

### 1. `cutout_png.py`（素材盤點、WCAG 2.1 對比度驗算與本機去背）
```bash
# 盤點使用者提供的本機圖片（尺寸、長寬比、無透明汙染主色票、邊緣透明率與建議去背色）
python3 skills/visual-design-for-google-workspace/scripts/cutout_png.py inspect \
  --input /path/to/logo_or_photo.png

# 驗算任一組文字色／背景色的 WCAG 2.1 對比度（AA / AAA）
python3 skills/visual-design-for-google-workspace/scripts/cutout_png.py contrast \
  --fg "#1967D2" --bg "#E8F0FE"

# 將純洋紅 (#FF00FF) / 純亮綠 (#00FF00) / 純白底素材轉為零黑邊 RGBA 去背 PNG
# （已透明 PNG 會自動跳過去背僅執行 --trim / --max-dim；若需保留內部同色區可加 --border-only）
python3 skills/visual-design-for-google-workspace/scripts/cutout_png.py remove-bg \
  --input raw_3d_object.jpg \
  --output cutout_3d_object.png \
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
├── plugin.json                                     # Antigravity 插件設定檔（v2.1.0）
├── README.md                                       # 繁體中文安裝與使用手冊
├── LICENSE                                         # Apache-2.0 授權
└── skills/
    └── visual-design-for-google-workspace/
        ├── SKILL.md                                # 核心總控技能、安全治理與六階段工作流
        ├── references/
        │   ├── design-system.md                    # WCAG 2.1 AA 三層色票、字體與色度去背防撞矩陣
        │   ├── gslides-craft.md                    # Google Slides 簡報美編、CJK 預算與防呆工藝
        │   ├── gdocs-craft.md                      # Google Docs 出版級 batch 與 raw 排版工藝
        │   └── gsheets-craft.md                    # Google Sheets 微網格儀表板與 raw-batch 圖表工藝
        └── scripts/
            ├── cutout_png.py                       # 素材盤點、WCAG 對比度驗算與零黑邊去背腳本
            └── svg_icons.py                        # 52 款向量 SVG／零黑邊透明 PNG 圖示產生器
```

---

## 版本紀錄

- **v2.1.0**：
  - 升級 `cutout_png.py`：修復透明 PNG `inspect` 黑色汙染、新增 `border_transparent_pct`／`recommended_chroma_bg`、已透明圖防呆（含 `--force`）、限域溢色抑制與 `--border-only`、透明邊緣 RGB 擴散除黑邊、修正 `--trim` 羽化微塵門檻（`alpha >= 12`）、通用 `--chroma` 邊緣去色混合，並新增 `contrast` WCAG 2.1 子指令。
  - 升級 `svg_icons.py`：改用邊緣色透明底＋`BOX` 下採樣消除黑邊與振鈴、新增 17 款實戰圖示（總計 52 款）與 6 組別名、新增深色模式 `--badge-border`/`--badge-border-width`、`--badge-bg` 別名與批次逐項 `size`／`badge` 相容、修正 `globe` 重複弧線與 SVG 尺寸輸出。
  - 升級設計規範與三端工藝文件：三層 WCAG 2.1 AA 驗證色票與色度防撞矩陣、Slides CJK 欄寬／高度預算與 `raw-batch`/`add-shape`/`add-line`/`reorder-slide` 實戰防呆、Docs `mutate batch` 主流程與 1×1 Callout／垂直置中／防孤行 `raw` 配方、Sheets 均勻微網格與跨分頁圖表／無標題佔色圓餅圖／雙色條件格式／全分頁公式稽核，以及 `SKILL.md` 安全治理與標準化交付 URL 規範。
- **v2.0.0**：整合 Google Slides、Google Docs、Google Sheets 三端視覺設計體系與本機去背／SVG 工具鏈。

---

## 授權

本專案採用 [Apache-2.0 License](LICENSE) 開源授權。
