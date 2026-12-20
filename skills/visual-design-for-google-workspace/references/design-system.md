# 跨 Google Workspace 視覺設計系統（Design System v2.1）

本規範確保同一專案下的 **Google Slides（簡報）、Google Docs（文件）與 Google Sheets（試算表／儀表板）** 具備一致的品牌語言、經數學驗證的 WCAG 2.1 AA 對比度、無色邊去背素材與去樣板美學。

---

## 1. 經 WCAG 2.1 AA 驗證的主題色票體系（三層分離）

> **嚴禁混用圖形強調色與文字強調色**：亮色品牌色（如 `#4285F4`、`#FBBC04`、`#34A853`、`#0284C7`）在白底或淡底上僅能用於色條、圖表填色、卡片框線或圖示描邊（UI 框線／圖示須達 `>= 3:1`；極淺亮黃 `#FBBC04` 僅 `1.71:1`，限裝飾色條／圖表填色，文字與獨立框線請改用 `#9A5000`），**絕不可直接作為淺底正文／標題文字**。所有淺底／淡底文字與標題一律採用下方經雙重驗證（`>= 4.5:1`）的文字強調色。

### 1A. 五大推薦主題：基礎畫布與文字強調色（全部通過淺色主畫布 ＋ 輔助淡色面雙重 `>= 4.5:1`）

| 風格方向 | 深色主基調 | 淺色畫布 / 輔助色面 | 主文字（淺底 / 深底） | 圖形／邊框強調色（`>= 3:1`，限色條／圖表／框線） | 淺底與淡底文字／標題強調色（`>= 4.5:1`，雙面驗證） |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Google 教育訓練四色**（教育／工作坊） | `#202124` | `#FFFFFF` / `#F8F9FA`（輔 `#F1F3F4`） | `#202124` / `#FFFFFF`（次 `#5F6368`） | 藍 `#4285F4`、紅 `#EA4335`、綠 `#34A853`（黃 `#FBBC04` 僅限圖表填色／寬色條，文字與細框改 `#9A5000`） | 藍 `#1967D2` / `#174EA6`（配淡底 `#E8F0FE`）、紅 `#C5221F`（配 `#FCE8E6`）、琥珀 `#9A5000`（配 `#FEF7E0`）、綠 `#137333`（配 `#E6F4EA`） |
| **建築冷灰 × 鈷藍**（科技／B2B／產品發表） | `#0F172A` | `#F4F6F9` / `#E6ECF5` | `#111827` / `#F8FAFC` | `#2563EB`（輔 `#0284C7`，`3.75:1`） | 主 `#1D4ED8`（5.64:1+）、輔 `#0369A1`（5.00:1+） |
| **深林墨綠 × 暖白**（永續／人文／品牌） | `#132A23` | `#F7F8F5` / `#E5ECE8` | `#16241F` / `#F5F7F4` | `#B45309`（`4.75:1`，輔 `#15803D`） | 琥珀 `#92400E`（5.91:1+）、森林綠 `#166534`（5.94:1+） |
| **炭黑畫廊 × 朱紅**（設計／創意／策略） | `#141416` | `#FAFAFA` / `#EFEFF1` | `#141416` / `#FFFFFF` | `#DC2626`（輔 `#71717A`） | 朱紅 `#B91C1C`（5.63:1+）、中性灰 `#52525B`（6.73:1+） |
| **深海靛藍 × 冰銀**（金融／研究／儀表板） | `#0C2340` | `#F5F8FC` / `#E4EEF8` | `#0F1E33` / `#FFFFFF` | `#0284C7`（輔 `#0D9488`） | 海藍 `#0369A1`（5.05:1+）、青綠 `#0F766E`（4.66:1+） |

### 1B. 深色畫布專用文字強調色（Dark-Canvas Text Accents，`>= 4.5:1` 於 `#202124`／`#0F172A` 等深底）

深色轉場頁、深色封面或深色 KPI 區塊，**不可直接沿用深藍 `#1967D2` 或深綠 `#137333`**（在深底上會嚴重失明），請切換為高明度柔和強調色：

