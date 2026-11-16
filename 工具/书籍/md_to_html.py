# -*- coding: utf-8 -*-
"""md_to_html.py — 把一篇 Markdown 转成**自包含**单文件 HTML（内联样式，无外部依赖）

用法：
    python 工具/书籍/md_to_html.py <输入.md> [输出.html] [--title 标题] [--sub 副题]

设计要点（单文件哲学）：
  · 不引任何外部 CSS / JS / 字体文件；样式全部内联在 <style> 里
  · 中文正文用衬线字体栈（含系统回退），西文优先 Source Serif 一类
  · 支持：标题 1–4 级、段落、引用块（含嵌套德文）、无序/有序列表、表格、
    **粗体**、*斜体*、`等宽`、水平线
  · 表格与引用块是本文体的主要承载，单独排样式
"""
import html
import re
import sys
from pathlib import Path

CSS = """
:root{
  --ink:#1a1a1a; --sub:#5a5a5a; --rule:#d8d3cb; --bg:#fbf9f5;
  --accent:#7a3b2e; --quote-bg:#f4f0e8;
}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{
  margin:0; padding:3.2rem 1.25rem 6rem; background:var(--bg); color:var(--ink);
  font-family:"Source Serif 4","Source Serif Pro",Georgia,"Noto Serif SC",
              "Songti SC","SimSun",serif;
  font-size:17.5px; line-height:1.95; letter-spacing:.01em;
}
main{max-width:43rem; margin:0 auto}
h1,h2,h3,h4{
  font-weight:600; line-height:1.45; color:var(--ink);
  margin:2.6em 0 .9em; letter-spacing:.02em;
}
h1{font-size:1.72rem; margin-top:0; padding-bottom:.5em; border-bottom:2px solid var(--rule)}
h2{font-size:1.32rem; margin-top:2.9em; padding-left:.6em; border-left:4px solid var(--accent)}
h3{font-size:1.1rem; color:var(--sub)}
h4{font-size:1rem; color:var(--sub)}
p{margin:.95em 0}
strong{font-weight:600}
em{font-style:italic}
code{
  font-family:"JetBrains Mono",Consolas,Menlo,monospace;
  font-size:.88em; background:#efeadf; padding:.1em .35em; border-radius:3px;
}
hr{border:0; border-top:1px solid var(--rule); margin:2.6em 0}
blockquote{
  margin:1.35em 0; padding:.9em 1.15em; background:var(--quote-bg);
  border-left:3px solid var(--accent); border-radius:0 4px 4px 0;
  color:#33302c; font-size:.97em;
}
blockquote p{margin:.5em 0}
blockquote em{color:var(--accent)}
ul,ol{margin:.9em 0; padding-left:1.6em}
li{margin:.4em 0}
li>ul,li>ol{margin:.3em 0}
table{
  border-collapse:collapse; width:100%; margin:1.5em 0; font-size:.94em;
  display:block; overflow-x:auto;
}
th,td{
  border:1px solid var(--rule); padding:.55em .8em; text-align:left;
  vertical-align:top;
}
th{background:#efe9dd; font-weight:600; white-space:nowrap}
tbody tr:nth-child(even){background:#f6f2ea}
.lead{
  font-size:1.02em; color:var(--sub); margin:.4em 0 2.2em;
  padding-bottom:1.4em; border-bottom:1px solid var(--rule);
}
@media (max-width:640px){
  body{font-size:16.5px; padding:2rem .95rem 4rem}
  h1{font-size:1.45rem} h2{font-size:1.2rem}
  table{font-size:.86em}
}
@media print{
  body{background:#fff; padding:0}
  blockquote{break-inside:avoid}
  h2{break-after:avoid}
}
"""


def inline(s: str) -> str:
    """行内标记：转义 → 等宽 → 粗体 → 斜体"""
    s = html.escape(s, quote=False)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![\*\w])\*([^*\n]+)\*(?![\*\w])", r"<em>\1</em>", s)
    return s


