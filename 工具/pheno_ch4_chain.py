# -*- coding: utf-8 -*-
"""生成《精神现象学》第四章「概念链 × 演绎链」图（自包含 HTML + 内联 SVG）。

形式：纵向阶梯（概念链） × 两条轨（引擎环节／分裂的场所）＋ 过渡箭头到 ch5。

【引文选句原则】一律取**下规定句**（die Bestimmung），不取修辞句：
  · 斯多亚 → `das Bewußtsein denkendes Wesen ist`（原则），**不取**「宝座上也如在枷锁中一样自由」（修辞）
  · 主奴   → `einseitiges und ungleiches Anerkennen`（规定），**不取**「这是主人，这是奴隶」（叙事）
  · 欲望失败 → `es erzeugt ihn darum vielmehr wieder`（机制），**不取**「经验到对象的独立性」（过渡句）
【术语纪律】不用「外化」（Entäußerung 是专名）；分裂的场所用黑格尔自己的词：
  对立（Gegensatz）→ 二重化（Verdopplung）→ 自身内二重化（in sich gedoppelt）。
配色：dataviz 验证色槽前三槽（蓝=设定／橙=判断／青=推论；收束失败用状态色 critical/red 语义独立），
      --pairs all 双模式六查通过；浅色 aqua 触发 relief ⇒ 徽标均带文字标签并另附无障碍表格。
数据源：项目/现象学/notes/ch4.json（bewegung 11 步 + chain）。

用法：python 工具/pheno_ch4_chain.py
产物：项目/现象学/图_第四章_概念链与演绎链.html
"""
import os

OUT = os.path.join("项目", "现象学", "图_第四章_概念链与演绎链.html")

# ---------------- 几何 ----------------
MARGIN = 28
HEADER_H = 186
ROW_H = 92
BAND_PAD = 16
NAME_W = 320
X_NUM = MARGIN + 16
X_NAME = MARGIN + 44
X_BADGE = X_NAME + NAME_W + 62
X_QUOTE = X_BADGE + 92
QUOTE_W = 560
X_CHIP = X_QUOTE + QUOTE_W + 36
CHIP_W = 360
W = X_CHIP + CHIP_W + MARGIN
TRANS_H = 132

FONT = 'system-ui, -apple-system, "Segoe UI", "Microsoft YaHei", sans-serif'

# ---------------- 内容 ----------------
# (形态名, 页, 下规定句, 引擎环节, 环节别称, 分裂的场所)
ROWS = [
    ("自我意识即欲望", "p.140", "es ist Begierde", "设", "设定",
     ("对立", "Gegensatz：自我意识 ↔ 生命")),
    ("欲望的满足无持存", "p.143", "es erzeugt ihn darum vielmehr wieder, so wie die Begierde",
     "判", "判断·坏的无限", ("对立", "Gegensatz：自我意识 ↔ 生命")),
    ("欲望只在另一自我意识中获得满足", "p.143",
     "Das Selbstbewußtsein erreicht seine Befriedigung nur in einem anderen Selbstbewußtsein",
     "判", "判断·转向", ("转折", "向另一个自我意识")),
    ("承认：一个自我意识为着另一个自我意识", "p.144",
     "Es ist ein Selbstbewußtsein für ein Selbstbewußtsein", "推", "推论·首现",
     ("二重化", "Verdopplung")),
    ("生死斗争：把自为存在的确定性提升为真理", "p.148",
     "Sie müssen in diesen Kampf gehen", "判", "判断·生存化", ("二重化", "Verdopplung")),
    ("主奴：片面而不平等的承认", "p.149", "einseitiges und ungleiches Anerkennen",
     "判", "判断·不平等的承认", ("二重化", "Verdopplung（不平等）")),
    ("奴隶：恐惧与劳动（被节制的欲望）", "p.153",
     "Die Arbeit hingegen ist gehemmte Begierde, aufgehaltenes Verschwinden",
     "判", "判断·在劳动中返回自身", ("二重化", "Verdopplung（返回自身）")),
    ("思维＝自由的自我意识（A/B 接缝）", "p.155",
     "welches denkt oder freies Selbstbewußtsein ist", "推", "推论·形态跃迁",
     ("内转", "二重化转入自身")),
    ("斯多亚：意识是思维着的东西", "p.157", "das Bewußtsein denkendes Wesen ist",
     "判", "判断·对现实无要求", ("自身内二重化", "in sich gedoppelt")),
    ("怀疑：绝对的辩证不安", "p.159", "absolute dialektische Unruhe",
     "判", "判断·片面的否定性", ("自身内二重化", "in sich gedoppelt")),
    ("苦恼意识：自身作为二重化的意识", "p.163",
     "das Bewußtsein seiner als des gedoppelten, nur widersprechenden Wesens",
     "失", "收束未完成", ("自身内二重化", "in sich gedoppelt（极点）")),
]