| 語意角色 | 深底文字／圖示色 | 搭配深色圖示徽章底色 ＋ 邊框（`svg_icons.py`） | 對比度（於 `#202124`） |
| :--- | :--- | :--- | :--- |
| **主強調藍** | `#8AB4F8` | `--badge-bg "#2D3138" --badge-border "#5F6368"` | `7.64:1` (AAA) |
| **警示／重點紅** | `#F28B82` | `--badge-bg "#3C2626" --badge-border "#6E4242"` | `6.74:1` (AA+) |
| **亮點／提醒黃** | `#FDD663` | `--badge-bg "#3B321C" --badge-border "#6E5B2E"` | `11.48:1` (AAA) |
| **正向／完成綠** | `#81C995` | `--badge-bg "#213628" --badge-border "#3E664B"` | `8.22:1` (AAA) |
| **次要說明灰** | `#BDC1C6` | — | `8.90:1` (AAA) |

### 1C. 自訂品牌取色與程式化對比度驗證

若使用者提供品牌 Logo、活動主視覺或產品照，先用 `cutout_png.py inspect` 讀取主色（自動排除透明像素汙染），再對每一組自訂文字色／背景色執行程式化 WCAG 2.1 驗算，確認 `wcag_aa_normal: true`（`>= 4.5:1`）：

```bash
python3 <skill_dir>/scripts/cutout_png.py contrast --fg "#1967D2" --bg "#E8F0FE"
```

---

## 2. 跨三端字體與層級規範

- **字體上限**：整套專案最多 **2 套字體**（繁體中文首選 `Noto Sans TC`，搭配英文／數據 `Roboto` 或 `Montserrat`）。
- **三端字級對照表**：

| 層級 | Google Slides (`720×405pt`) | Google Docs (A4 / Pageless) | Google Sheets (Dashboard / Table) |
| :--- | :--- | :--- | :--- |
| **封面主標 / 儀表板標題** | `38–46 pt` Bold | `24–28 pt` Bold (`TITLE`) | `18–20 pt` Bold |
| **章節標題 / H1** | `24–28 pt` Bold | `18 pt` Bold (`HEADING_1`) | `13–14 pt` Bold（區塊標題） |
| **卡片／段落小標 / H2** | `16–19 pt` Bold | `14 pt` Bold (`HEADING_2`) | `11–12 pt` Bold（表頭） |
| **主要內文 / 數據格** | `13–15 pt` Regular | `11 pt` Regular（行距 `135–145`） | `10–11 pt` Regular（KPI 數字 `22–28 pt` Bold） |
| **註腳／來源／圖說** | `11–12 pt` Muted | `9–10 pt` Muted | `9–10 pt` Muted |

---

## 3. Nano Banana 元件嵌入、色度去背防撞矩陣與風格鎖定

1. **內建生圖工具（免設外部 `GEMINI_API_KEY`）**：
   - 在 Antigravity 環境使用內建 **`image-generator`** subagent（由 Nano Banana 驅動）；在提供 **`generate_image`** 工具的環境則直接呼叫 `generate_image`。兩者皆無需設定外部 `GEMINI_API_KEY`。
2. **Style Anchor（風格錨點句）＋ 主視覺先行（Anchor Plate First）**：
   - 階段 1 用 1 句英文定義全套視覺的媒材、光線方向、質感、色盤與留白原則，跨 Slides 底圖、Docs 封面 Banner、去背 3D 元件全部共用。
   - 先產出第 1 張主視覺（封面底圖或文件橫幅），以 `read_file` 驗收留白區（Copy Pocket）純淨無雜物且無文字（Prompt 必加 `no text, no letters, no watermark`），再以該圖路徑作為後續生圖參考。
3. **色度去背防撞矩陣（Chroma Screen Exclusion Matrix）**：
   - 生成獨立 3D 元件或插圖時，要求主體居中、四邊留足 `>= 15%` 安全邊距、無地板陰影、無文字。
   - 先依主體顏色查下表（或直接參考 `cutout_png.py inspect` 輸出的 `recommended_chroma_bg`），避開主體與幕布撞色：

