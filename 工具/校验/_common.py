# -*- coding: utf-8 -*-
"""校验公共件：路径锚定、子进程调用（文件重定向，不用管道）、报告汇总。

见 docs/infra-audit.md：
- 路径规则：一律由 __file__ 锚定，禁止裸文件名 + os.chdir()。
- 子进程输出走**文件重定向**（stdout=fh）而非 PIPE——避免受限环境下的命名管道限制。
"""
import subprocess
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent.parent
CHECK_DIR = Path(__file__).resolve().parent
TMP_DIR = ROOT / "_tmp"
TMP_DIR.mkdir(exist_ok=True)

PASS, FAIL, SKIP = "PASS", "FAIL", "SKIP"


def run(cmd: list, log_name: str, timeout: int = 900):
    """跑一个命令，输出写到 _tmp/<log_name>；返回 (returncode, 输出文本)。

    源缺失导致脚本自己退出非零时，由调用方判为 SKIP/FAIL，不在此处抛异常。
    """
    log = TMP_DIR / log_name
    with open(log, "w", encoding="utf-8", errors="replace") as fh:
        try:
            rc = subprocess.run([sys.executable, *cmd], cwd=str(ROOT),
                                stdout=fh, stderr=subprocess.STDOUT,
                                timeout=timeout).returncode
        except subprocess.TimeoutExpired:
            return 124, f"(timeout > {timeout}s)"
        except OSError as e:  # 解释器/脚本不存在等
            return 127, str(e)
    return rc, log.read_text(encoding="utf-8", errors="replace")


class Report:
    """汇总表：每行 (名称, 状态, 说明)。"""

    def __init__(self):
        self.rows = []

    def add(self, name, status, note=""):
        self.rows.append((name, status, note))
        print("  %-6s %-26s %s" % (status, name, note))

    def summary(self) -> int:
        n_fail = sum(1 for _, s, _ in self.rows if s == FAIL)
        n_pass = sum(1 for _, s, _ in self.rows if s == PASS)
        n_skip = sum(1 for _, s, _ in self.rows if s == SKIP)
        print("\n汇总：PASS %d ｜ SKIP %d ｜ FAIL %d" % (n_pass, n_skip, n_fail))
        return 1 if n_fail else 0
