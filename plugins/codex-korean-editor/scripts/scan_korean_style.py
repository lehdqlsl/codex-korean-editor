#!/usr/bin/env python3
"""Scan Korean prose for deterministic editing signals.

This is a prioritization aid, not an authorship or AI-output detector.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True)
class Rule:
    rule_id: str
    category: str
    severity: str
    pattern: str
    suggestion: str


@dataclass(frozen=True)
class Finding:
    rule_id: str
    category: str
    severity: str
    line: int
    column: int
    text: str
    suggestion: str


RULES = (
    Rule(
        "T01",
        "formulaic",
        "S2",
        r"결론적으로",
        "Remove it when the conclusion is already explicit.",
    ),
    Rule(
        "T02",
        "formulaic",
        "S1",
        r"시사하는 바가 (?:크다|있다)",
        "State the concrete implication or remove the filler.",
    ),
    Rule(
        "T03",
        "formulaic",
        "S2",
        r"주목할 만(?:하다|한|합니다)",
        "Name what matters and why.",
    ),
    Rule(
        "T04",
        "formulaic",
        "S3",
        r"중요한 (?:점은|것은)",
        "Prefer a direct claim when the frame adds no meaning.",
    ),
    Rule(
        "A01",
        "translationese",
        "S3",
        r"(?:을|를) 통해",
        "Consider a direct instrument or action.",
    ),
    Rule(
        "A02",
        "translationese",
        "S2",
        r"에 있어서",
        "Prefer 에서, 할 때, or a direct subject.",
    ),
    Rule(
        "A03",
        "translationese",
        "S2",
        r"에 의해",
        "Use the actor when the source identifies it.",
    ),
    Rule(
        "A04",
        "translationese",
        "S3",
        r"가지고 (?:있다|있습니다)",
        "Use 있다 or a concrete verb when equivalent.",
    ),
    Rule(
        "P01",
        "passive",
        "S1",
        r"(?:되어|보여)진(?:다|다\.|다는|것)",
        "Remove the double or awkward passive.",
    ),
    Rule(
        "G01",
        "hedging",
        "S2",
        r"할 수 있을 것으로 보인다",
        "Keep only the supported degree of uncertainty.",
    ),
    Rule(
        "G02",
        "hedging",
        "S3",
        r"할 수 있다",
        "Keep when possibility is material; otherwise use a direct verb.",
    ),
    Rule(
        "I01",
        "nominal",
        "S3",
        r"필요가 있다",
        "Use 해야 한다 only if the obligation is unchanged.",
    ),
    Rule(
        "F01",
        "intensifier",
        "S3",
        r"(?:매우|굉장히|상당히|대단히)",
        "Remove unsupported intensity.",
    ),
    Rule(
        "D01",
        "promotional",
        "S3",
        r"(?:혁신적|획기적|강력한)",
        "Prefer a concrete capability or result.",
    ),
    Rule(
        "H01",
        "connector",
        "S3",
        r"(?m)^[ \t]*(?:또한|따라서|한편|나아가|즉)[,，]?",
        "Keep only when the logical relation needs an explicit marker.",
    ),
    Rule(
        "J01",
        "decoration",
        "S2",
        r"[\U0001F300-\U0001FAFF]",
        "Remove decorative emoji unless the genre calls for it.",
    ),
    Rule(
        "J02",
        "decoration",
        "S2",
        r"—",
        "Use Korean punctuation or split the sentence when appropriate.",
    ),
)

SEVERITY_RANK = {"S1": 3, "S2": 2, "S3": 1}
MASK_PATTERNS = (
    re.compile(r"```.*?```|~~~.*?~~~", re.DOTALL),
    re.compile(r"`[^`\n]+`"),
    re.compile(r"https?://[^\s)>\]]+"),
    re.compile(r'"[^"\n]+"|“[^”\n]+”|‘[^’\n]+’|「[^」\n]+」'),
)


def mask_protected(text: str) -> str:
    """Replace protected spans with spaces while preserving offsets and newlines."""
    chars = list(text)
    for pattern in MASK_PATTERNS:
        current = "".join(chars)
        for match in pattern.finditer(current):
            for index in range(match.start(), match.end()):
                if chars[index] != "\n":
                    chars[index] = " "
    return "".join(chars)


def _line_column(text: str, offset: int) -> tuple[int, int]:
    line = text.count("\n", 0, offset) + 1
    last_newline = text.rfind("\n", 0, offset)
    return line, offset - last_newline


def _metrics(masked: str) -> dict[str, object]:
    sentences = [
        item.strip()
        for item in re.split(r"(?<=[.!?。！？])\s+|\n+", masked)
        if item.strip()
    ]
    lengths = [len(re.sub(r"\s+", "", item)) for item in sentences]
    average = sum(lengths) / len(lengths) if lengths else 0.0
    variance = (
        sum((length - average) ** 2 for length in lengths) / len(lengths)
        if lengths
        else 0.0
    )
    endings = []
    for sentence in sentences:
        match = re.search(
            r"([가-힣]{1,6}(?:다|요|니다|한다|된다))\s*[.!?。！？]?$", sentence
        )
        if match:
            endings.append(match.group(1))
    ending_counts = Counter(endings)
    repeated_ending_ratio = (
        max(ending_counts.values(), default=0) / len(endings) if endings else 0.0
    )
    lines = [line for line in masked.splitlines() if line.strip()]
    bullet_count = sum(
        bool(re.match(r"\s*(?:[-*+] |\d+[.)] )", line)) for line in lines
    )
    heading_count = sum(bool(re.match(r"\s*#{1,6}\s", line)) for line in lines)
    return {
        "characters": len(masked),
        "sentences": len(sentences),
        "average_sentence_length": round(average, 2),
        "sentence_length_stddev": round(math.sqrt(variance), 2),
        "repeated_ending_ratio": round(repeated_ending_ratio, 3),
        "bullet_ratio": round(bullet_count / len(lines), 3) if lines else 0.0,
        "heading_ratio": round(heading_count / len(lines), 3) if lines else 0.0,
    }


def scan(text: str, minimum_severity: str = "S3") -> dict[str, object]:
    masked = mask_protected(text)
    threshold = SEVERITY_RANK[minimum_severity]
    findings: list[Finding] = []
    for rule in RULES:
        if SEVERITY_RANK[rule.severity] < threshold:
            continue
        for match in re.finditer(rule.pattern, masked):
            line, column = _line_column(text, match.start())
            findings.append(
                Finding(
                    rule_id=rule.rule_id,
                    category=rule.category,
                    severity=rule.severity,
                    line=line,
                    column=column,
                    text=text[match.start() : match.end()],
                    suggestion=rule.suggestion,
                )
            )
    findings.sort(
        key=lambda item: (item.line, item.column, -SEVERITY_RANK[item.severity])
    )
    counts = Counter(item.severity for item in findings)
    weighted = counts["S1"] * 4 + counts["S2"] * 2 + counts["S3"]
    route_hint = (
        "strict"
        if len(text) > 5000 or weighted >= 16
        else "standard"
        if weighted >= 4
        else "quick"
    )
    return {
        "route_hint": route_hint,
        "summary": {
            "total": len(findings),
            "by_severity": {
                severity: counts[severity] for severity in ("S1", "S2", "S3")
            },
        },
        "metrics": _metrics(masked),
        "findings": [asdict(item) for item in findings],
        "disclaimer": "Editing signals only; this does not determine authorship or AI use.",
    }


def _read_input(path: str) -> str:
    if path == "-":
        return sys.stdin.read()
    return Path(path).read_text(encoding="utf-8")


def _render_text(result: dict[str, object]) -> str:
    summary = result["summary"]
    assert isinstance(summary, dict)
    lines = [f"route: {result['route_hint']}", f"findings: {summary['total']}"]
    for finding in result["findings"]:
        assert isinstance(finding, dict)
        lines.append(
            f"{finding['severity']} {finding['rule_id']} "
            f"L{finding['line']}:{finding['column']} {finding['text']} - {finding['suggestion']}"
        )
    lines.append(str(result["disclaimer"]))
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="UTF-8 text/Markdown file, or - for stdin")
    parser.add_argument("--min-severity", choices=("S1", "S2", "S3"), default="S3")
    parser.add_argument("--format", choices=("json", "text"), default="json")
    args = parser.parse_args()
    result = scan(_read_input(args.input), args.min_severity)
    if args.format == "json":
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(_render_text(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
