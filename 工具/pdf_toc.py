# -*- coding: utf-8 -*-
"""PDF 目录书签工具：解析目录页 -> 结构化 JSON -> 注入三级书签 -> 跳转校验

用法：
  python 工具/pdf_toc.py "<pdf>" --dry            # 只解析与校验
  python 工具/pdf_toc.py "<pdf>" --write          # 注入书签（生成副本）+ 落 JSON + 校验
可选：--toc-pages 17-28   --offset 30   --out-suffix " (with bookmarks)"
"""
import argparse, io, json, os, re, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
import pypdfium2 as pdfium

PART_RE = re.compile(r'^PART\s+([IVXL]+)\s+(.*?)\s+(\d{1,4})\s*$')
APPENDIX_RE = re.compile(r'^APPENDIX\s+([A-Z])\s+(.*?)\s+(\d{1,4})\s*$')
PLAIN_RE = re.compile(r'^(REFERENCES|INDEX|BIBLIOGRAPHY|GLOSSARY)\s+(\d{1,4})\s*$')
SEC_RE = re.compile(r'^(\d{1,2}(?:\.\d{1,2}){1,2})\s*([A-Za-z].*?)\s+(\d{1,4})[A-Za-z]?\s*$')
CH_RE = re.compile(r'^(\d{1,2})\s*([A-Z].*?)\s+(\d{1,4})[A-Za-z]?\s*$')
CHAL_RE = re.compile(r'^Challenge:\s*(.*?)\s+(\d{1,4})\s*$')
ROMAN_ONLY = re.compile(r'^[ivxlcdm]{1,7}$', re.I)
NOISE = re.compile(r'^(table of contents|contents)\b', re.I)
HEADER_EXCL = re.compile(r'(list of challenges|table of contents|^\s*contents)', re.I)
HEADER_KW = re.compile(r'(chapter|part|appendix|references|index|preface)', re.I)


def page_texts(doc, lo, hi):
    for i in range(lo, min(hi, len(doc))):
        tp = doc[i].get_textpage()
        yield i, tp.get_text_range()
        tp.close()


def find_toc_pages(doc):
    flags = []
    for i, t in page_texts(doc, 0, 60):
        low = t.lower()
        has_title = 'table of contents' in low or re.match(r'^\s*contents', low)
        sec_like = len(re.findall(r'^\d{1,2}\.\d{1,2}\s*\S', t, re.M))
        flags.append((i, bool(has_title) or sec_like >= 3))
    best = cur = None
    for i, f in flags:
        if f:
            cur = (cur[0], i) if cur else (i, i)
            if best is None or (cur[1] - cur[0]) > (best[1] - best[0]):
                best = cur
        else:
            cur = None
    return best


def parse_toc(text):
    # 预处理①：拆开被合并的行，如 "4.3 Other Modes ... 127 * 4.3.1 Stasis ... 127"
    text = re.sub(r'(\d{1,4})\s*\*\s*(?=\d+\.\d+)', r'\1\n* ', text)
    # 预处理②：删掉与 PART 同行的罗马页码前置项（如 "Preface vii PART I ... 1" 里的 "Preface vii"）
    text = re.sub(r'(?i)\b(preface|foreword|acknowledgments)\s+[ivxlcdm]+\s+(?=PART\s+[IVXL]+\b)', '', text)
    items, pending, unmatched = [], '', []
    for raw in text.split('\n'):
        line = raw.strip()
        if not line or ROMAN_ONLY.match(line):
            continue
        line = re.sub(r'^(?:[ivxlcdm]{1,7}\s+)?contents\b\s*[ivxlcdm]{0,7}\s*', '', line, flags=re.I).strip()
        line = re.sub(r'^\*\s*', '', line)
        if not line or NOISE.match(line):
            continue
        cand = (pending + ' ' + line).strip() if pending else line
        pending = ''
        m = PART_RE.match(cand)
        if m:
            items.append({'level': 1, 'kind': 'part', 'num': m.group(1),
                          'title': f'PART {m.group(1)} {m.group(2).strip()}', 'page': int(m.group(3))})
            continue
        m = APPENDIX_RE.match(cand)
        if m:
            items.append({'level': 2, 'kind': 'appendix', 'num': m.group(1),
                          'title': f'APPENDIX {m.group(1)} {m.group(2).strip()}', 'page': int(m.group(3))})
            continue
        m = PLAIN_RE.match(cand)
        if m:
            items.append({'level': 2, 'kind': 'plain', 'num': '',
                          'title': m.group(1).strip(), 'page': int(m.group(2))})
            continue
        m = SEC_RE.match(cand)
        if m:
            dots = m.group(1).count('.')
            items.append({'level': 3 if dots == 1 else 4, 'kind': 'section',
                          'num': m.group(1), 'title': f'{m.group(1)} {m.group(2).strip()}',
                          'page': int(m.group(3))})
            continue
        m = CH_RE.match(cand)
        if m:
            items.append({'level': 2, 'kind': 'chapter', 'num': m.group(1),
                          'title': f'{m.group(1)} {m.group(2).strip()}', 'page': int(m.group(3))})
            continue
        m = CHAL_RE.match(cand)
        if m:
            items.append({'level': 5, 'kind': 'challenge', 'num': '',
                          'title': 'Challenge: ' + m.group(1).strip(), 'page': int(m.group(2))})
            continue
        if not re.search(r'\d{1,4}\s*$', cand) and len(cand) > 3:
            pending = cand
            continue
        unmatched.append(cand)
    return items, unmatched


