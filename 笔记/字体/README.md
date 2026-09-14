# 笔记/字体/ —— 注释版内嵌字体目录（用户指定路径）

> **用途**：把字体文件（woff2 / woff / ttf / otf）放进 **`笔记/`** 或 **`笔记/字体/`**（两处都扫描），构建注释版时会被 **base64 内嵌**进 HTML——离线单文件也保持同一观感。
> **当前状态**：无字体文件（注释版走 `--serif-latin` 系统字体栈回退）。

## 一、命名约定（构建器据此推断字重与样式）

| 文件名示例 | 解析结果 |
|---|---|
| `SourceSerif4-400-latin.woff2` | font-family: "Source Serif 4"，normal，400 |
| `SourceSerif4-400i-latin.woff2` | italic，400 |
| `SourceSerif4-600-latin.woff2` | normal，600（粗体用） |

规则：文件名含 **3 位数字 = 字重**；数字后紧跟 **`i` = italic**；family 名固定为 `"Source Serif 4"`（与 `--serif-latin` 首选项一致）。

## 二、建议放三个文件（对齐 hegeledition.com 的正文体）

它在正文加载的是 Source Serif 4：
- `SourceSerif4-400-latin.woff2`（常规）
- `SourceSerif4-400i-latin.woff2`（斜体）
- `SourceSerif4-600-latin.woff2`（半粗，笔记里 `**粗体**` 用）

## 三、字体来源（Source Serif 4 为 SIL OFL 开源，可自由内嵌）

- fontsource CDN 直链（浏览器打开即下载 woff2）：
  - `https://cdn.jsdelivr.net/npm/@fontsource/source-serif-4/files/source-serif-4-latin-400-normal.woff2`
  - `https://cdn.jsdelivr.net/npm/@fontsource/source-serif-4/files/source-serif-4-latin-400-italic.woff2`
  - `https://cdn.jsdelivr.net/npm/@fontsource/source-serif-4/files/source-serif-4-latin-600-normal.woff2`
- Google Fonts：`https://fonts.google.com/specimen/Source+Serif+4`（Download family）
- 上游仓库：`https://github.com/adobe-fonts/source-serif/releases`

## 四、体积代价

base64 内嵌约膨胀 1.33×：三个 latin 子集约 150–250 KB → 每版 HTML 增约 200–330 KB（四个注释版各自内嵌；实测 220 KB 的 ttf 使现象学版 +293 KB）。

## 五、生效方式

放好文件后重跑构建器即可（`python build_pheno_ch123.py` / `build_recht.py all` / `build_lp.py` / `build_plato.py`）——构建时会打印 `[字体] 内嵌 N 个 @font-face：…`。目录为空时静默回退，不影响现有排版。
