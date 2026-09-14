# 谢林《近代哲学史》项目（Zur Geschichte der neueren Philosophie）

> **定位**：谢林慕尼黑讲演（1833/34）——对近代哲学（笛卡尔 → 黑格尔）的**系统批判**。与 `项目/谢林/Potenzlehre/`（潜能学说=谢林引擎骨架）并列：Potenzlehre 是谢林的**正面建构**，本书是他的**哲学史审判**（用自己的后期立场重述并清算近代哲学）。
> **与本项目群的关系**：与我们已完成的黑格尔三书（现象学 181/181、小逻辑 83/83、法哲学 67/67 对拍）形成**正面对拍**——谢林批黑格尔的否定哲学，正是我们手上有全文的那条线的对手方陈述。
> **状态**：项目开张（2026-09-06）；**第一块·总览**大纲已落地（`大纲_第一块_总览.md`）；其余分块待推进。
> **纪律**：一切引文从本地文献库逐字提取（`原文/谢林/Zur_Geschichte_der_neueren_Philosophie/extracted/` 各节 json，**非** fn/ref 变体），页码锚〔p.xxx〕；**json 与 all.txt 尾部混有 zeno 广告页，引用时须裁剪**；不套黑格尔的概念-判断-推论三段（谢林引擎＝三潜能＋张力-克服-做功＋a posteriori 方向，见 Potenzlehre 规范）。

## 一、项目定义

- **对象**：谢林对近代哲学史的批判性重述——从笛卡尔（我思）经斯宾诺莎/莱布尼茨/沃尔夫、康德/费希特，到自然哲学、雅各比（神智学），终于**黑格尔**。
- **核心问题（总览已立）**：哲学概念本身在近代发生了改变——「纯粹理性科学」与「经验科学」的对立（p.216-217）；谢林要证明的不是某派观点错，而是**近代哲学的整个进路**（把最高者交给纯理性理念）内含的第一个错误（*protôn pseudos*，p.218）。
- **产出形态（用户裁定：轻量）**：README＋分块大纲＋解读笔记 md（不建 notes json、暂不做引文对拍渲染）；后续需要再升级。

## 二、分块结构（8 节 → 四块）

| 块 | 节（extracted） | 原文页码 | 分量 | 状态 |
|---|---|---|---|---|
| **第一块 · 总览** | `Vorwort` ＋ `Über_den_nationalen_Gegensatz_in_der_Philosophie` | p.19；p.214-220 | 小 | ✅ `大纲_第一块_总览.md`（2026-09-06） |
| 第二块 · 起点 | `Descartes`（p.？）＋ `Spinoza_Leibniz_Wolff` | — | 大（66+94KB） | 待推进 |
| 第三块 · 转折 | `Kant_Fichte` | — | 中（54KB） | 待推进 |
| 第四块 · 终点 | `Die_Naturphilosophie`＋`Jacobi_Der_Theosophismus`＋**`Hegel`** | — | 大（63+66+83KB） | 待推进（Hegel 节与本项目群交叉最密） |

> 缺：各节页码区间待从 index.json 提取后补全（`extracted/Zur_Geschichte_der_neueren_Philosophie_index.json`，441KB）。

## 三、文件结构

```
项目/谢林/近代哲学史/
├── README.md                    # 本卡片
├── 大纲_第一块_总览.md           # Vorwort + 民族对立（2026-09-06）
├── （预留）大纲_第二块_起点.md    # Descartes / Spinoza-Leibniz-Wolff
├── （预留）大纲_第三块_转折.md    # Kant / Fichte
├── （预留）大纲_第四块_终点.md    # Naturphilosophie / Jacobi / Hegel
└── （预留）笔记_*.md             # 解读笔记（按需）
```

## 四、关联资产

| 资产 | 位置 |
|---|---|
| 原文（zeno 版） | `原文/谢林/Zur_Geschichte_der_neueren_Philosophie/`（html）＋ `extracted/`（分节 json＋all.txt 431KB＋index 441KB） |
| 谢林引擎（正面建构） | `项目/谢林/Potenzlehre/`（README＋两块大纲） |
| 谢林观点库 | `viewpoints/schelling.json`（S1–S10，可增量） |
| 对拍对象（黑格尔三书） | `项目/现象学/`、`项目/小逻辑/`、`项目/法哲学/` |