def fix_pages(items):
    """目录页码大体应随条目递增；对违反者做前缀补全（OCR 丢位，如 111→771）或按上下文插值。
    返回修正日志 [(序号, 标题, 原值, 新值, 方式)]"""
    log = []
    idxs = [i for i, it in enumerate(items) if it.get('page')]
    for k, i in enumerate(idxs):
        it = items[i]
        prev = items[idxs[k - 1]]['page'] if k > 0 else 0
        nxt = None
        for j in idxs[k + 1:]:
            if items[j]['page'] > prev:
                nxt = items[j]['page']
                break
        p = it['page']
        if p > prev and (nxt is None or p <= nxt):
            continue
        best = None
        for pre in range(1, 10):                     # 前缀补全：111 → 711/811…
            cand = int(f'{pre}{p}')
            if cand > prev and (nxt is None or cand <= nxt):
                if best is None or cand < best:
                    best = cand
        if best is None:
            best = prev + 1                           # 兜底：紧接前一条
            way = 'interp'
        else:
            way = 'prefix'
        it['page_raw'] = p
        it['page'] = best
        it['fixed'] = way
        log.append((i, it['title'], p, best, way))
    return log


STOP = {'with', 'from', 'that', 'this', 'into', 'over', 'their', 'other', 'more', 'than',
        'systems', 'system', 'modeling', 'model', 'using', 'some', 'when', 'what'}


def norm_key(s):
    return re.sub(r'[^a-z0-9]+', '', s.lower())


NUM_PREFIX = re.compile(r'^\s*(?:part\s+[ivxl]+|appendix\s+[a-z]|\d+(?:\.\d+)*)\s*', re.I)


def title_key(title):
    """标题关键词：去掉编号前缀后归一化（PDF 里编号与标题常不相邻）"""
    t = NUM_PREFIX.sub('', title).strip()
    return norm_key(t)[:30] or norm_key(title)[:30]


def anchor_items(doc, items, pmap, offset, body_lo, body_hi, window=8):
    """正文锚定（保守版）：
    ① 基线页强匹配且目录页码不倒退 → 保持（kept）；
    ② 否则先在基线附近窗口找（window）；③ 仅当目录页码"可疑倒退"（< 前一条-5）才全文找（限定正文区）；
    ④ 仍找不到 → 保留基线页码并标 none（不改动）。"""
    n = len(doc)
    cache = {}
    def pt(i):
        if i not in cache:
            tp = doc[i].get_textpage()
            cache[i] = norm_key(tp.get_text_range())
            tp.close()
        return cache[i]
    stats = {'kept': 0, 'window': 0, 'full': 0, 'none': 0, 'suspect_kept': 0, 'fixed': []}
    prev_page, prev_pdf = 0, body_lo - 1
    for it in items:
        if not it.get('page'):
            continue
        base = resolve_page(it, pmap, offset, n, use_anchor=False)
        key = title_key(it['title'])
        in_body = base is not None and body_lo <= base <= body_hi
        ok_base = bool(key) and in_body and (key in pt(base))
        suspect = it['page'] < prev_page - 5          # 目录页码明显倒退 → 疑似 OCR 错
        if ok_base and not suspect:
            it['page_pdf'] = base
            stats['kept'] += 1
        else:
            anchor = base if base is not None else body_lo
            lo = max(body_lo, anchor - window)
            hi2 = min(body_hi, anchor + window)
            cands = [j for j in range(lo, hi2 + 1) if key and key in pt(j)]
            if cands:
                pick = min(cands, key=lambda j: abs(j - anchor))
                it['page_pdf'] = pick
                stats['window'] += 1
                if pick != base:
                    stats['fixed'].append((it['title'], it['page'], pick))
            elif suspect:
                full = [j for j in range(max(body_lo, prev_pdf + 1), body_hi + 1) if key and key in pt(j)]
                if full:
                    it['page_pdf'] = full[0]
                    stats['full'] += 1
                    stats['fixed'].append((it['title'], it['page'], full[0]))
                else:
                    it['page_pdf'] = base
                    stats['none'] += 1
            else:
                it['page_pdf'] = base
                stats['suspect_kept'] += 1
        prev_page = it['page']
        if it.get('page_pdf') is not None:
            prev_pdf = it['page_pdf']
    return stats


