# Visual Design for Google Workspace

> 結合 **Gemini DemoLab 去樣板美學**、**Nano Banana 視覺元件嵌入與本機去背**、**純向量 SVG 線性圖示與抽象流程視覺化**，專為 **Google Slides、Google Docs、Google Sheets** 打造的體系級 AI Agent 視覺設計與排版插件。

---

## 核心特色

- **跨三端統一視覺設計系統**：無論是簡報（Slides）、文件（Docs）或數據儀表板（Sheets），皆共享同一套配色 Token、字體層級與風格錨點（Style Anchor），告別「每份檔案風格各自為政」的拼湊感。
- **強制人工確認閘門（Outline / Blueprint First）**：動工前先盤點使用者既有素材（Logo、截圖、照片、資料表），產出涵蓋文字、空間構圖與素材配置的設計藍圖；確認無誤後，簡報先做 **5 頁代表性樣張定調**，滿意後再擴充為完整簡報。
- **Nano Banana 底圖與去背元件嵌入（免設 `GEMINI_API_KEY`）**：採用內建 `image-generator` 先生成主視覺底圖／文件 Banner 鎖定跨頁風格，前景立體元件搭配純洋紅／純綠高色距底色與本機 `cutout_png.py` 腳本，自動穿透封閉環形鏤空並抑制邊緣溢色。
- **純 Python 向量 SVG 圖示庫＋抽象流程視覺化**：內建 `svg_icons.py`（35 款教學與科技線性圖示 preset，零額外系統相依，同步輸出 `.svg` 與 4× 超採樣透明底 `.png`），將抽象概念與多步驟流程轉化為清晰的原生架構圖與流程圖。
- **表格預設雙向置中＋寬版精簡紀律**：Slides 與 Docs 表格預設**水平置中（`CENTER`）＋垂直置中（`MIDDLE`）**；簡報採 `640 pt` 寬版展開與單行精煉短句，將詳細口語講稿移至講者備忘錄。
- **全頁 PDF / PNG 視覺 QA 閉環**：三端皆透過原生 CLI 匯出 PDF／PNG 並逐頁目視檢查（無折行重疊、無去背色邊、對比度達 WCAG AA、試算表公式零錯誤）後再交付。

---

## 三端美編覆蓋範圍

| 載體 | 對應插件 | 核心美編能力 |
| :--- | :--- | :--- |
| **Google Slides** | `gslides` | 滿版封面底圖、3D 去背前景 Z-order 疊合、SVG 圖示流程圖、雙向置中比較表、`640 pt` 寬版精簡排版、循序上傳斷點續傳與 PDF 轉 PNG 全頁驗收 |
| **Google Docs** | `gdocs` | 文件級 Named Styles 字體與色票統一、Nano Banana 頁首橫幅 Banner 與去背插圖嵌入、1×1 表格模擬 Callout 資訊盒、雙向置中斑馬紋表格、多分頁（Tabs）手冊結構與留言保護 |
| **Google Sheets** | `gsheets` | `Dashboard` / `Data` / `Calc` 分頁分離、隱藏格線儀表板畫布、頂部強調色 KPI 卡片列、`=SPARKLINE` 走勢圖、主題配色原生圖表、條件格式狀態標籤與公式零錯誤稽核 |

---

## 安裝方式

### 前置需求
1. 已於 Antigravity 安裝並登入以下 Google Workspace 插件（依您需要的載體啟用）：
   - `gslides`（Google Slides）
   - `gdocs`（Google Docs）
   - `gsheets`（Google Sheets）
2. 本機具備 **Python 3**（含 `Pillow`、`NumPy`）以執行本機去背與 SVG 圖示腳本；建議安裝 `poppler`（提供 `pdftoppm` 進行 PDF 轉 PNG 視覺 QA）：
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
分出 Dashboard 與 Data 兩個分頁，Dashboard 隱藏格線，頂部放 4 張 KPI 卡片（綁定動態公式），
搭配 2 張同色系原生圖表，狀態欄加上條件格式色塊，完成後匯出圖片驗收版面。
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

### 1. `cutout_png.py`（素材盤點與本機色度去背）
```bash
# 盤點使用者提供的本機圖片（尺寸、長寬比、主色票、透明通道）
python3 skills/visual-design-for-google-workspace/scripts/cutout_png.py inspect \
  --input /path/to/logo_or_photo.png

# 將純洋紅 (#FF00FF) / 純亮綠 (#00FF00) / 純白底素材轉為乾淨 RGBA 去背 PNG
python3 skills/visual-design-for-google-workspace/scripts/cutout_png.py remove-bg \
  --input raw_3d_object.jpg \
  --output cutout_3d_object.png \
  --tolerance 78 --feather 0.8 --trim --max-dim 1400
```

### 2. `svg_icons.py`（35 款純向量線性圖示產生器）
```bash
# 列出所有 35 款內建圖示 preset
python3 skills/visual-design-for-google-workspace/scripts/svg_icons.py list

# 單張輸出 .svg 與 4× 超採樣透明 .png
python3 skills/visual-design-for-google-workspace/scripts/svg_icons.py render \
  --preset database --color "#1E8E3E" --badge "#E6F4EA" --out icons/ic_db

# 依 JSON 清單批次輸出整套同色系圖示
python3 skills/visual-design-for-google-workspace/scripts/svg_icons.py batch \
  --manifest icons_manifest.json --out-dir icons/ --size 256
```

---

## 專案目錄結構

```text
Visual-Design-for-Google-Workspace/
├── plugin.json                                     # Antigravity 插件設定檔
├── README.md                                       # 繁體中文安裝與使用手冊
├── LICENSE                                         # Apache-2.0 授權
└── skills/
    └── visual-design-for-google-workspace/
        ├── SKILL.md                                # 核心總控技能與六階段工作流
        ├── references/
        │   ├── design-system.md                    # 跨三端統一色票、字體與 Nano Banana 嵌入規範
        │   ├── gslides-craft.md                    # Google Slides 簡報美編與防呆工藝
        │   ├── gdocs-craft.md                      # Google Docs 文件美編與出版排版工藝
        │   └── gsheets-craft.md                    # Google Sheets 數據表與儀表板工藝
        └── scripts/
            ├── cutout_png.py                       # 素材盤點與本機色度／實底去背腳本
            └── svg_icons.py                        # 35 款向量 SVG／透明 PNG 圖示產生器
```

---

## 授權

本專案採用 [Apache-2.0 License](LICENSE) 開源授權。
