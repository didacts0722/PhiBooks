# -*- coding: utf-8 -*-
"""一键全跑：所有校验器汇总输出。

    python 工具/校验/全跑.py

覆盖：
  1. 引文对拍      （四构建器，唯一权威源＝各构建器自身逻辑）
  2. 图形产物结构   （项目/**/图_*.html）
  3. 既有永久校验器 （根目录 validate_glossary.py / validate_viewpoints.py / verify_ch123.py）
                     —— 以子进程调用，不重复实现（契约：暂不搬迁）
  4. 用词分层      （「欲望 Begierde／承认 Anerkennung／觉察」的未限定用法，基线棘轮；
                     见 docs/规范.md 二·8／二·9）
  5. 默认假定      （层级提问须落判据；见 docs/规范.md 二·10）
  6. 观点库镜像    （docs/*观点库.md 必须等于 views_sync.py 渲染结果；JSON 是唯一源）

判定纪律（本脚本的核心逻辑）：
  · 跑到了并报 FAIL ⇒ FAIL（这是真问题）
  · 因**源缺失/崩溃**没跑成 ⇒ SKIP（对应审计发现 F2：原文/ 与 extracted/ 不入 git）
  · 只看**该脚本自己的标记行**，不看它内部调用别人时混进 stdout 的输出

已知暂缓项（见 docs/契约.md）：`verify_ch123.py` 内部会再调一次
`validate_viewpoints.py`，故本套件里观点库校验会被跑两次。去重属暂缓（根目录脚本不搬不改）。
另一处技术债：本文件第 4 段标签与 `术语限定.py` 文件名仍写「欲望」，而条目已迁为「想要」
（2026-09-06 迁移第一批）——改名会牵动引用，留待下次动 工具/校验/ 时一并处理。

退出码：任一 FAIL ⇒ 1；全 PASS/SKIP ⇒ 0。
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import PASS, FAIL, SKIP, ROOT, Report, run  # noqa: E402
import 图结构  # noqa: E402
import 引文对拍  # noqa: E402
import 术语限定  # noqa: E402
import 默认假定  # noqa: E402
import 观点镜像  # noqa: E402


def judge_marker(text, ok_marker, fail_marker):
    """通用判定：只看该脚本自己的标记行。"""
    if fail_marker in text:
        return FAIL, fail_marker
    if ok_marker in text:
        return PASS, ok_marker
    return SKIP, "无标记行（可能源缺失或崩溃）"


def judge_html_structure(text):
    """注释版结构：只看 标签配平 与 引文未命中标记，忽略内部子调用混入的输出。"""
    if "标签配平: FAIL" in text:
        return FAIL, "标签配平失败"
    m = re.search(r"引文未命中标记:\s*(\d+)", text)
    if not m:
        return SKIP, "无结构输出（源缺失或崩溃）"
    n = int(m.group(1))
    if "标签配平: PASS" in text and n == 0:
        return PASS, "标签配平 PASS｜未命中 0"
    return FAIL, "未命中标记 %d" % n


LEGACY = [
    ("术语主表校验", "工具/校验/validate_glossary.py", None, "全部通过", "[FAIL]"),
    ("观点库校验", "工具/校验/validate_viewpoints.py", None, "观点库校验：PASS", "观点库校验：FAIL"),
    ("注释版结构", "工具/校验/verify_ch123.py", judge_html_structure, None, None),
]


def main() -> int:
    rep = Report()
    print("\n== 1/6 引文对拍 ==")
    引文对拍.check(rep)
    print("\n== 2/6 图形产物结构 ==")
    图结构.check(rep)
    print("\n== 3/6 既有永久校验器（子进程调用，不重复实现） ==")
    for name, script, judge, ok_m, fail_m in LEGACY:
        if not (ROOT / script).exists():
            rep.add(name, SKIP, "脚本不存在")
            continue
        log = "chk_%s.log" % Path(script).stem
        rc, text = run([script], log)
        status, note = judge(text) if judge else judge_marker(text, ok_m, fail_m)
        if status == SKIP:
            # 区分「源缺失」与「校验器自己崩了」——这一步不能省：
            #   rc == 0 且无标记行 ⇒ 源缺失/自判跳过（契约发现 F2 的情形），记 SKIP
            #   rc != 0 且无 FAIL 标记 ⇒ 脚本异常退出 ⇒ **必须记 FAIL**
            #   （否则坏掉的源会静默通过：曾经 `13 PASS ｜ 1 SKIP` 退出码 0，
            #     而 viewpoints/base.json 当时已被 ASCII 双引号截断）
            if rc == 0:
                note = "无标记行（源缺失？）"
            else:
                status = FAIL
                note = "校验器异常退出 rc=%d 且无标记行 —— 看 _tmp/%s" % (rc, log)
        rep.add(name, status, note)
    print("\n== 4/6 用词分层（欲望／承认／觉察） ==")
    术语限定.check(rep)
    print("\n== 5/6 默认假定（层级提问须落判据） ==")
    默认假定.check(rep)
    print("\n== 6/6 观点库镜像（JSON → MD） ==")
    观点镜像.check(rep)
    return rep.summary()


if __name__ == "__main__":
    sys.exit(main())
