# 跨 Google Workspace 視覺設計系統（Design System v2.3）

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

## 2. 跨三端字體、開屏格式適配與反單調空間節奏

### 2A. 字體上限、等寬字體限縮與英文 Sentence Case
- **字體上限**：整套專案最多 **2 套字體**（繁體中文首選 `Noto Sans TC`，搭配英文／數據 `Roboto` 或 `Montserrat`）。
- **等寬字體嚴格限縮**：KPI 大數字、百分比與表格數值一律使用主無襯線字體（`Roboto` Bold/Regular），**禁止為數字額外引入第三套等寬字體**；`Roboto Mono` 僅限真實程式碼、CLI 指令或 Prompt 語法區塊。
- **英文 Sentence Case 紀律**：英文小標、圖表軸標籤與表頭一律採 **Sentence case（僅句首與專有名詞大寫）**，禁止全大寫加寬字距的 `ALL CAPS` 裝飾小標。
- **三端字級對照表**：

| 層級 | Google Slides (`720×405pt`) | Google Docs (A4 / Pageless) | Google Sheets (Dashboard / Table) |
| :--- | :--- | :--- | :--- |
| **封面主標 / 儀表板標題** | `38–46 pt` Bold | `24–28 pt` Bold (`TITLE`) | `18–20 pt` Bold |
| **章節標題 / H1** | `24–28 pt` Bold | `18 pt` Bold (`HEADING_1`) | `13–14 pt` Bold（區塊標題） |
| **卡片／段落小標 / H2** | `16–19 pt` Bold | `14 pt` Bold (`HEADING_2`) | `11–12 pt` Bold（表頭） |
| **主要內文 / 數據格** | `13–15 pt` Regular | `11 pt` Regular（行距 `135–145`） | `10–11 pt` Regular（KPI 數字 `22–28 pt` Bold） |
| **註腳／來源／圖說** | `11–12 pt` Muted | `9–10 pt` Muted | `9–10 pt` Muted |

### 2B. 開屏格式適配（Opening Format Fit：Hero When Earned, Immediate Workspace When Utility）
取材自 `demolab/gemini-frontend-design`，拒絕不問用途一律塞大圖：
- **Google Slides（舞台敘事型）**：封面與核心章節頁值得滿版大氣主視覺（並支援 **Z-Sandwich 夾層封面構圖**：`z-scene` 底圖 → 38–46 pt 主標題 → `z-near` 右下貼邊／貼底去背主體輕微疊過標題最右側或下緣外框而不遮擋字義辨識，創造雜誌封面級景深）。
- **Google Docs（區分出版敘事型 vs. 高頻工具型）**：
  - *企劃書、課程講義、研究報告*：頂部配置 `4:1` Nano Banana 橫幅 Banner（寬 `468 pt`）＋ 首屏 **2 句話高階摘要 Callout**。
  - *SOP 檢核表、指令速查單、會議紀錄等純工具文件*：**省去頂部裝飾大圖**，直接以精煉標題區＋詮釋資料表／首屏速查表直入核心內容。
- **Google Sheets（即時決策工作台）**：`Dashboard` 首屏永遠是 `1–2` 列緊湊標題列＋立即進入第一屏視線的 4 張等寬動態 KPI 卡片與雙圖表，**嚴禁在試算表頂部塞入高聳裝飾圖片把數據擠出首屏**。

### 2C. 跨頁反單調空間節奏律（Anti-Monotony Spatial Pacing）
- **禁止連續兩頁／兩節套用同一骨架**：Slides 連續投影片絕不重複相同的「三張等寬白卡」或「四行左對齊條列」；必須有意識地在 **滿版主視覺 → 640pt 寬版分列 → SVG 橫向流程圖 → 雙向置中比較表 → 非對稱左文右圖去背舞台（38/62 或 58/42）→ 深炭黑聚焦轉場頁** 之間交替切換，建立呼吸與視覺驚喜。

---

## 3. Nano Banana 視線導向生圖、多層景深對位、色度去背與像素級對比驗收

