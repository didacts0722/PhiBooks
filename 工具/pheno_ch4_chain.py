# -*- coding: utf-8 -*-
"""生成《精神现象学》第四章「概念链 × 演绎链」图（自包含 HTML + 内联 SVG）。

形式：纵向阶梯（概念链） × 三条轨（引擎环节 / 分裂位置）＋ 过渡箭头到 ch5。
配色：dataviz 验证色槽前三槽（蓝=设定、橙=判断、青=推论），--pairs all 双模式全通过；
      浅色下 aqua 触发 relief 规则 ⇒ 每枚徽标都带文字标签，并另附无障碍表格。
数据源：项目/现象学/notes/ch4.json（bewegung 11 步 + chain）。

用法：python 工具/pheno_ch4_chain.py
产物：项目/现象学/图_第四章_概念链与演绎链.html
"""
import os

OUT = os.path.join("项目", "现象学", "图_第四章_概念链与演绎链.html")

# ---------------- 几何 ----------------
MARGIN = 28
HEADER_H = 158
ROW_H = 88
BAND_PAD = 14
NAME_W = 300
QUOTE_W = 516
CHIP_W = 320
X_NUM = MARGIN + 16
X_NAME = MARGIN + 40
X_BADGE = X_NAME + NAME_W + 40
X_QUOTE = X_BADGE + 40
X_CHIP = X_QUOTE + QUOTE_W + 40
W = X_CHIP + CHIP_W + MARGIN
TRANS_H = 104

FONT = 'system-ui, -apple-system, "Segoe UI", "Microsoft YaHei", sans-serif'

# ---------------- 内容（数据全部取自 notes/ch4.json） ----------------
# (名称, 页码, 引文片段, 引擎环节, 分裂位置)
ROWS = [
    ("自我意识即欲望", "p.140", "es ist Begierde", "设", "物（对象）"),
    ("欲望的满足即空虚", "p.143",
     "macht es die Erfahrung von der Selbständigkeit seines Gegenstandes", "判", "物（对象）"),
    ("欲望的对象必须是另一个自我意识", "p.143",
     "erreicht seine Befriedigung nur in einem anderen Selbstbewußtsein", "判", "两人之间"),
    ("我＝我们（承认的概念）", "p.144",
     "Ich, das Wir, und Wir, das Ich ist", "推", "两人之间"),
    ("生死斗争", "p.148", "durch den Kampf auf Leben und Tod bewähren", "判", "两人之间"),
    ("主人与奴隶", "p.149", "jenes ist der Herr, dies der Knecht", "判", "两人之间"),
    ("奴隶：恐惧与劳动", "p.153",
     "Die Arbeit hingegen ist gehemmte Begierde, aufgehaltenes Verschwinden, oder sie bildet", "判", "两人之间"),
    ("思维＝自由的自我意识（A/B 接缝）", "p.155",
     "welches denkt oder freies Selbstbewußtsein ist", "推", "一人之内（起）"),
    ("斯多葛主义", "p.157",
     "wie auf dem Throne so in den Fesseln ... frei zu sein", "判", "一人之内"),
    ("怀疑主义", "p.159",
     "Der Skeptizismus ist die Realisierung desjenigen, wovon der Stoizismus nur der Begriff", "判", "一人之内"),
    ("苦恼意识", "p.163",
     "das unglückliche Bewußtsein ist das Bewußtsein seiner als des gedoppelten, nur widersprechenden Wesens",
     "失", "一人之内（极点）"),
]

# 三个相位带（边界为行下标，含首不含尾）—— 依据原文分节与引擎判读
BANDS = [
    (0, 2, "相位 I · 设定：直接的确信", "我＝我；否定对象以确证自身", "var(--eng-set)"),
    (2, 8, "相位 II · 判断：分裂外化（两个自我意识之间）", "承认、生死斗争、主奴、劳动、思维", "var(--eng-judge)"),
    (8, 11, "相位 III · 判断：分裂内化（一个自我意识之内）", "斯多亚 → 怀疑 → 苦恼意识：三度失败", "var(--eng-fail)"),
]

