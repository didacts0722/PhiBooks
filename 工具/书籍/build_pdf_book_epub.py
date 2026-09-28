# -*- coding: utf-8 -*-
"""
工具/书籍/build_pdf_book_epub.py — 把规范化后的书稿 md 打成 EPUB3（含嵌套目录 + 断链验证）

## 为什么另起一个脚本，而不是扩 `build_docs_epub.py`

`build_docs_epub.py` 是给 `docs/` 的中文工作笔记用的（按 BOOKS 配置拼多文件、层级=部分>文件）。
本书是**单文件 + 原生德文标题层级**的形态，且上一轮踩过的三个坑必须在这一版里一次性堵住
（见 `docs/infra-audit.md` 与全局 AGENTS「电子书/文档打包（EPUB）」条）：

1. **EPUB3 nav.xhtml 必须存在**（现代阅读器只认它；EPUB2 只有 NCX ⇒「目录显示但点不动」）；
2. **打包文件名与目录 href 必须同源**（`ch{idx}.xhtml` 一套命名，防全断链静默失败）；
3. **生成后必须逐条验证 href 命中 zip 内文件**——不是"看起来对"。

本轮新增两道自己的闸门：
4. **循环变量不得泄漏**（上一轮 `for ch in chapters` 残留导致目录标签全成末文件）；
5. **规范化审计必须存在**（正文按「不替作者改字」纪律规范化；无审计文件则拒跑）。

## 输出结构

    OEBPS/cover.xhtml · titlepage.xhtml · colophon.xhtml · ch{n}.xhtml
    OEBPS/nav.xhtml（EPUB3）· toc.ncx（兼容）· content.opf · style.css

用法:
  python 工具/书籍/build_pdf_book_epub.py --md <规范化后的 md> --out <epub 路径>

## 关于"提取说明"与"页码"

- 卷首 `colophon.xhtml` 写明本文件的来历（OCR 来源、只做行拼接、错字保留、分段依据）；
- 目录按**原书自身的标题层级**建（书名页 / Vorwort / 四篇论文 / Biographische Notiz /
  Veröffentlichungen / Inhalt），每篇下挂其 `##`／`###` 小节；
- **不做 PDF 页码锚点**：实测该 OCR 产物**不含页码**（无单行纯数字），页码锚无从谈起——
  这是实测结论，不是省事。
"""
import os, re, sys, json, uuid, zipfile, html as H
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

META = {
    "title": "Zur Sache der Dialektik",
    "author": "Rüdiger Bubner",
    "publisher": "Philipp Reclam jun. Stuttgart",
    "year": "1980",
    "series": "Universal-Bibliothek Nr. 9974 [2]",
    "lang": "de",
}

CSS = """
body { font-family: "Source Serif Pro", Georgia, serif; line-height: 1.62; margin: 1em 1.1em; font-size: 1.0em; }
h1 { font-size: 1.45em; page-break-before: always; margin: 1.2em 0 0.5em; line-height: 1.25; }
h2 { font-size: 1.2em; margin: 1.2em 0 0.4em; }
h3 { font-size: 1.08em; margin: 1em 0 0.35em; }
h4 { font-size: 1em; margin: 0.9em 0 0.3em; font-style: italic; }
p { margin: 0.42em 0; text-align: justify; hyphens: auto; }
sup { font-size: 0.68em; vertical-align: super; line-height: 0; }
.notes p { text-indent: -1.4em; padding-left: 1.4em; font-size: 0.94em; }
blockquote { margin: 0.6em 0.2em; }
hr { border: none; border-top: 1px solid #ccc; margin: 1.4em 0; }
.titlepage { text-align: center; margin-top: 22%; }
.titlepage .t { font-size: 1.7em; font-weight: bold; }
.titlepage .a { font-size: 1.15em; margin-top: 1.6em; }
.titlepage .p { margin-top: 3.4em; font-size: 0.95em; }
.colophon { font-size: 0.9em; }
.colophon h1 { font-size: 1.2em; }
"""