1. **內建生圖工具（免設外部 `GEMINI_API_KEY`）**：
   - 在 Antigravity 環境使用內建 **`image-generator`** subagent（由 Nano Banana 驅動）；在提供 **`generate_image`** 工具的環境則直接呼叫 `generate_image`。兩者皆無需設定外部 `GEMINI_API_KEY`。
2. **媒材契合的 Style Anchor 原型庫（Medium-Matched Archetypes）＋ 主視覺先行**：
   - 依主題氣質推導媒材（以下 6 組原型取材自 `demolab/nano-banana-parallax`，作為推導靈感而非死板選單）：
     1. **Commercial Tactile Studio**（科技／教育工作坊）：柔光棚拍磨砂玻璃、精密陽極金屬與溫潤霧面陶瓷幾何，乾淨漫射頂側光。
     2. **35mm Editorial Documentary**（真實案例／人文紀實）：自然窗光 35mm 紀實攝影質感，人物專注於手邊真實任務（**不看鏡頭擺拍假笑**）。
     3. **Screenprint & Gouache Paper**（課程導讀／文化出版）：手工棉紙紋理配網版印刷與不透明水彩塊面，克制雙色或四色套印感。
     4. **Modernist Architectural Daylight**（企業策略／系統架構）：現代主義清水模、暖白石材與俐落斜射天光幾何陰影。
     5. **Nocturnal Cinema & Soft Volumetric Glow**（深色轉場／結尾聚焦）：深炭黑或午夜靛藍微光空間，角落單一柔和體積光暈。
     6. **Tactile Cut-Paper Diorama**（K-12 教學／創意專題）：手工層疊厚卡紙微縮模型與柔和紙層景深。
   - 先產出第 1 張主視覺（封面底圖或文件橫幅），以 `read_file` 與 `cutout_png.py check-region` 驗收留白區（Copy Pocket）純淨無雜物且無文字（Prompt 必加 `no text, no letters, no watermark`），再以該圖路徑作為後續生圖參考。
3. **2–3 句視線導向生圖法（Sightline-Aware Prompting）與多平面對位（`z-scene` ＋ `z-near`）**：
   - **拒絕相機黑話堆砌**：不寫 `8k, photorealistic, hyper-detailed, unreal engine` 等空洞詞；用 **2–3 句精準英文**定義「媒材與光線方向 ＋ 單一視覺焦點 ＋ Copy Pocket 空間留白」。
   - **底圖（`z-scene`）直達最後一行的純淨 Copy Pocket**：明確要求文字區**從頂部一路延伸至最後一行正文與頁尾下方**皆保持低對比純淨色調，嚴禁高對比地平線、深色樹影或物件切過文字底部：
     ```text
     [Style Anchor]. Wide 16:9 composition where subtle sculptural forms gather only in the far right third, while the entire left 62% from top edge down past the bottom footer remains a calm, low-contrast tonal copy pocket free of horizon lines, dark shadows, or props. No text, no letters, no watermark.
     ```
   - **去背前景（`z-mid` / `z-near`）透視仰角鎖定與貼邊出血（消除浮空貼紙感）**：
     - 前景元件必須**匹配底圖的相機仰角（camera elevation）、真實物理尺度與主光源方向**。
     - **完整獨立元件**：主體居中、四邊留足 `>= 15%` 純色幕布邊距、無地板陰影，適合擺放於舞台區或卡片旁。
     - **貼邊／貼底出血元件（Edge-Anchored / Bottom-Bled）**：封面右下或側邊前景可貼齊畫布邊緣（`x = 720` 或 `y = 405`）自然入鏡，營造前後景深層次；若需將元件移至對側角落且光影方向允許，可於去背時加 **`--flip-x`** 水平鏡像翻轉。
4. **色度去背防撞矩陣（Chroma Screen Exclusion Matrix）**：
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
     - **對側角落水平鏡像（`--flip-x`）**：當去背元件視線朝外或需改放至對側角落（且漫射光影自然）時，加上 `--flip-x` 即可一鍵水平鏡像輸出，讓主體視線朝向畫面中央標題。