CSS = """
:root{
  --page:#f9f9f7; --surface:#fcfcfb; --ink:#0b0b0b; --ink2:#52514e;
  --muted:#898781; --hair:#e1e0d9; --ring:#c3c2b7;
  --eng-set:#2a78d6; --eng-judge:#eb6834; --eng-syll:#1baf7a; --eng-fail:#e34948;
}
@media (prefers-color-scheme: dark){
  :root:not([data-theme="light"]){
    --page:#0d0d0d; --surface:#1a1a19; --ink:#ffffff; --ink2:#c3c2b7;
    --muted:#898781; --hair:#2c2c2a; --ring:#383835;
    --eng-set:#3987e5; --eng-judge:#d95926; --eng-syll:#199e70; --eng-fail:#e66767;
  }
}
:root[data-theme="dark"]{
  --page:#0d0d0d; --surface:#1a1a19; --ink:#ffffff; --ink2:#c3c2b7;
  --muted:#898781; --hair:#2c2c2a; --ring:#383835;
  --eng-set:#3987e5; --eng-judge:#d95926; --eng-syll:#199e70; --eng-fail:#e66767;
}
"""


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def engine_color(code):
    return {"设": "var(--eng-set)", "判": "var(--eng-judge)",
            "推": "var(--eng-syll)", "失": "var(--eng-fail)"}[code]


def engine_label(code):
    return {"设": "设定", "判": "判断", "推": "推论", "失": "失败"}[code]


def clip(s, n):
    return s if len(s) <= n else s[: n - 1] + "…"


