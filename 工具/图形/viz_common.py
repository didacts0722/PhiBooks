# -*- coding: utf-8 -*-
"""图形公共层（中台件）：配色槽／转义／页面外壳／无障碍表格。

见 docs/infra-audit.md 契约：
- 建它的理由：`ch19_cld.py` 与 `pheno_ch4_chain.py` 曾各自复制 CSS 变量、配色槽、
  `esc`·`clip`、无障碍表格、页面外壳；第三个图形（ch5/ch6 阶梯图）已在计划内
  ⇒ 按「同一份代码第三次出现之前就该抽」，此处收为共用件。
- 路径规则：一律由 `__file__` 锚定（ROOT = 仓库根），禁止裸文件名 + os.chdir()。
- 配色纪律：色值只能取自本文件的**验证色槽**（dataviz skill 的 reference palette，
  已过 validate_palette.js 六查）；新增配色须先跑校验脚本，不得拍脑袋。

用法（生成器一侧）：
    from viz_common import FONT, PALETTE, INK, esc, clip, css_vars, svg_open, svg_bg, table, shell, ROOT
"""
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent.parent

FONT = 'system-ui, -apple-system, "Segoe UI", "Microsoft YaHei", sans-serif'

# ---- 验证色槽（dataviz reference palette）：key → (light, dark) ----
PALETTE = {
    "blue":     ("#2a78d6", "#3987e5"),
    "orange":   ("#eb6834", "#d95926"),
    "aqua":     ("#1baf7a", "#199e70"),
    "yellow":   ("#eda100", "#c98500"),
    "magenta":  ("#e87ba4", "#d55181"),
    "green":    ("#008300", "#008300"),
    "violet":   ("#4a3aa7", "#9085e9"),
    "red":      ("#e34948", "#e66767"),
    # 状态色（固定，不随主题变；语义独立，绝不当作"第 9 个分类槽"）
    "critical": ("#d03b3b", "#d03b3b"),
}

# ---- 图表底与墨色 ----
INK = {
    "page":    ("#f9f9f7", "#0d0d0d"),
    "surface": ("#fcfcfb", "#1a1a19"),
    "ink":     ("#0b0b0b", "#ffffff"),
    "ink2":    ("#52514e", "#c3c2b7"),
    "muted":   ("#898781", "#898781"),
    "hair":    ("#e1e0d9", "#2c2c2a"),
    "ring":    ("#c3c2b7", "#383835"),
}


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def clip(s: str, n: int) -> str:
    return s if len(s) <= n else s[: n - 1] + "…"


def css_vars(vars_map: dict) -> str:
    """把 {角色: (light, dark)} 生成三作用域 CSS 变量块。

    三作用域的必要性：媒体查询覆盖系统设置；data-theme 作用域覆盖页内切换，
    且必须双向都能压过对方（:not() 守卫让 light 戳记压过 OS-dark；:where() 让媒体块低于切换作用域）。
    """
    def block(mode: int, indent: str = "  ") -> str:
        return "\n".join("%s--%s:%s;" % (indent, k, v[mode]) for k, v in vars_map.items())

    return (
        ":root{\n%s\n}\n"
        "@media (prefers-color-scheme: dark){\n"
        '  :root:not([data-theme="light"]){\n%s\n  }\n}\n'
        ':root[data-theme="dark"]{\n%s\n}\n'
        % (block(0), block(1, "    "), block(1))
    )


def svg_open(w: int, h: int, label: str) -> str:
    return (f'<svg viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="{label}" '
            f'xmlns="http://www.w3.org/2000/svg" font-family=\'{FONT}\'>')


def svg_bg(w: int, h: int) -> str:
    return f'<rect x="0" y="0" width="{w}" height="{h}" fill="var(--page)"/>'


def table(headers: list, rows: list) -> str:
    """无障碍表格：表头与单元格一并转义（调用方传原始文本即可）。"""
    th = "".join("<th>%s</th>" % esc(str(h)) for h in headers)
    tr = "\n".join("<tr>" + "".join("<td>%s</td>" % esc(str(c)) for c in r) + "</tr>"
                   for r in rows)
    return ("<table>\n<thead><tr>%s</tr></thead>\n<tbody>\n%s\n</tbody>\n</table>"
            % (th, tr))


CHROME_CSS = """*{{box-sizing:border-box}}
body{{margin:0;padding:24px;background:var(--page);color:var(--ink);
  font-family:{font};font-size:14px;line-height:1.6}}
h1{{font-size:20px;margin:0 0 6px}}
.sub{{color:var(--ink2);font-size:13px;margin:0 0 18px}}
.card{{background:var(--surface);border:1px solid var(--hair);border-radius:12px;
  padding:16px;margin:18px 0;overflow-x:auto}}
table{{border-collapse:collapse;width:100%;font-size:12.5px}}
th,td{{text-align:left;padding:8px 10px;border-bottom:1px solid var(--hair);vertical-align:top}}
th{{color:var(--muted);font-weight:600}}
footer{{color:var(--muted);font-size:12px;margin-top:18px}}
code{{font-size:12px}}"""


def shell(*, title: str, h1: str, subtitle: str, svg: str, vars_map: dict,
          extra_css: str = "", legend: str = "", table_html: str = "", footer: str = "") -> str:
    """自包含单文件 HTML 外壳（契约 C7 默认策略：内联 SVG＋深浅双模式）。"""
    css = css_vars(vars_map) + CHROME_CSS.format(font=FONT)
    if extra_css:
        css += "\n" + extra_css
    return f"""<!DOCTYPE html>
<html lang="zh-CN" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>
{css}
</style>
</head>
<body>
<h1>{h1}</h1>
<p class="sub">{subtitle}</p>
<div class="card">
{svg}
</div>
{legend}<div class="card">
{table_html}
</div>
<footer>{footer}</footer>
</body>
</html>
"""
