#!/usr/bin/env python3
"""Verify protected tokens and structural fidelity between two prose files."""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from collections.abc import Iterable
from difflib import SequenceMatcher
from pathlib import Path

PATTERNS = (
    ("code_fence", re.compile(r"```.*?```|~~~.*?~~~", re.DOTALL)),
    ("inline_code", re.compile(r"`[^`\n]+`")),
    ("quotation", re.compile(r'"[^"\n]+"|“[^”\n]+”|‘[^’\n]+’|「[^」\n]+」')),
    ("email", re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")),
    ("url", re.compile(r"https?://[^\s)>\]가-힣]+")),
    ("date", re.compile(r"(?<!\d)(?:19|20)\d{2}[./-]\d{1,2}[./-]\d{1,2}(?!\d)")),
    ("commit_hash", re.compile(r"\b[0-9a-f]{7,40}\b", re.IGNORECASE)),
    (
        "quantity",
        re.compile(
            r"(?<![\w.])(?:"
            r"(?:\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?)\s?"
            r"(?:%|원|만원|억원|년|월|일|시|분|초|명|개|건|회|배|KB|MB|GB|TB|ms|px)"
            r"|(?:\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?)(?![\w.])"
            r")",
            re.IGNORECASE,
        ),
    ),
    ("path", re.compile(r"(?<!\w)(?:\.{0,2}/|/)(?:[\w.@+-]+/)*[\w.@+-]+(?:\.[\w-]+)?")),
    ("cli_or_env", re.compile(r"(?<!\w)--[A-Za-z0-9][\w-]*|\$\{?[A-Z][A-Z0-9_]*\}?")),
    ("issue_reference", re.compile(r"(?<!\w)#\d+\b")),
)


def _overlaps(span: tuple[int, int], occupied: Iterable[tuple[int, int]]) -> bool:
    start, end = span
    return any(
        start < used_end and end > used_start for used_start, used_end in occupied
    )


def extract_protected(text: str) -> dict[str, Counter[str]]:
    """Extract non-overlapping protected atoms in priority order."""
    occupied: list[tuple[int, int]] = []
    result: dict[str, Counter[str]] = {}
    for category, pattern in PATTERNS:
        values: Counter[str] = Counter()
        for match in pattern.finditer(text):
            if _overlaps(match.span(), occupied):
                continue
            values[match.group(0)] += 1
            occupied.append(match.span())
        if values:
            result[category] = values
    return result


def _counter_diff(left: Counter[str], right: Counter[str]) -> list[dict[str, object]]:
    items: list[dict[str, object]] = []
    for value in sorted(set(left) | set(right)):
        delta = left[value] - right[value]
        if delta > 0:
            items.append({"value": value, "count": delta})
    return items


def _structure(text: str) -> dict[str, object]:
    headings = re.findall(r"(?m)^(#{1,6})\s+", text)
    bullets = re.findall(r"(?m)^\s*(?:[-*+] |\d+[.)] )", text)
    table_delimiters = re.findall(
        r"(?m)^\s*\|?.*:?-{3,}:?\s*(?:\|\s*:?-{3,}:?\s*)+\|?\s*$", text
    )
    return {
        "fence_markers": len(re.findall(r"(?m)^\s*(?:```|~~~)", text)),
        "heading_levels": [len(item) for item in headings],
        "bullet_count": len(bullets),
        "table_delimiter_rows": len(table_delimiters),
    }


def assess(
    original: str,
    revised: str,
    warn_change_rate: float = 0.35,
    fail_change_rate: float = 0.55,
) -> dict[str, object]:
    original_atoms = extract_protected(original)
    revised_atoms = extract_protected(revised)
    missing: dict[str, list[dict[str, object]]] = {}
    added: dict[str, list[dict[str, object]]] = {}
    for category in sorted(set(original_atoms) | set(revised_atoms)):
        lost = _counter_diff(
            original_atoms.get(category, Counter()),
            revised_atoms.get(category, Counter()),
        )
        new = _counter_diff(
            revised_atoms.get(category, Counter()),
            original_atoms.get(category, Counter()),
        )
        if lost:
            missing[category] = lost
        if new:
            added[category] = new

    original_structure = _structure(original)
    revised_structure = _structure(revised)
    structure_changes = {
        key: {"original": original_structure[key], "revised": revised_structure[key]}
        for key in original_structure
        if original_structure[key] != revised_structure[key]
    }
    change_rate = 1.0 - SequenceMatcher(None, original, revised, autojunk=False).ratio()

    failures: list[str] = []
    warnings: list[str] = []
    if missing:
        failures.append("protected tokens were removed or changed")
    if added:
        failures.append("new protected tokens were introduced")
    if "fence_markers" in structure_changes:
        failures.append("code fence structure changed")
    non_fence_changes = {
        key: value for key, value in structure_changes.items() if key != "fence_markers"
    }
    if non_fence_changes:
        warnings.append("document structure changed")
    if change_rate >= fail_change_rate:
        failures.append(
            f"change rate {change_rate:.1%} exceeds fail threshold {fail_change_rate:.1%}"
        )
    elif change_rate >= warn_change_rate:
        warnings.append(
            f"change rate {change_rate:.1%} exceeds warning threshold {warn_change_rate:.1%}"
        )

    status = "fail" if failures else "warn" if warnings else "pass"
    return {
        "status": status,
        "change_rate": round(change_rate, 4),
        "thresholds": {"warn": warn_change_rate, "fail": fail_change_rate},
        "missing_protected": missing,
        "added_protected": added,
        "structure_changes": structure_changes,
        "failures": failures,
        "warnings": warnings,
    }


def _render_text(result: dict[str, object]) -> str:
    lines = [
        f"status: {str(result['status']).upper()}",
        f"change rate: {float(result['change_rate']):.1%}",
    ]
    for failure in result["failures"]:
        lines.append(f"FAIL: {failure}")
    for warning in result["warnings"]:
        lines.append(f"WARN: {warning}")
    if result["missing_protected"]:
        lines.append(
            "missing protected: "
            + json.dumps(result["missing_protected"], ensure_ascii=False)
        )
    if result["added_protected"]:
        lines.append(
            "added protected: "
            + json.dumps(result["added_protected"], ensure_ascii=False)
        )
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", help="original UTF-8 text/Markdown file")
    parser.add_argument("revised", help="revised UTF-8 text/Markdown file")
    parser.add_argument("--warn-change-rate", type=float, default=0.35)
    parser.add_argument("--fail-change-rate", type=float, default=0.55)
    parser.add_argument("--format", choices=("json", "text"), default="text")
    args = parser.parse_args()
    if not 0 <= args.warn_change_rate <= args.fail_change_rate <= 1:
        parser.error("thresholds must satisfy 0 <= warn <= fail <= 1")
    original = Path(args.original).read_text(encoding="utf-8")
    revised = Path(args.revised).read_text(encoding="utf-8")
    result = assess(original, revised, args.warn_change_rate, args.fail_change_rate)
    if args.format == "json":
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(_render_text(result))
    return {"pass": 0, "warn": 1, "fail": 2}[str(result["status"])]


if __name__ == "__main__":
    raise SystemExit(main())
