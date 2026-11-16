# -*- coding: utf-8 -*-
"""epub_inspect.py — 解包 EPUB，列出 spine 结构与每节标题/字数

用法：
    python 工具/书籍/epub_inspect.py "<某本.epub>" [--full]

输出：
    epub 内文件数／OPF 路径／spine 文档数
    逐节：序号 ─ 标题 ─ 字数 ─ 文件名
    合计字数、xhtml 数

判据说明（为什么这么数）：
    · 标题取文档内第一个 h1–h4 的纯文本；取不到则标 (无标题)
    · 字数按去标签后的可见字符计（含标点，不含空白）
    · 只读 spine（阅读顺序），不读 manifest 里未入 spine 的资源
"""
import re
import sys
import zipfile
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

TAG = re.compile(r"<[^>]+>")
WS = re.compile(r"\s+")
HEAD = re.compile(r"<(h[1-4])[^>]*>(.*?)</\1>", re.S | re.I)


def text_of(html: str) -> str:
    """去标签取可见文本（保留段落分隔）"""
    t = re.sub(r"(?is)<(script|style).*?</\1>", " ", html)
    t = re.sub(r"(?i)<br\s*/?>|</p>|</div>|</h[1-6]>", "\n", t)
    t = TAG.sub(" ", t)
    t = WS.sub(" ", t)
    return t.strip()


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    epub = Path(sys.argv[1])
    if not epub.exists():
        print("找不到文件:", epub)
        return 2

    with zipfile.ZipFile(epub) as z:
        names = z.namelist()
        opf = next((n for n in names if n.endswith(".opf")), None)
        print("文件:", epub.name)
        print("epub 内文件数:", len(names))
        print("OPF:", opf)
        if not opf:
            print("无 OPF，退出")
            return 1

        opf_text = z.read(opf).decode("utf-8", errors="replace")
        # 兼容单双引号
        items = re.findall(r"""<item[^>]*?id=["']([^"']+)["'][^>]*?href=["']([^"']+)["']""", opf_text)
        if not items:
            items = re.findall(r"""<item[^>]*?href=["']([^"']+)["'][^>]*?id=["']([^"']+)["']""", opf_text)
            items = [(i, h) for h, i in items]
        idmap = dict(items)
        spine = re.findall(r"""<itemref[^>]*?idref=["']([^"']+)["']""", opf_text)
        ordered = [idmap.get(r, r) for r in spine]
        print("manifest items:", len(items), "｜ spine 文档:", len(ordered))

        base = opf.rsplit("/", 1)[0] + "/" if "/" in opf else ""
        total = 0
        print("\n序  字数   标题／文件")
        print("-" * 78)
        for idx, href in enumerate(ordered, 1):
            full = base + href
            if full not in names:
                # 有些 opf 用相对路径，退一步按文件名找
                cand = [n for n in names if n.endswith(href.lstrip("./"))]
                full = cand[0] if cand else None
            if not full:
                print("%3d  %-6s (缺文件) %s" % (idx, "-", href))
                continue
            html = z.read(full).decode("utf-8", errors="replace")
            body = text_of(html)
            m = HEAD.search(html)
            title = text_of(m.group(2))[:44] if m else "(无标题)"
            n = len(re.sub(r"\s", "", body))
            total += n
            print("%3d  %6d  %s" % (idx, n, title))
            print("           %s" % href)
        print("-" * 78)
        print("合计可读字符:", total)
        print("xhtml 文件数:", len([n for n in names if n.endswith((".xhtml", ".html", ".htm"))]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