def build_page_map(doc, from_index):
    pmap, samples, bad_mono, prev = {}, [], 0, 0
    tail = re.compile(r'(\d{1,4})\s*$')
    head = re.compile(r'^\s*(\d{1,4})\b')
    for i in range(from_index, len(doc)):
        tp = doc[i].get_textpage(); t = tp.get_text_range(); tp.close()
        lines = [l.strip() for l in t.split('\n') if l.strip()]
        if not lines:
            continue
        h0 = lines[0]
        if HEADER_EXCL.search(h0):
            continue
        page_no = None
        m = head.match(h0)
        if m and len(h0) > 12 and HEADER_KW.search(h0):
            page_no = int(m.group(1))
        if page_no is None:
            m = tail.search(h0)
            if m and HEADER_KW.search(h0):
                page_no = int(m.group(1))
        if page_no is None and re.fullmatch(r'\d{1,4}', lines[-1]):
            page_no = int(lines[-1])
        if not page_no or not (1 <= page_no <= 1200):
            continue
        if prev and page_no < prev:
            bad_mono += 1
            continue
        if page_no not in pmap:
            pmap[page_no] = i
            if len(samples) < 8:
                samples.append((page_no, i))
        prev = max(prev, page_no)
    return pmap, samples, bad_mono


def resolve_page(it, pmap, offset, n, use_anchor=True):
    if use_anchor and it.get('page_pdf') is not None:
        idx = it['page_pdf']
        return idx if 0 <= idx < n else None
    if not it.get('page'):
        return None
    idx = pmap.get(it['page'])
    if idx is None:
        idx = it['page'] + offset - 1
    return idx if 0 <= idx < n else None


def hit_ok(doc, idx, item):
    tp = doc[idx].get_textpage()
    t = norm_key(tp.get_text_range())
    tp.close()
    ttl = re.sub(r'^(challenge|process point)\s*:?\s*', '', item['title'], flags=re.I)
    key = title_key(ttl)
    return (not key) or (key in t)


def verify_raw(doc, items, pmap, offset):
    """锚定前基线：目录页码（经映射/偏移）直读 PDF，看目标页是否含标题关键词"""
    ok = fail = 0
    fails = []
    for it in items:
        if not it.get('page'):
            continue
        idx = resolve_page(it, pmap, offset, len(doc), use_anchor=False)
        if idx is None:
            fail += 1; continue
        if hit_ok(doc, idx, it):
            ok += 1
        else:
            fail += 1
            if len(fails) < 8:
                tp = doc[idx].get_textpage(); head = tp.get_text_range().strip().splitlines()
                tp.close()
                fails.append((it, f'PDF p{idx+1} 首行={head[0][:50] if head else "?"}'))
    return ok, fail, fails


def verify_outline(path, n):
    """交付校验：读回书签，逐条检查目标页是否含标题关键词"""
    chk = pdfium.PdfDocument(path)
    nodes = list(chk.get_toc())
    ok = fail = 0
    fails = []
    for node in nodes:
        title = getattr(node, 'title', '') or ''
        pi = getattr(node, 'page_index', None)
        if pi is None or not (0 <= pi < n):
            fail += 1; continue
        if hit_ok(chk, pi, {'title': title}):
            ok += 1
        else:
            fail += 1
            if len(fails) < 8:
                fails.append((title, pi))
    chk.close()
    return len(nodes), ok, fail, fails