def build():
    svg = []
    # 计算总高
    band_heights = [(b - a) * ROW_H + BAND_PAD * 2 for a, b, *_ in BANDS]
    H = MARGIN * 2 + HEADER_H + sum(band_heights) + TRANS_H

    svg.append(
        f'<svg viewBox="0 0 {W} {H}" width="100%" role="img" '
        f'aria-label="《精神现象学》第四章概念链与演绎链：11 个形态按原文顺序排列，标注引擎环节与分裂位置" '
        f'xmlns="http://www.w3.org/2000/svg" font-family=\'{FONT}\'>')
    svg.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="var(--page)"/>')

    # ---------- 顶栏 ----------
    hy = MARGIN
    svg.append(
        f'<rect x="{MARGIN}" y="{hy}" width="{W - 2 * MARGIN}" height="{HEADER_H}" rx="12" '
        f'fill="var(--surface)" stroke="var(--hair)"/>')
    svg.append(
        f'<text x="{MARGIN + 18}" y="{hy + 30}" font-size="18" font-weight="800" fill="var(--ink)">'
        f'第四章 自我意识 · 概念链 × 演绎链</text>')
    svg.append(
        f'<text x="{MARGIN + 18}" y="{hy + 54}" font-size="12.5" fill="var(--ink2)">'
        f'纵向＝概念链（11 个形态，原文顺序，带页码与引文锚）；横向＝演绎链（引擎环节）＋分裂位置</text>')
    # 演绎链一行
    chain = "演绎链：设定（我＝我／欲望）→ 判断（否定对象 → 分裂，先外化后内化）→ 推论（承认／我＝我们）——**未完成** → 重建被推到 ch5 理性"
    chain = chain.replace("**未完成**", "未完成")
    svg.append(
        f'<text x="{MARGIN + 18}" y="{hy + 80}" font-size="12.5" font-weight="700" fill="var(--ink2)">'
        f'{esc(chain)}</text>')
    # 图例
    lx = MARGIN + 18
    ly = hy + 112
    legend = [("设", "设定"), ("判", "判断"), ("推", "推论"), ("失", "收束失败")]
    for code, lab in legend:
        c = engine_color(code)
        svg.append(
            f'<circle cx="{lx + 11}" cy="{ly - 4}" r="11" fill="none" stroke="{c}" stroke-width="1.8"/>'
            f'<text x="{lx + 11}" y="{ly + 0.5}" font-size="12.5" font-weight="800" fill="{c}" '
            f'text-anchor="middle">{code}</text>'
            f'<text x="{lx + 28}" y="{ly + 0.5}" font-size="12" fill="var(--ink2)">{lab}</text>')
        lx += 92
    svg.append(
        f'<text x="{lx + 8}" y="{ly + 0.5}" font-size="12" fill="var(--muted)">'
        f'｜轨 B（最右）＝分裂的位置：物 → 两人之间 → 一人之内</text>')

    # ---------- 阶梯 ----------
    y = MARGIN + HEADER_H
    for a, b, btitle, bsub, bcolor in BANDS:
        bh = (b - a) * ROW_H + BAND_PAD * 2
        svg.append(
            f'<rect x="{MARGIN}" y="{y}" width="{W - 2 * MARGIN}" height="{bh}" rx="12" '
            f'fill="var(--surface)" stroke="var(--hair)"/>')
        svg.append(
            f'<rect x="{MARGIN}" y="{y}" width="5" height="{bh}" rx="2.5" fill="{bcolor}"/>')
        svg.append(
            f'<text x="{MARGIN + 16}" y="{y + 22}" font-size="13.5" font-weight="800" '
            f'fill="var(--ink)">{esc(btitle)}</text>')
        svg.append(
            f'<text x="{MARGIN + 16 + len(btitle) * 14 + 14}" y="{y + 22}" font-size="12" '
            f'fill="var(--muted)">{esc(bsub)}</text>')

        for i in range(a, b):
            name, page, quote, code, split = ROWS[i]
            ry = y + BAND_PAD + (i - a) * ROW_H + ROW_H / 2
            c = engine_color(code)

            # 连接竖线（除首行）
            if i > a:
                svg.append(
                    f'<line x1="{X_NAME + 16}" y1="{ry - ROW_H / 2}" x2="{X_NAME + 16}" y2="{ry}" '
                    f'stroke="var(--ring)" stroke-width="1.6"/>')

            # 序号
            svg.append(
                f'<text x="{X_NUM}" y="{ry + 5}" font-size="12" fill="var(--muted)" '
                f'text-anchor="start">{i + 1:02d}</text>')

            # 名称盒
            svg.append(
                f'<rect x="{X_NAME}" y="{ry - 21}" width="{NAME_W}" height="42" rx="8" '
                f'fill="var(--page)" stroke="{c}" stroke-width="1.5"/>')
            svg.append(
                f'<text x="{X_NAME + 14}" y="{ry - 2}" font-size="13.5" font-weight="700" '
                f'fill="var(--ink)">{esc(clip(name, 20))}</text>')
            svg.append(
                f'<text x="{X_NAME + 14}" y="{ry + 15}" font-size="11.5" fill="var(--muted)">'
                f'{esc(page)}</text>')

            # 引擎徽标（带文字标签 → 满足 relief 规则）
            svg.append(
                f'<circle cx="{X_BADGE}" cy="{ry - 1}" r="15" fill="none" stroke="{c}" stroke-width="1.8"/>')
            svg.append(
                f'<text x="{X_BADGE}" y="{ry + 4}" font-size="14" font-weight="800" fill="{c}" '
                f'text-anchor="middle">{code}</text>')
            svg.append(
                f'<text x="{X_BADGE}" y="{ry + 26}" font-size="10.5" fill="var(--muted)" '
                f'text-anchor="middle">{engine_label(code)}</text>')

            # 引文
            svg.append(
                f'<text x="{X_QUOTE}" y="{ry + 4}" font-size="12" fill="var(--ink2)" '
                f'font-style="italic">“{esc(clip(quote, 62))}”</text>')

            # 分裂位置 chip
            svg.append(
                f'<rect x="{X_CHIP}" y="{ry - 15}" width="{CHIP_W}" height="30" rx="15" '
                f'fill="none" stroke="var(--ring)" stroke-width="1.2"/>')
            svg.append(
                f'<text x="{X_CHIP + 14}" y="{ry + 4.5}" font-size="12" fill="var(--ink2)">'
                f'分裂位置：{esc(split)}</text>')

        y += bh

    # ---------- 过渡 ----------
    ty = y
    svg.append(
        f'<rect x="{MARGIN}" y="{ty}" width="{W - 2 * MARGIN}" height="{TRANS_H}" rx="12" '
        f'fill="none" stroke="var(--hair)" stroke-dasharray="7 5"/>')
    svg.append(
        f'<text x="{MARGIN + 18}" y="{ty + 30}" font-size="13.5" font-weight="800" fill="var(--ink)">'
        f'过渡 → 第五章 理性</text>')
    svg.append(
        f'<text x="{MARGIN + 18}" y="{ty + 54}" font-size="12" fill="var(--ink2)">'
        f'重建命题：确信不回避世界，而要在此岸实现知 ——「我即一切实在」</text>')
    svg.append(
        f'<text x="{MARGIN + 18}" y="{ty + 76}" font-size="12" fill="var(--ink2)">'
        f'局部回路仅供对照，非主结构：欲望 ⇄ 对象（坏的无限）｜主人 ⇄ 奴隶（互证）</text>')
    svg.append(
        f'<text x="{MARGIN + 18}" y="{ty + 96}" font-size="11.5" fill="var(--muted)">'
        f'注：现象学的形态是必然相继的路径，不是反馈回路——故本图用阶梯而非因果回路图</text>')

    svg.append("</svg>")

    # ---------- 无障碍表格 ----------
    trs = []
    for i, (name, page, quote, code, split) in enumerate(ROWS):
        trs.append(
            f"<tr><td>{i + 1}</td><td>{esc(name)}</td><td>{esc(page)}</td>"
            f"<td>{esc(engine_label(code))}</td><td>{esc(split)}</td>"
            f"<td style='font-style:italic'>“{esc(quote)}”</td></tr>")
    table = "\n".join(trs)

    html = f"""<!DOCTYPE html>
<html lang="zh-CN" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>《精神现象学》第四章 · 概念链与演绎链</title>
<style>
{CSS}
*{{box-sizing:border-box}}
body{{margin:0;padding:24px;background:var(--page);color:var(--ink);
  font-family:{FONT};font-size:14px;line-height:1.6}}
h1{{font-size:20px;margin:0 0 6px}}
.sub{{color:var(--ink2);font-size:13px;margin:0 0 18px}}
.card{{background:var(--surface);border:1px solid var(--hair);border-radius:12px;
  padding:16px;margin:18px 0;overflow-x:auto}}
table{{border-collapse:collapse;width:100%;font-size:12.5px}}
th,td{{text-align:left;padding:7px 10px;border-bottom:1px solid var(--hair);vertical-align:top}}
th{{color:var(--muted);font-weight:600}}
td:first-child{{color:var(--muted)}}
footer{{color:var(--muted);font-size:12px;margin-top:18px}}
code{{font-size:12px}}
</style>
</head>
<body>
<h1>《精神现象学》第四章 · 概念链与演绎链</h1>
<p class="sub">纵轴＝概念链（11 个形态，原文顺序）；横向两条轨＝引擎环节与分裂位置。
数据源 <code>项目/现象学/notes/ch4.json</code>；引文均取自本地德文本对应段落。</p>
<div class="card">
{chr(10).join(svg)}
</div>
<div class="card">
<table>
<thead><tr><th>#</th><th>形态</th><th>页</th><th>引擎环节</th><th>分裂位置</th><th>引文锚</th></tr></thead>
<tbody>
{table}
</tbody>
</table>
</div>
<footer>诠释性演示：本图只刻画结构关系，无实测数据，非经验预测。
配色取自 dataviz 验证色槽前三槽（蓝=设定／橙=判断／青=推论），<code>--pairs all</code> 双模式六查通过；
浅色下 aqua 对比度 2.74 触发 relief 规则 ⇒ 每枚徽标均带文字标签，并另附本表。</footer>
</body>
</html>
"""
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(html)
    print("wrote", OUT, len(html), "chars; canvas %dx%d" % (W, H))
    return OUT


if __name__ == "__main__":
    build()