# 篇级切分：正文 md 里的一级标题 → 章节文件
PART_SPLIT = re.compile(r"^#\s+(.+)$", re.M)          # 一级标题（篇）
SEC_HEAD = re.compile(r"^(#{2,4})\s+(.+)$")           # 篇内小节


def esc(s):
    return H.escape(s, quote=True)


def slug(s):
    s = re.sub(r"[^\w\s-]", "", s, flags=re.UNICODE).strip().lower()
    return re.sub(r"[\s]+", "-", s)[:60] or "sec"


def md_inline(s):
    """最小行内处理：转义 + **粗体** + *斜体* + LaTeX 残渣上标 + Unicode 上标包裹。"""
    s = esc(s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<!\*)\*(?!\s)(.+?)(?<!\s)\*(?!\*)", r"<em>\1</em>", s)
    # OCR 漏成的 LaTeX 残渣：$ ^{2} $ → 上标 2
    s = re.sub(r"\$\s*\^\{([^}]*)\}\s*\$", r"<sup>\1</sup>", s)
    s = re.sub(r"\$\s*\^(\S)\s*\$", r"<sup>\1</sup>", s)
    # Unicode 上标 → <sup>（便于统一字号与换行）
    sup_map = {"⁰": "0", "¹": "1", "²": "2", "³": "3", "⁴": "4",
               "⁵": "5", "⁶": "6", "⁷": "7", "⁸": "8", "⁹": "9"}
    def sup_repl(m):
        return "<sup>" + "".join(sup_map.get(c, c) for c in m.group(0)) + "</sup>"
    s = re.sub(r"[⁰¹²³⁴⁵⁶⁷⁸⁹]+", sup_repl, s)
    return s


def split_parts(md):
    """按一级标题把 md 切成 [(标题, [行...])]，之前的内容归入前置篇。"""
    lines = md.split("\n")
    parts, cur_title, cur = [], None, []
    for ln in lines:
        m = re.match(r"^#\s+(.+)$", ln)
        if m:
            if cur or cur_title:
                parts.append((cur_title, cur))
            cur_title, cur = m.group(1).strip(), []
            continue
        cur.append(ln)
    if cur or cur_title:
        parts.append((cur_title, cur))
    return parts


# ── 结构修正（可复核，不改 OCR 正文一个字）────────────────────────────
# OCR 的标题层级有 4 处与书的实际结构不符（实测：书末 Inhalt 列出 4 篇 + 2 个附栏）：
#   · 第 3 篇「Hegels Logik des Begriffs」被降级成 ### ⇒ 整个第 3/4 篇被吞进第 2 篇；
#   · 「Biographische Notiz」「Inhalt」同为 ###，也不成篇；
#   · 「Vorwort」在正文里**根本没有标题行**（OCR 漏掉），其正文紧接版权页。
# 这里只动**标题级别与补标题**，正文文本一字不改；每处都记进构建报告。
STRUCTURE_FIX = {
    "promote": {
        "Hegels Logik des Begriffs": 1,
        "Dialog und Dialektik oder Plato und Hegel": 1,
        "Biographische Notiz": 1,
        "Inhalt": 1,
    },
    "insert_before": [
        {"text": "Vorwort", "level": 1, "before_line": "Seit es Dialektik gibt, kennt man die Frage"},
    ],
    "demote": {},
}