5. **Copy Pocket 像素級對比度與最後一行防撞檢測（`cutout_png.py check-region`）**：
   - 取材自 `demolab/nano-banana-parallax` 的像素級對比檢驗：凡在 Nano Banana 生成底圖上直接疊放文字框，必先以 `check-region` 驗證該文字框座標（預設 `--canvas 720,405` 直接對應 `gslides` 的 `x,y,width,height`）：
     ```bash
     python3 <skill_dir>/scripts/cutout_png.py check-region \
       --image /tmp/workspace_visual_assets/cover_plate.png \
       --fg "#202124" --rect "44,106,428,186" --canvas "720,405" \
       --font-size 15 --strict
     ```
   - 同時把關 5 項指標：① 整體中位數對比達標（正文 `>= 4.5:1`、大字 `>= 3.0:1`）、② `p15` 最差尾端對比、③ `2×3` 空間子格局部最低值、④ **底部 30% 最後一行 `last_line_p20_ratio`**（專抓地平線或暗影切過最後一行字）、⑤ 背景亮度標準差 `bg_luma_std <= 0.20`（專抓背景太花太碎）。若未通過，立即重繪更純淨的 Copy Pocket、微調文字框座標或加上柔和半透明／實心襯底。
6. **Nano Banana 常見視覺瑕疵排障速查表**：

| 常見視覺瑕疵 | 根本成因 | 精準修正處方 |
| :--- | :--- | :--- |
| **前景像浮空貼紙（Floating Sticker）** | 前景與底圖仰角、光源方向不一致，或縮小懸浮於半空 | Prompt 鎖定底圖同仰角與同側主光；改採貼底／貼邊錨定（`x = 720` 或 `y = 405`）或放進專屬舞台色塊 |
| **文字最後一行難以閱讀** | 底圖地平線、漸層暗部或角落道具延伸進文字框下緣 | 執行 `cutout_png.py check-region` 定位碰撞；重繪底圖拉高純淨 Copy Pocket 至頁底，或上移文字框 |
| **畫面擁擠像廉價拼貼** | 單張底圖同時塞入多個地標／物件，又疊加多個去背圖 | 每頁最多 **1 個**主視覺焦點；底圖退居純淨質感與單一遠景，把戲劇張力留給唯一去背前景 |
| **去背邊緣殘留洋紅／綠邊或黑暈** | 幕布色與主體撞色，或外部縮放未做邊緣 RGB 擴散 | 先跑 `cutout_png.py inspect` 選 `recommended_chroma_bg`，並一律經 `cutout_png.py remove-bg`（內建 3px RGB 邊緣擴散＋限域除溢色）處理 |

7. **純向量 SVG 線性圖示統一管線（`svg_icons.py`）**：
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

- [ ] 無 `01 / 05`、`SECTION A` 等無意義裝飾性 eyebrow 標籤、非互動膠囊 badge 或全大寫加寬字距 `ALL CAPS` 英文小標（英文一律 Sentence case）。
- [ ] 無卡片套卡片的巢狀邊框（card-in-card cages）；連續頁面／章節有意識切換版型骨架，無單調重複網格。
- [ ] 標題以受眾效益／核心洞見領航；無 `無縫`、`賦能`、`重新定義`、`seamless`、`elevate` 等 AI 空泛贅詞與無意義長破折號（使用者原文與精確引述 100% 保留）。
- [ ] 所有淺底／淡底／深底文字皆通過 WCAG 2.1 AA（`>= 4.5:1`），生成底圖上的文字框皆通過 `cutout_png.py check-region` 像素級對比與平靜度檢測；等寬字體僅用於程式碼／指令區塊。
- [ ] 所有資訊型表格皆完成**水平置中（`CENTER`）＋垂直置中（`MIDDLE`）**（Sheets 純數值／金額／百分比欄採垂直置中＋水平靠右）。
- [ ] 所有去背素材與 SVG 圖示皆無洋紅／綠／黑邊光暈、透視與光源契合無浮空貼紙感，且保持原始長寬比無拉伸裁切。
- [ ] 所有產出檔案皆經由 PDF / PNG（或縮圖）匯出並以 `read_file` 逐頁目視驗收通過。
