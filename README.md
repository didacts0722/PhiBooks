# PhiBooks · 黑格尔与精神分析工作库

> 导航页。规则以 [docs/契约.md](docs/契约.md) 为准；注释/术语/UI 纪律见 [docs/规范.md](docs/规范.md)。

## 快速开始

```powershell
python build.py verify     # 校验（必须 PASS 16 ｜ SKIP 0 ｜ FAIL 0）
python build.py engine     # 重建单个产物
python build.py all        # 全部重建
```

## 三层资产

| 层 | 位置 | 说明 |
|---|---|---|
| 源（只读） | `原文/`、`二手材料/`、`对话归档/原始/` | 德文/中文文献与对话原始档；前二者不入 git |
| 意识层（永不清理） | `项目/*/notes/`、`docs/大纲/`、`viewpoints/*.json`、`docs/契约.md`、`docs/规范.md` | notes=说出层（不可再生）；大纲/观点库=记下层 |
| 产物（可重算） | `笔记/*.html`、`移动阅读/*.epub`、`项目/*/图_*.html`、`docs/*观点库.md` | 由 `build.py` 生成，首行有水印 |

## 目录

```
build.py            唯一构建入口
docs/               契约.md · 规范.md · 大纲/ · history/
项目/<作品>/        README.md（项目卡+索引）· notes/ · md/
viewpoints/         观点库源（base/lit/platon/schelling + glossary/）
工具/               构建/ 操作/ 校验/ 图形/ 书籍/ 归档/ 一次性/
笔记/               产物：注释版 HTML
移动阅读/           产物：EPUB
原文/ 二手材料/ 对话归档/  源
```

## 常用入口

- 项目索引：[`项目/`](项目/)（每个项目 README 带文件索引）
- 大纲：[`docs/大纲/`](docs/大纲/)
- 校验套件：[`工具/校验/全跑.py`](工具/校验/全跑.py)（引文对拍 / 图形结构 / 术语主表 / 观点库 / 注释版结构 / 用词分层 / 默认假定）
- 归档：[`工具/归档/`](工具/归档/)（`archive_unconscious.py` / `decompress_unconscious.py`）
- 历史：[`docs/history/`](docs/history/)（旧三份宪法、旧简报）