# 相位带：(起, 止, 标题, 规定性副题, 色)
BANDS = [
    (0, 2, "相位 I · 设定", "直接的确信：我＝我；欲望（Begierde）｜场所＝对立（Gegensatz）",
     "var(--eng-set)"),
    (2, 8, "相位 II · 判断", "承认的运动：Anerkennung、生死斗争、主奴、劳动、思维｜场所＝二重化（Verdopplung）",
     "var(--eng-judge)"),
    (8, 11, "相位 III · 判断的内转与未收束",
     "斯多亚 → 怀疑 → 苦恼意识｜场所＝自身内二重化（in sich gedoppelt）", "var(--eng-fail)"),
]

CSS = """
:root{
  --page:#f9f9f7; --surface:#fcfcfb; --ink:#0b0b0b; --ink2:#52514e;
  --muted:#898781; --hair:#e1e0d9; --ring:#c3c2b7;
  --eng-set:#2a78d6; --eng-judge:#eb6834; --eng-syll:#1baf7a; --eng-fail:#d03b3b;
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


def ecolor(code):
    return {"设": "var(--eng-set)", "判": "var(--eng-judge)",
            "推": "var(--eng-syll)", "失": "var(--eng-fail)"}[code]


def clip(s, n):
    return s if len(s) <= n else s[: n - 1] + "…"


def build():
    band_h = [(b - a) * ROW_H + BAND_PAD * 2 for a, b, *_ in BANDS]
    H = MARGIN * 2 + HEADER_H + sum(band_h) + TRANS_H
    s = []
    s.append(
        f'<svg viewBox="0 0 {W} {H}" width="100%" role="img" '
        f'aria-label="《精神现象学》第四章概念链与演绎链：11 个形态按原文顺序排列，标注引擎环节与分裂的场所" '
        f'xmlns="http://www.w3.org/2000/svg" font-family=\'{FONT}\'>')
    s.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="var(--page)"/>')

    # ---------- 顶栏 ----------
    hy = MARGIN
    s.append(f'<rect x="{MARGIN}" y="{hy}" width="{W - 2 * MARGIN}" height="{HEADER_H}" rx="12" '
             f'fill="var(--surface)" stroke="var(--hair)"/>')
    s.append(f'<text x="{MARGIN + 18}" y="{hy + 30}" font-size="18" font-weight="800" fill="var(--ink)">'
             f'第四章 自我意识 · 概念链 × 演绎链</text>')
    s.append(f'<text x="{MARGIN + 18}" y="{hy + 54}" font-size="12.5" fill="var(--ink2)">'
             f'纵向＝概念链（11 个形态，原文顺序）；横向两轨＝引擎环节（演绎链）与分裂的场所</text>')
    s.append(f'<text x="{MARGIN + 18}" y="{hy + 78}" font-size="12.5" fill="var(--ink2)">'
             f'演绎链：设定（我＝我／欲望）→ 判断（否定对象→分裂，先为二重化、后转入自身）'
             f'→ 推论（承认／我＝我们）——<tspan font-weight="700">未收束</tspan> → 重建归 ch5 理性</text>')
    s.append(f'<text x="{MARGIN + 18}" y="{hy + 100}" font-size="12" fill="var(--muted)">'
             f'引文纪律：一律取<tspan font-weight="700">下规定句</tspan>（die Bestimmung），不取修辞句'
             f'——如斯多亚取「意识是思维着的东西」（原则），不取「宝座上也如在枷锁中一样自由」（修辞）</text>')
    s.append(f'<text x="{MARGIN + 18}" y="{hy + 120}" font-size="12" fill="var(--muted)">'
             f'术语纪律：不用「外化」（Entäußerung 系专名）；分裂的场所用黑格尔自己的词'
             f'：Gegensatz → Verdopplung → in sich gedoppelt</text>')

    lx, ly = MARGIN + 18, hy + 152
    for code, lab in [("设", "设定"), ("判", "判断"), ("推", "推论"), ("失", "收束未完成")]:
        c = ecolor(code)
        s.append(f'<circle cx="{lx + 11}" cy="{ly - 4}" r="11" fill="none" stroke="{c}" stroke-width="1.8"/>'
                 f'<text x="{lx + 11}" y="{ly + 0.5}" font-size="12.5" font-weight="800" fill="{c}" '
                 f'text-anchor="middle">{code}</text>'
                 f'<text x="{lx + 28}" y="{ly + 0.5}" font-size="12" fill="var(--ink2)">{lab}</text>')
        lx += 108
    s.append(f'<text x="{lx + 6}" y="{ly + 0.5}" font-size="12" fill="var(--muted)">'
             f'｜最右轨＝分裂的场所（概念名）</text>')

    # ---------- 阶梯 ----------
    y = MARGIN + HEADER_H
    for a, b, btitle, bsub, bcolor in BANDS:
        bh = (b - a) * ROW_H + BAND_PAD * 2
        s.append(f'<rect x="{MARGIN}" y="{y}" width="{W - 2 * MARGIN}" height="{bh}" rx="12" '
                 f'fill="var(--surface)" stroke="var(--hair)"/>')
        s.append(f'<rect x="{MARGIN}" y="{y}" width="5" height="{bh}" rx="2.5" fill="{bcolor}"/>')
        s.append(f'<text x="{MARGIN + 16}" y="{y + 24}" font-size="13.5" font-weight="800" '
                 f'fill="var(--ink)">{esc(btitle)}</text>')
        s.append(f'<text x="{MARGIN + 16 + len(btitle) * 15 + 16}" y="{y + 24}" font-size="12" '
                 f'fill="var(--muted)">{esc(bsub)}</text>')
        # 列头（仅第一带）
        if a == 0:
            s.append(f'<text x="{X_QUOTE}" y="{y + 24}" font-size="11" fill="var(--muted)">'
                     f'下规定句（原文逐字）</text>')
            s.append(f'<text x="{X_CHIP}" y="{y + 24}" font-size="11" fill="var(--muted)">'
                     f'分裂的场所（概念名）</text>')

        for i in range(a, b):
            name, page, quote, code, eng, (cn, latin) = ROWS[i]
            ry = y + BAND_PAD + (i - a) * ROW_H + ROW_H / 2
            c = ecolor(code)
            if i > a:
                s.append(f'<line x1="{X_NAME + 16}" y1="{ry - ROW_H / 2}" x2="{X_NAME + 16}" y2="{ry}" '
                         f'stroke="var(--ring)" stroke-width="1.6"/>')
            s.append(f'<text x="{X_NUM}" y="{ry + 5}" font-size="12" fill="var(--muted)">{i + 1:02d}</text>')
            # 名称
            s.append(f'<rect x="{X_NAME}" y="{ry - 24}" width="{NAME_W}" height="48" rx="8" '
                     f'fill="var(--page)" stroke="{c}" stroke-width="1.5"/>')
            s.append(f'<text x="{X_NAME + 14}" y="{ry - 3}" font-size="13" font-weight="700" '
                     f'fill="var(--ink)">{esc(clip(name, 21))}</text>')
            s.append(f'<text x="{X_NAME + 14}" y="{ry + 16}" font-size="11" fill="var(--muted)">'
                     f'{esc(page)}</text>')
            # 引擎徽标
            s.append(f'<circle cx="{X_BADGE}" cy="{ry - 8}" r="15" fill="none" stroke="{c}" '
                     f'stroke-width="1.8"/>')
            s.append(f'<text x="{X_BADGE}" y="{ry - 3}" font-size="14" font-weight="800" fill="{c}" '
                     f'text-anchor="middle">{code}</text>')
            s.append(f'<text x="{X_BADGE}" y="{ry + 22}" font-size="10" fill="var(--muted)" '
                     f'text-anchor="middle">{esc(eng)}</text>')
            # 引文
            s.append(f'<text x="{X_QUOTE}" y="{ry + 4}" font-size="11.5" fill="var(--ink2)" '
                     f'font-style="italic">“{esc(clip(quote, 84))}”</text>')
            # 分裂的场所
            s.append(f'<rect x="{X_CHIP}" y="{ry - 24}" width="{CHIP_W}" height="48" rx="10" '
                     f'fill="none" stroke="var(--ring)" stroke-width="1.2"/>')
            s.append(f'<text x="{X_CHIP + 14}" y="{ry - 3}" font-size="12.5" font-weight="700" '
                     f'fill="var(--ink2)">{esc(cn)}</text>')
            s.append(f'<text x="{X_CHIP + 14}" y="{ry + 15}" font-size="10.5" fill="var(--muted)">'
                     f'{esc(latin)}</text>')
        y += bh

    # ---------- 过渡 ----------
    ty = y
    s.append(f'<rect x="{MARGIN}" y="{ty}" width="{W - 2 * MARGIN}" height="{TRANS_H}" rx="12" '
             f'fill="none" stroke="var(--hair)" stroke-dasharray="7 5"/>')
    s.append(f'<text x="{MARGIN + 18}" y="{ty + 30}" font-size="13.5" font-weight="800" fill="var(--ink)">'
             f'过渡 → 第五章 理性</text>')
    s.append(f'<text x="{MARGIN + 18}" y="{ty + 54}" font-size="12" fill="var(--ink2)">'
             f'重建命题：确信不回避世界，而要在此岸实现知 ——「我即一切实在」</text>')
    s.append(f'<text x="{MARGIN + 18}" y="{ty + 78}" font-size="12" fill="var(--ink2)">'
             f'局部回路仅供对照，非主结构：欲望 ⇄ 对象（坏的无限 schlechte Unendlichkeit）'
             f'｜主人 ⇄ 奴隶（互证）</text>')
    s.append(f'<text x="{MARGIN + 18}" y="{ty + 100}" font-size="11.5" fill="var(--muted)">'
             f'注：现象学的形态是必然相继的路径（Stufen eines Wegs），不是反馈回路——故用阶梯而非因果回路图；'
             f'推论的两次闪现（p.144／p.155）均未收束，重建归下一章</text>')
    s.append("</svg>")

    rows_html = "\n".join(
        "<tr><td>%d</td><td>%s</td><td>%s</td><td>%s</td><td>%s<br><span style='color:#898781'>%s</span></td>"
        "<td style='font-style:italic'>“%s”</td></tr>"
        % (i + 1, esc(n), esc(p), esc(e), esc(cn), esc(l), esc(q))
        for i, (n, p, q, code, e, (cn, l)) in enumerate(ROWS))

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
<p class="sub">纵轴＝概念链（11 个形态，原文顺序）；横向两轨＝引擎环节（演绎链）与分裂的场所。
引文取<strong>下规定句</strong>而非修辞句；分裂的场所用黑格尔自己的词
（Gegensatz → Verdopplung → in sich gedoppelt）。数据源 <code>项目/现象学/notes/ch4.json</code>。</p>
<div class="card">
{chr(10).join(s)}
</div>
<div class="card">
<table>
<thead><tr><th>#</th><th>形态</th><th>页</th><th>引擎环节</th><th>分裂的场所</th><th>下规定句</th></tr></thead>
<tbody>
{rows_html}
</tbody>
</table>
</div>
<footer>诠释性演示：只刻画结构关系，无实测数据，非经验预测。
配色取自 dataviz 验证色槽（蓝=设定／橙=判断／青=推论；收束失败用状态色 critical 语义独立），
<code>--pairs all</code> 双模式六查通过；浅色下 aqua 对比度触发 relief 规则 ⇒ 徽标均带文字标签并另附本表。
引文逐字对拍本地德文本（<code>原文/黑格尔/Phänomenologie_des_Geistes/extracted/</code>）。</footer>
</body>
</html>
"""
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(html)
    print("wrote %s  %d chars; canvas %dx%d" % (OUT, len(html), W, H))


if __name__ == "__main__":
    build()
