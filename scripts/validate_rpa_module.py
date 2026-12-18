#!/usr/bin/env python3
"""Static validator for ShadowBot (影刀) RPA Python modules.

Checks:
  1. Invisible / zero-width characters that cause ShadowBot's
     `SyntaxError: invalid character in identifier`.
  2. Python syntax (AST parse).
  3. Python 3.10 engine compatibility issues documented by ShadowBot
     (deprecated threading methods, json.load encoding=...).
  4. Verified ShadowBot xbot SDK & official-doc typo traps:
     - `xbot.mobile.u2.connect` (must use `from xbot.mobile import u2`)
     - `show_notification` (actual SDK name: `show_notifycation`)
     - `get_orientation` / `set_orientation` (actual SDK: `getoriention`/`setoriention`)
     - `merge_pdfs(..., password=...)` (actual kwarg: `passwords=...`)
     - `unzip(..., unzip_dir_pat=...)` (actual kwarg: `unzip_dir_path=...`)
     - `force_img_ENG` (actual kwarg: `force_ime_ENG`)
     - `xbot.baidu.BaiduAI` (actual path: `xbot.ai.BaiduAI` or `xbot.ai.baidu.BaiduAI`)
     - `paste_range(` (deprecated -> `paste_range_ex(`)
     - Positional 2nd arg passed to `.find(sel, 10)` / `.find_all(sel, 10)` (must be `timeout=10`)
     - `xbot.print(..., file=...)` or `flush=...`
     - Bare `time.sleep(` warning (prefer `xbot.sleep(` for stop-button responsiveness)
     - Missing `def main(args):` informational warning

Exit codes:
  0 - No errors (warnings may still be printed)
  1 - One or more errors found
  2 - Usage / file not found error
"""

from __future__ import annotations

import ast
import pathlib
import sys
from dataclasses import dataclass
from typing import List

INVISIBLE_CHARS = {
    "\u200b": "ZERO WIDTH SPACE",
    "\u200c": "ZERO WIDTH NON-JOINER",
    "\u200d": "ZERO WIDTH JOINER",
    "\ufeff": "BOM / ZERO WIDTH NO-BREAK SPACE",
    "\u00a0": "NO-BREAK SPACE",
    "\u3000": "IDEOGRAPHIC FULL-WIDTH SPACE",
}


@dataclass
class Issue:
    severity: str  # "ERROR" | "WARN"
    line: int
    code: str
    message: str


def _get_attr_chain(node: ast.AST) -> str:
    parts: List[str] = []
    cur = node
    while True:
        if isinstance(cur, ast.Attribute):
            parts.append(cur.attr)
            cur = cur.value
        elif isinstance(cur, ast.Call):
            cur = cur.func
        elif isinstance(cur, ast.Name):
            parts.append(cur.id)
            break
        else:
            break
    return ".".join(reversed(parts))