def convert(md: str) -> str:
    lines = md.split("\n")
    out, i, n = [], 0, len(lines)
    in_ul = in_ol = False

    def close_lists():
        nonlocal in_ul, in_ol
        if in_ul:
            out.append("</ul>"); in_ul = False
        if in_ol:
            out.append("</ol>"); in_ol = False

    while i < n:
        raw = lines[i]
        line = raw.rstrip()
        stripped = line.strip()

        if not stripped:
            close_lists(); i += 1; continue

        # 水平线
        if re.fullmatch(r"-{3,}|\*{3,}", stripped):
            close_lists(); out.append("<hr>"); i += 1; continue

        # 标题
        m = re.match(r"^(#{1,4})\s+(.*)$", stripped)
        if m:
            close_lists()
            lv = len(m.group(1))
            out.append("<h%d>%s</h%d>" % (lv, inline(m.group(2)), lv))
            i += 1; continue

        # 引用块（可含空行分隔的连续 >）
        if stripped.startswith(">"):
            close_lists()
            buf = []
            while i < n and lines[i].strip().startswith(">"):
                buf.append(re.sub(r"^\s*>\s?", "", lines[i]))
                i += 1
            inner = [p for p in "\n".join(buf).split("\n") if p.strip()]
            out.append("<blockquote>")
            for p in inner:
                out.append("<p>%s</p>" % inline(p.strip()))
            out.append("</blockquote>")
            continue

        # 表格
        if "|" in stripped and i + 1 < n and re.fullmatch(r"\|?[\s:\-|]+\|?", lines[i + 1].strip()) \
                and "-" in lines[i + 1]:
            close_lists()
            head = [c.strip() for c in stripped.strip("|").split("|")]
            i += 2
            rows = []
            while i < n and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            out.append("<table><thead><tr>")
            for c in head:
                out.append("<th>%s</th>" % inline(c))
            out.append("</tr></thead><tbody>")
            for r in rows:
                out.append("<tr>")
                for c in r:
                    out.append("<td>%s</td>" % inline(c))
                out.append("</tr>")
            out.append("</tbody></table>")
            continue

        # 列表
        m = re.match(r"^[-*+]\s+(.*)$", stripped)
        if m:
            if not in_ul:
                close_lists(); out.append("<ul>"); in_ul = True
            out.append("<li>%s</li>" % inline(m.group(1)))
            i += 1; continue
        m = re.match(r"^\d+[.)]\s+(.*)$", stripped)
        if m:
            if not in_ol:
                close_lists(); out.append("<ol>"); in_ol = True
            out.append("<li>%s</li>" % inline(m.group(1)))
            i += 1; continue

        # 段落
        close_lists()
        out.append("<p>%s</p>" % inline(stripped))
        i += 1

    close_lists()
    return "\n".join(out)


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        print(__doc__); return 2
    src = Path(args[0])
    if not src.exists():
        print("找不到:", src); return 2
    dst = Path(args[1]) if len(args) > 1 else src.with_suffix(".html")

    title = "文档"
    for ln in src.read_text(encoding="utf-8").split("\n"):
        if ln.startswith("# "):
            title = re.sub(r"[#*`]", "", ln).strip()
            break

    md = src.read_text(encoding="utf-8")
    body = convert(md)
    doc = (
        "<!DOCTYPE html>\n<html lang=\"zh-CN\">\n<head>\n"
        "<meta charset=\"utf-8\">\n"
        "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">\n"
        "<title>%s</title>\n<style>%s</style>\n</head>\n<body>\n<main>\n%s\n</main>\n</body>\n</html>\n"
        % (html.escape(title), CSS, body)
    )
    dst.write_text(doc, encoding="utf-8")
    print("输出:", dst, "｜%.1f KB" % (dst.stat().st_size / 1024))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