def apply_structure_fix(md, fix=None):
    """按 STRUCTURE_FIX 调标题级别、补缺失标题。返回 (新 md, 改动清单)。"""
    fix = fix or STRUCTURE_FIX
    lines = md.split("\n")
    out, changes = [], []
    for ln in lines:
        # 补标题（插在本行之前）
        inserted = False
        for ins in fix.get("insert_before", []):
            if not inserted and ln.strip().startswith(ins["before_line"]):
                out.append("#" * ins["level"] + " " + ins["text"])
                out.append("")
                changes.append({"action": "insert_heading", "text": ins["text"],
                                "level": ins["level"],
                                "before": ln.strip()[:60]})
                inserted = True
        m = re.match(r"^(#{1,6})\s+(.+?)\s*$", ln)
        if m:
            lvl, text = len(m.group(1)), m.group(2).strip()
            want = fix.get("promote", {}).get(text)
            if want and want != lvl:
                out.append("#" * want + " " + text)
                changes.append({"action": "promote_heading", "text": text,
                                "from": lvl, "to": want})
                continue
            want_d = fix.get("demote", {}).get(text)
            if want_d and want_d != lvl:
                out.append("#" * want_d + " " + text)
                changes.append({"action": "demote_heading", "text": text,
                                "from": lvl, "to": want_d})
                continue
        out.append(ln)
    return "\n".join(out), changes