def check_file(path: pathlib.Path) -> List[Issue]:
    issues: List[Issue] = []
    raw_bytes = path.read_bytes()
    try:
        text = raw_bytes.decode("utf-8")
    except UnicodeDecodeError as exc:
        return [Issue("ERROR", 1, "ENCODING", f"File is not valid UTF-8: {exc}")]

    # 1. Check invisible characters outside comments/strings (line-level scan)
    for lineno, line in enumerate(text.splitlines(), start=1):
        for ch, name in INVISIBLE_CHARS.items():
            # Allow UTF-8 BOM only if stripped? Better flag BOM & invisible chars everywhere except inside string literals;
            # here we check code prefix before '#' and non-quoted areas conservatively.
            if ch in line:
                # Ignore full-width spaces inside Chinese string literals or comments
                stripped = line.split("#", 1)[0]
                if ch == "\u3000" and ("'" in stripped or '"' in stripped or ch not in stripped):
                    continue
                if ch in stripped:
                    issues.append(
                        Issue(
                            "ERROR",
                            lineno,
                            "INVISIBLE_CHAR",
                            f"Found invisible character U+{ord(ch):04X} ({name}) which can break ShadowBot parser.",
                        )
                    )

    # 2. Syntax check
    try:
        tree = ast.parse(text, filename=str(path))
    except SyntaxError as exc:
        issues.append(
            Issue(
                "ERROR",
                exc.lineno or 1,
                "SYNTAX",
                f"SyntaxError: {exc.msg}",
            )
        )
        return issues

    # Track whether xbot.print is imported directly as `print`
    imported_xbot_print = False
    has_main_func = False

    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module == "xbot":
            for alias in node.names:
                if alias.name == "print" and (alias.asname is None or alias.asname == "print"):
                    imported_xbot_print = True

        if isinstance(node, ast.FunctionDef) and node.name == "main":
            has_main_func = True

        if isinstance(node, ast.Call):
            chain = _get_attr_chain(node.func)
            attr = node.func.attr if isinstance(node.func, ast.Attribute) else (
                node.func.id if isinstance(node.func, ast.Name) else ""
            )
            kw_names = {kw.arg for kw in node.keywords if kw.arg is not None}

            # Official SDK spelling & doc-typo traps
            if attr == "show_notification":
                issues.append(
                    Issue(
                        "ERROR",
                        node.lineno,
                        "SDK_TYPO",
                        "ShadowBot SDK spells this `show_notifycation` (with 'y'), not `show_notification`.",
                    )
                )

            if attr in ("get_orientation", "set_orientation"):
                fixed = attr.replace("_orientation", "oriention")
                issues.append(
                    Issue(
                        "ERROR",
                        node.lineno,
                        "SDK_TYPO",
                        f"ShadowBot MobileSession spells this `{fixed}`, not `{attr}`.",
                    )
                )

            if chain.startswith("xbot.mobile.u2.") or chain.startswith("xbot.mobile.appium."):
                sub = chain.split(".")[2]
                issues.append(
                    Issue(
                        "ERROR",
                        node.lineno,
                        "MOBILE_IMPORT",
                        f"`{chain}` fails at runtime; use `from xbot.mobile import {sub}` and call `{sub}.connect(...)`.",
                    )
                )

            if chain.startswith("xbot.baidu."):
                issues.append(
                    Issue(
                        "ERROR",
                        node.lineno,
                        "AI_IMPORT",
                        f"`{chain}` is a known doc typo; use `xbot.ai.BaiduAI(...)` or `xbot.ai.baidu.BaiduAI(...)`.",
                    )
                )

            if attr == "merge_pdfs" and "password" in kw_names:
                issues.append(
                    Issue(
                        "ERROR",
                        node.lineno,
                        "PDF_KWARG",
                        "`xbot.pdf.merge_pdfs` expects `passwords=[...]` (plural), not `password=`.",
                    )
                )

            if attr == "unzip" and "unzip_dir_pat" in kw_names:
                issues.append(
                    Issue(
                        "ERROR",
                        node.lineno,
                        "XZIP_KWARG",
                        "`xbot.xzip.unzip` expects `unzip_dir_path=...`, not `unzip_dir_pat=`.",
                    )
                )

            if "force_img_ENG" in kw_names:
                issues.append(
                    Issue(
                        "ERROR",
                        node.lineno,
                        "IME_KWARG",
                        "Keyword argument is `force_ime_ENG`, not `force_img_ENG`.",
                    )
                )

            if attr == "paste_range":
                issues.append(
                    Issue(
                        "WARN",
                        node.lineno,
                        "DEPRECATED_API",
                        "`WorkSheet.paste_range()` is deprecated; prefer `paste_range_ex(...)`.",
                    )
                )

            # Keyword-only timeout check on xbot window/browser find methods
            if attr in (
                "find",
                "find_all",
                "find_by_css",
                "find_all_by_css",
                "find_by_xpath",
                "find_all_by_xpath",
            ) and len(node.args) >= 2:
                # Ignore str.find(sub, start) heuristically when 1st arg is obvious non-selector?
                # Flag as WARN to avoid false positives on str.find(), since browser/window find requires timeout=...
                if attr != "find":
                    issues.append(
                        Issue(
                            "WARN",
                            node.lineno,
                            "KWONLY_TIMEOUT",
                            f"`{attr}(selector, *, timeout=...)` takes `timeout` as a keyword-only argument in xbot SDK.",
                        )
                    )
                elif any(tok in chain.lower() for tok in ("win", "wnd", "browser", "page", "web", "app", "el")):
                    issues.append(
                        Issue(
                            "WARN",
                            node.lineno,
                            "KWONLY_TIMEOUT",
                            f"`{chain}(selector, *, timeout=...)` takes `timeout` as a keyword-only argument in xbot SDK.",
                        )
                    )

            # Python 3.10 ShadowBot engine upgrade incompatibilities
            if attr in ("getName", "setName", "isDaemon", "setDaemon") and "thread" in chain.lower():
                issues.append(
                    Issue(
                        "ERROR",
                        node.lineno,
                        "PY310_THREADING",
                        f"`{chain}()` is incompatible with ShadowBot Python 3.10; use `.name` / `.daemon` attributes.",
                    )
                )

            if chain in ("json.load", "json.loads") and "encoding" in kw_names:
                issues.append(
                    Issue(
                        "ERROR",
                        node.lineno,
                        "PY310_JSON",
                        "`json.load(..., encoding=...)` was removed in Python 3.9+; pass `encoding=` to `open()` instead.",
                    )
                )

            # xbot.print file/flush pitfall
            if (chain == "xbot.print" or (attr == "print" and imported_xbot_print)) and (
                "file" in kw_names or "flush" in kw_names
            ):
                issues.append(
                    Issue(
                        "WARN",
                        node.lineno,
                        "XBOT_PRINT",
                        "`xbot.print` does not support `file`/`flush`; use `builtins.print` for custom streams.",
                    )
                )

            # time.sleep vs xbot.sleep
            if chain == "time.sleep":
                issues.append(
                    Issue(
                        "WARN",
                        node.lineno,
                        "TIME_SLEEP",
                        "Prefer `xbot.sleep(...)` over `time.sleep(...)` so ShadowBot's Stop button can interrupt cleanly.",
                    )
                )

    if not has_main_func:
        issues.append(
            Issue(
                "WARN",
                1,
                "NO_MAIN",
                "No `def main(args):` found (fine for helper modules imported via `from . import ...` or 「调用模块」).",
            )
        )

    return issues


def main(argv: List[str]) -> int:
    if len(argv) < 2:
        print("Usage: validate_rpa_module.py <file1.py> [file2.py ...]")
        return 2

    total_errors = 0
    for arg in argv[1:]:
        p = pathlib.Path(arg)
        if not p.exists():
            print(f"[ERROR] File not found: {p}")
            return 2
        issues = check_file(p)
        errors = [i for i in issues if i.severity == "ERROR"]
        warns = [i for i in issues if i.severity == "WARN"]
        total_errors += len(errors)
        status = "PASS" if not errors else "FAIL"
        print(f"=== {status}: {p} ({len(errors)} errors, {len(warns)} warnings) ===")
        for item in sorted(issues, key=lambda x: (x.line, x.severity)):
            print(f"  L{item.line:<4} [{item.severity}] {item.code}: {item.message}")

    return 1 if total_errors > 0 else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