def write_bookmarks(src, dst, items, pmap, offset):
    from pypdf import PdfWriter
    writer = PdfWriter(clone_from=src)
    n = len(writer.pages)
    stack, added = {}, 0
    for it in items:
        idx = resolve_page(it, pmap, offset, n)
        if idx is None:
            continue
        parent = None
        for lv in range(it['level'] - 1, 0, -1):
            if lv in stack:
                parent = stack[lv]; break
        node = writer.add_outline_item(it['title'], idx, parent=parent)
        stack[it['level']] = node
        for lv in [k for k in stack if k > it['level']]:
            del stack[lv]
        added += 1
    with open(dst, 'wb') as f:
        writer.write(f)
    return added


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('pdf')
    ap.add_argument('--dry', action='store_true')
    ap.add_argument('--write', action='store_true')
    ap.add_argument('--toc-pages', default='')
    ap.add_argument('--offset', type=int, default=30)
    ap.add_argument('--no-anchor', action='store_true')
    a = ap.parse_args()

    doc = pdfium.PdfDocument(a.pdf)
    n = len(doc)
    print(f'文件: {os.path.basename(a.pdf)} | 页数: {n}')

    if a.toc_pages:
        lo, hi = (int(x) for x in a.toc_pages.split('-'))
    else:
        span = find_toc_pages(doc)
        if not span:
            print('未找到目录页，请用 --toc-pages 指定'); return
        lo, hi = span[0] + 1, span[1] + 1
    print(f'目录页(1-based): {lo}-{hi}')

    toc_text = '\n'.join(t for _, t in page_texts(doc, lo - 1, hi))
    items, unmatched = parse_toc(toc_text)
    kinds = {k: sum(1 for i in items if i['kind'] == k)
             for k in ('part', 'appendix', 'chapter', 'section', 'plain', 'challenge')}
    print('解析条目: {0} | {1} | 未匹配行={2}'.format(
        len(items), ' '.join(f'{k}={v}' for k, v in kinds.items() if v), len(unmatched)))

    pmap, samples, bad_mono = build_page_map(doc, hi)
    print(f'页码映射: {len(pmap)} 个（丢弃非单调 {bad_mono}）')
    for bp, idx in samples:
        print(f'   书内 p{bp} -> PDF 第 {idx+1} 页')
    if unmatched:
        print('未匹配行（前 6）:')
        for u in unmatched[:6]:
            print('   ', u[:95])

    ok, fail, fails = verify_raw(doc, items, pmap, a.offset)
    print(f'\n目录页码直读命中: {ok} / 失败 {fail}（锚定前基线）')
    for it, why in fails[:6]:
        print(f'   ✗ 书内p{it["page"]} {it["title"][:44]} -> {why}')

    if not a.no_anchor:
        idx_entry = next((it for it in items if it['title'].strip().upper().startswith('INDEX')), None)
        body_hi = (idx_entry['page'] + a.offset - 1) if (idx_entry and idx_entry.get('page')) else n - 1
        stats = anchor_items(doc, items, pmap, a.offset, hi, body_hi)
        print("正文锚定: 保持 {kept} + 窗口修正 {window} + 全文修正 {full} + 保留基线(未匹配) {suspect_kept}/{none}".format(**stats))
        for title, old, new in stats.get('fixed', [])[:12]:
            print(f'   ~ {title[:44]:46} 目录p{old} -> PDF p{new+1}（书内{new+1-a.offset}）')

    if a.write:
        base = os.path.splitext(a.pdf)[0]
        dst = base + ' (with bookmarks).pdf'
        added = write_bookmarks(a.pdf, dst, items, pmap, a.offset)
        print(f'\n[书签] 写入 {added} 条 -> {os.path.basename(dst)}')
        out_json = os.path.join('原文', '政治经济学', 'extracted',
                                os.path.basename(base) + '_toc.json')
        os.makedirs(os.path.dirname(out_json), exist_ok=True)
        json.dump({'source': os.path.basename(a.pdf), 'toc_pages': [lo, hi], 'offset': a.offset,
                   'items': items}, open(out_json, 'w', encoding='utf-8'),
                  ensure_ascii=False, indent=1)
        print(f'[目录] {out_json}')
        # 交付校验：读回书签，逐条验证目标页
        total, vok, vfail, vfails = verify_outline(dst, n)
        print(f'[交付校验] 读回书签 {total} 条：跳转命中 {vok} / 失败 {vfail}')
        for title, pi in vfails[:6]:
            print(f'   ✗ {title[:52]} -> PDF p{pi+1}')
    doc.close()


def pmap_rev(pmap, idx):
    for bp, i in pmap.items():
        if i == idx:
            return bp
    return '?'


if __name__ == '__main__':
    main()