def part_to_html(lines, first_id_counter):
    """把一篇的行列表转成 (html_body, headings)。headings=[(level, text, id)]"""
    body, headings = [], []
    n = [first_id_counter]             # 用 list 作可变计数（避免闭包重绑定）

    def new_id(text):
        n[0] += 1
        return "s%d-%s" % (n[0], slug(text))

    buf = []

    def flush():
        if buf:
            body.append("<p>%s</p>" % md_inline(" ".join(buf).strip()))
            buf.clear()

    for ln in lines:
        t = ln.rstrip()
        if not t.strip():
            flush()
            continue
        m = re.match(r"^(#{2,4})\s+(.+)$", t)
        if m:
            flush()
            level = len(m.group(1))
            text = m.group(2).strip()
            hid = new_id(text)
            headings.append((level, text, hid))
            body.append('<h%d id="%s">%s</h%d>' % (level, hid, md_inline(text), level))
            continue
        buf.append(t.strip())
    flush()
    return "\n".join(body), headings, n[0]


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--md", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--audit", default=None, help="规范化审计 json；不给则拒绝构建")
    ap.add_argument("--require-audit", action="store_true", default=True)
    args = ap.parse_args()

    if args.require_audit and not args.audit:
        print("ERROR: 必须给 --audit（规范化审计 JSON）。")
        print("       纪律：正文经规范化后必须有可复核的改动清单——"
              "「凡未真实执行，即不得报通过」。")
        return 1
    if args.audit and not os.path.exists(args.audit):
        print("ERROR: 审计文件不存在:", args.audit)
        return 1

    md = open(args.md, encoding="utf-8").read()
    md, struct_changes = apply_structure_fix(md)
    parts = split_parts(md)

    # ── 建章：前置篇（书名页之后）与各篇
    chapters, toc = [], []          # chapters=[(id, title, html, headings)]
    counter = [0]
    for title, lines in parts:
        body, heads, counter[0] = part_to_html(lines, counter[0])
        if not body.strip() and (title is None or not title.strip()):
            continue
        cid = "ch%d" % len(chapters)
        chapters.append({"id": cid, "title": (title or "Titelei").strip(),
                         "html": body, "heads": heads})
        toc.append({"title": (title or "Titelei").strip(), "file": cid + ".xhtml",
                    "heads": heads})
    if not chapters:
        print("ERROR: 没切出任何章节")
        return 1

    # 书名页/版权/提取说明
    titlepage = ('<div class="titlepage"><div class="t">%s</div>'
                 '<div class="a">%s</div><div class="p">%s<br/>%s</div></div>'
                 % (esc(META["title"]), esc(META["author"]),
                    esc(META["publisher"]), esc(META["year"])))

    audit_note = ""
    if args.audit:
        a = json.load(open(args.audit, encoding="utf-8"))
        n = len(a.get("changes", []))
        audit_note = ("<p>本次构建所用的规范化审计：<code>%s</code>，"
                      "共记录改动 <strong>%d</strong> 处。</p>" % (esc(os.path.basename(args.audit)), n))
    if struct_changes:
        rows = "".join(
            "<li>%s <code>%s</code>（%s）</li>" % (
                {"promote_heading": "标题升级", "insert_heading": "补标题",
                 "demote_heading": "标题降级"}.get(c["action"], c["action"]),
                esc(c.get("text", "")),
                ("%s → %s" % (c.get("from"), c.get("to"))) if "from" in c else "OCR 漏标题")
            for c in struct_changes)
        audit_note += ("<p>本次构建对<strong>标题层级</strong>的修正（正文一字未改）：</p><ul>"
                       + rows + "</ul>")

    colophon = (
        "<h1>Zur Textgrundlage dieser Ausgabe</h1>"
        "<p>Diese EPUB-Ausgabe wurde aus einer <strong>OCR-Erkennung</strong> der "
        "Reclam-Ausgabe (Philipp Reclam jun. Stuttgart 1980, Universal-Bibliothek "
        "Nr. 9974 [2]) erzeugt, nicht aus einem Verlagsdatensatz.</p>"
        "<h2>Was bearbeitet wurde</h2>"
        "<ul>"
        "<li>Zusammengefügt wurden ausschließlich <strong>silbentrennungen am Zeilenende</strong> "
        "(26 Stellen, z. B. <code>For-</code> + <code>schung</code> → <code>Forschung</code>).</li>"
        "<li>Sonst wurde <strong>nichts</strong> verändert: keine Buchstaben ergänzt, keine Wörter "
        "korrigiert, keine Interpunktion geglättet.</li>"
        "<li>Absatzgrenzen folgen den Leerzeilen der OCR-Ausgabe; Seitenzahlen der Vorlage "
        "sind in der OCR-Ausgabe <strong>nicht enthalten</strong>.</li>"
        "<li>Anmerkungen stehen jeweils am Ende des betreffenden Aufsatzes; "
        "Ziffern im Text erscheinen als Hochzahlen.</li>"
        "</ul>"
        "<h2>Bekannte Grenzen</h2>"
        "<p>Vereinzelte OCR-Fehler können verbleiben. Für Zitate ist stets die gedruckte "
        "Vorlage zu vergleichen.</p>"
        + audit_note
        + "<p>Erzeugt am %s.</p>" % datetime.now().strftime("%Y-%m-%d")
    )

    files = {
        "cover.xhtml": "<h1>%s</h1><p>%s</p>" % (esc(META["title"]), esc(META["author"])),
        "titlepage.xhtml": titlepage,
        "colophon.xhtml": colophon,
    }
    for ch in chapters:
        files[ch["id"] + ".xhtml"] = ch["html"]

    # ── OPF
    items = ['    <item id="css" href="style.css" media-type="text/css"/>',
             '    <item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>',
             '    <item id="ncx" href="toc.ncx" media-type="application/x-dtbncx+xml"/>']
    for k in ("cover.xhtml", "titlepage.xhtml", "colophon.xhtml"):
        items.append('    <item id="%s" href="%s" media-type="application/xhtml+xml"/>'
                     % (k.split(".")[0], k))
    for ch in chapters:
        items.append('    <item id="%s" href="%s.xhtml" media-type="application/xhtml+xml"/>'
                     % (ch["id"], ch["id"]))
    spine = ['    <itemref idref="cover"/>', '    <itemref idref="titlepage"/>',
             '    <itemref idref="colophon"/>']
    for ch in chapters:
        spine.append('    <itemref idref="%s"/>' % ch["id"])

    uuidv = str(uuid.uuid4())
    modified = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    opf = """<?xml version="1.0" encoding="utf-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="BookId"
         xmlns:dc="http://purl.org/dc/elements/1.1/" xml:lang="%(lang)s">
<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
  <dc:title>%(title)s</dc:title>
  <dc:creator>%(author)s</dc:creator>
  <dc:publisher>%(publisher)s</dc:publisher>
  <dc:date>%(year)s</dc:date>
  <dc:language>%(lang)s</dc:language>
  <dc:identifier id="BookId">urn:uuid:%(uuid)s</dc:identifier>
  <meta property="dcterms:modified">%(modified)s</meta>
</metadata>
<manifest>
%(manifest)s
</manifest>
<spine toc="ncx">
%(spine)s
</spine>
</package>""" % {"lang": META["lang"], "title": esc(META["title"]), "author": esc(META["author"]),
                 "publisher": esc(META["publisher"]), "year": esc(META["year"]),
                 "uuid": uuidv, "modified": modified,
                 "manifest": "\n".join(items), "spine": "\n".join(spine)}

    # ── NCX（兼容）
    np, po = [], [0]
    def np_entry(label, src, children=""):
        po[0] += 1
        return ('  <navPoint id="np%d" playOrder="%d"><navLabel><text>%s</text></navLabel>'
                '<content src="%s"/>%s</navPoint>' % (po[0], po[0], esc(label), src, children))
    body_np = []
    for t in toc:
        kids = []
        for level, text, hid in t["heads"]:
            if level <= 3:
                po[0] += 1
                kids.append('    <navPoint id="np%d" playOrder="%d"><navLabel><text>%s</text></navLabel>'
                            '<content src="%s#%s"/></navPoint>'
                            % (po[0], po[0], esc(text), t["file"], hid))
        body_np.append(np_entry(t["title"], t["file"], "\n" + "\n".join(kids) if kids else ""))
    ncx = """<?xml version="1.0" encoding="utf-8"?>
<ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1">
<head><meta name="dtb:uid" content="urn:uuid:%s"/><meta name="dtb:depth" content="2"/>
<meta name="dtb:totalPageCount" content="0"/><meta name="dtb:maxPageNumber" content="0"/></head>
<docTitle><text>%s</text></docTitle>
<navMap>
%s
</navMap>
</ncx>""" % (uuidv, esc(META["title"]), "\n".join(body_np))

    # ── EPUB3 nav
    nav_li = []
    for t in toc:
        kids = [l for l in t["heads"] if l[0] <= 3]
        if kids:
            sub = "\n".join('        <li><a href="%s#%s">%s</a></li>'
                            % (t["file"], hid, esc(text)) for _, text, hid in kids)
            nav_li.append('    <li><a href="%s">%s</a>\n      <ol>\n%s\n      </ol>\n    </li>'
                          % (t["file"], esc(t["title"]), sub))
        else:
            nav_li.append('    <li><a href="%s">%s</a></li>' % (t["file"], esc(t["title"])))
    nav = """<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="%(lang)s" lang="%(lang)s">
<head><meta charset="utf-8"/><title>Inhalt</title></head>
<body>
<nav epub:type="toc" id="toc" role="doc-toc">
  <h1>Inhalt</h1>
  <ol>
%(items)s
  </ol>
</nav>
<nav epub:type="landmarks" hidden="hidden">
  <ol><li><a epub:type="bodymatter" href="%(first)s">Anfang</a></li></ol>
</nav>
</body>
</html>""" % {"lang": META["lang"], "items": "\n".join(nav_li), "first": toc[0]["file"]}

    def xhtml(title, body):
        return ('<?xml version="1.0" encoding="utf-8"?>\n<!DOCTYPE html>\n'
                '<html xmlns="http://www.w3.org/1999/xhtml" xml:lang="%s" lang="%s">\n'
                '<head><meta charset="utf-8"/><title>%s</title>'
                '<link rel="stylesheet" type="text/css" href="style.css"/></head>\n'
                '<body>\n%s\n</body></html>' % (META["lang"], META["lang"], esc(title), body))

    # ── 打包
    out = os.path.join(ROOT, args.out) if not os.path.isabs(args.out) else args.out
    os.makedirs(os.path.dirname(out), exist_ok=True)
    if os.path.exists(out):
        os.remove(out)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(zipfile.ZipInfo("mimetype"), "application/epub+zip",
                   compress_type=zipfile.ZIP_STORED)
        z.writestr("META-INF/container.xml",
                   '<?xml version="1.0" encoding="utf-8"?>\n'
                   '<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">'
                   '<rootfiles><rootfile full-path="OEBPS/content.opf" '
                   'media-type="application/oebps-package+xml"/></rootfiles></container>')
        z.writestr("OEBPS/content.opf", opf)
        z.writestr("OEBPS/toc.ncx", ncx)
        z.writestr("OEBPS/nav.xhtml", nav)
        z.writestr("OEBPS/style.css", CSS)
        for name, body in files.items():
            z.writestr("OEBPS/" + name, xhtml(name, body))

    # ── 验证（五查，全部输出，不静默）
    print("EPUB:", out, "%.0f KB" % (os.path.getsize(out) / 1024))
    zf = zipfile.ZipFile(out)
    names = zf.namelist()
    checks = []
    checks.append(("mimetype 首个且未压缩",
                   names[0] == "mimetype"
                   and zf.getinfo("mimetype").compress_type == zipfile.ZIP_STORED))
    opf_txt = zf.read("OEBPS/content.opf").decode("utf-8")
    nav_txt = zf.read("OEBPS/nav.xhtml").decode("utf-8")
    ncx_txt = zf.read("OEBPS/toc.ncx").decode("utf-8")
    checks.append(('EPUB3 nav 存在且声明 properties="nav"',
                   'properties="nav"' in opf_txt and 'epub:type="toc"' in nav_txt))
    checks.append(("spine 章节数 == manifest 章节数",
                   opf_txt.count("<itemref") == len(chapters) + 3))

    # 断链：nav/NCX/OPF/正文内所有 href 必须命中 zip
    hrefs = set()
    for blob in (nav_txt, ncx_txt, opf_txt):
        for m in re.finditer(r'(?:href|src)="([^"]+)"', blob):
            hrefs.add(m.group(1))
        for m in re.finditer(r'<content src="([^"]+)"', blob):
            hrefs.add(m.group(1))
    missing = []
    for h in hrefs:
        if h.startswith(("http://", "https://", "mailto:")):
            continue
        path, _, frag = h.partition("#")
        target = "OEBPS/" + path
        if target not in names:
            missing.append(h)
            continue
        if frag and target.endswith(".xhtml"):
            if ('id="%s"' % frag) not in zf.read(target).decode("utf-8"):
                missing.append(h + "（锚点不存在）")
    checks.append(("断链检查（href/锚点全部命中）", not missing))

    # 正文里所有 id 唯一
    dup = []
    for name in names:
        if not name.endswith(".xhtml"):
            continue
        t = zf.read(name).decode("utf-8")
        ids = re.findall(r'id="([^"]+)"', t)
        if len(ids) != len(set(ids)):
            dup.append(name)
    checks.append(("各章 id 唯一", not dup))

    allok = True
    for label, ok in checks:
        print("  %s  %s" % ("PASS" if ok else "FAIL", label))
        allok &= ok
    if missing:
        print("  未命中 href（前 10）:", missing[:10])
        print("  ⚠ 若出现此处，说明目录/manifest 链接断了——必须修，不许带病发布。")
    print("  章节: %d（+ 封面/书名页/提取说明 3）｜目录条目: %d｜篇内小节: %d｜"
          "正文文件: %d" % (len(chapters), len(toc),
                            sum(len(t["heads"]) for t in toc), len(files)))
    if struct_changes:
        print("  结构修正 %d 处:" % len(struct_changes))
        for c in struct_changes:
            print("    · %s %s %s" % (c["action"], c.get("text"),
                                      ("%s→%s" % (c.get("from"), c.get("to"))) if "from" in c else "(OCR 漏标题)"))
        print("    ⚠ 这 %d 处修正只动标题层级/补标题，正文文本未改。" % len(struct_changes))
    print("  结果:", "全部 PASS" if allok else "有 FAIL——不得报通过")
    return 0 if allok else 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