| 去背幕布色 | 最佳適用主體（Best For） | 絕對禁止主體色（Must Exclude） | 封閉鏤空處理 | `cutout_png.py remove-bg` 建議參數 |
| :--- | :--- | :--- | :--- | :--- |
| **純洋紅 `#FF00FF`**（預設首選） | 含白、灰、藍、紅、黃、綠的主體（如 Google 四色、森林綠、科技藍、3D 陶瓷白） | **紫色、洋紅、桃紅、靛紫**（如 `#9333EA`、`#EC4899`） | 自動全域穿透封閉環形鏤空＋邊緣區限域溢色抑制（不傷害內部深藍／靛色） | `--tolerance 78 --feather 0.8 --trim --max-dim 1400` |
| **純亮綠 `#00FF00`** | 含紫、洋紅、粉紅、白、橘、藍的淺色或彩色主體 | **綠色、青色、薄荷綠、深林墨綠**（如 `#34A853`、`#132A23`、`#0F766E`） | 自動全域穿透封閉鏤空＋限域溢色抑制（內部深林綠不再被誤傷） | `--tolerance 78 --feather 0.8 --trim --max-dim 1400` |
| **純白 `#FFFFFF`** | 同時含紫紅與綠的深色／高飽和主體（且無白色外框） | **白色、淺灰、銀色、亮高光物體** | 預設僅採外緣連通 Flood-fill（保護內部白色），若需去內部孔洞才加 `--chroma` | `--bg-color "#FFFFFF" --tolerance 32 --feather 0.8 --trim --max-dim 1400` |

   - **特殊情境處理**：
     - **已透明 PNG 防呆**：若使用者提供的 Logo 已是去背 PNG（`border_transparent_pct > 50%`），`cutout_png.py remove-bg --bg-color auto` 會自動跳過去背、僅執行 `--trim`／`--max-dim` 與邊緣 RGB 擴散防黑邊（除非明確傳 `--force`）。
     - **保留內部同色區域**：若主體內部有故意保留的洋紅或綠色區塊，可加上 `--border-only` 改採外緣連通去背，只移除外圍幕布。
     - **三色全撞（同時含白、紫紅、綠）**：優先改採滿版融合底圖（非去背疊加），或依 `inspect` 的 `recommended_chroma_bg` 選碰撞比例最低者搭配 `--border-only`。
4. **純向量 SVG 線性圖示統一管線（`svg_icons.py`）**：
   - 內建 **52 款**教學、工程與商務線性圖示 preset（含 `camera`、`swarm`、`terminal`、`question`、`chart`、`calendar`、`clock`、`mail`、`warning`、`info`、`table`、`pencil`、`folder`、`upload`、`download`、`link`、`settings` 等）＋ **6 組常用別名**（`sheets→sheet`、`video→film`、`qrcode→qr`、`lightbulb→bulb`、`docs→doc`、`gear→harness`）。
   - 採 4× 超採樣＋`BOX` 下採樣與邊緣色透明底，**徹底消除 Lanczos 振鈴與深色光暈**；深色頁面請加上 `--badge-border "#5F6368" --badge-border-width 1.0` 維持徽章辨識度。
   - **單張產出指令（`render` 子命令）**：
     ```bash
     python3 <skill_dir>/scripts/svg_icons.py render \
       --preset swarm --color "#8AB4F8" --badge-bg "#2D3138" \
       --badge-border "#5F6368" --badge-border-width 1.0 --size 256 --out /tmp/workspace_visual_assets/icon_swarm
     ```
   - 批次 manifest（`batch` 子命令）同時相容 `"badge_bg"` 與 `"badge"`、支援逐項 `"size"`、`"badge_border"`、`"badge_border_width"`。

---

## 4. 全域 Anti-Slop 去雜訊清單

- [ ] 無 `01 / 05`、`SECTION A` 等無意義裝飾性 eyebrow 標籤或非互動膠囊 badge。
- [ ] 無卡片套卡片的巢狀邊框（card-in-card cages）；以留白、淺色面塊或 `1pt` 細線建立層次。
- [ ] 無空泛形容詞與無意義破折號（保留使用者原文）。
- [ ] 所有淺底／淡底／深底文字皆通過 WCAG 2.1 AA（`>= 4.5:1`），未誤將圖形強調色（如 `#FBBC04`、`#4285F4`）當淺底內文。
- [ ] 所有資訊型表格皆完成**水平置中（`CENTER`）＋垂直置中（`MIDDLE`）**（Sheets 純數值／金額／百分比欄採垂直置中＋水平靠右）。
- [ ] 所有去背素材與 SVG 圖示皆無洋紅／綠／黑邊光暈，且保持原始長寬比無拉伸裁切。
- [ ] 所有產出檔案皆經由 PDF / PNG（或縮圖）匯出並以 `read_file` 逐頁目視驗收通過。
