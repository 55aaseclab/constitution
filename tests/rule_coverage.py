"""Inventory constitution text and report coverage from passing test assertions."""

import argparse
import hashlib
import json
import re
import unittest
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from tests import CollaborationSimulation


ROOT = Path(__file__).resolve().parents[1]
SOURCES = ("README.md", "GENERAL_PRINCIPLES.md", "BYLAWS.md", "PROTOCOL.md")
EVIDENCE = Path(__file__).with_name("rule_evidence.jsonl")
HEADING = re.compile(r"^#{1,6} ")
LIST_ITEM = re.compile(r"^ {0,3}(?:[-+*]|\d+[.)]) ")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")


@dataclass(frozen=True)
class Block:
    path: str
    line: int
    section: str
    kind: str
    text: str

    @property
    def fingerprint(self) -> str:
        return hashlib.sha256(self.text.encode("utf-8")).hexdigest()


def read_blocks(path: Path):
    section = ""
    kind = "text"
    fence = ""
    pending = []
    start = 1
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        marker = FENCE.match(line)
        heading = HEADING.match(line)
        if not fence and (not line.strip() or heading or marker or LIST_ITEM.match(line)):
            if pending:
                yield Block(path.name, start, section, kind, " ".join(" ".join(pending).split()))
                pending.clear()
            kind = "text"
        if not fence and heading:
            section = line[heading.end():].strip()
            yield Block(path.name, line_number, section, "heading", line.strip())
            continue
        if not fence and not line.strip():
            continue
        if not pending:
            start = line_number
        pending.append(line)
        if marker:
            if not fence:
                kind = "example"
                fence = marker[1]
            elif marker[1].startswith(fence) and not line[marker.end():].strip():
                yield Block(path.name, start, section, kind, " ".join(" ".join(pending).split()))
                pending.clear()
                kind = "text"
                fence = ""
    if pending:
        yield Block(path.name, start, section, kind, " ".join(" ".join(pending).split()))


def inventory() -> list[Block]:
    return [block for name in SOURCES for block in read_blocks(ROOT / name)]


class TestResult(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.passed = set()

    def addSuccess(self, test):
        super().addSuccess(test)
        self.passed.add(test.id().rsplit(".", 1)[-1])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--all", action="store_true", help="逐段显示已验证的内容和测试缺口")
    args = parser.parse_args()
    blocks = inventory()
    records = [json.loads(line) for line in EVIDENCE.read_text(encoding="utf-8").splitlines() if line]
    evidence = {(item["file"], item["fingerprint"]): item for item in records}
    if len(evidence) != len(records):
        raise ValueError("同一文档段落有重复的测试关联")

    suite = unittest.defaultTestLoader.loadTestsFromTestCase(CollaborationSimulation)
    test_names = {test.id().rsplit(".", 1)[-1] for test in suite}
    unknown = {item["test"] for item in records} - test_names
    if unknown:
        raise ValueError(f"测试关联中的用例不存在 {sorted(unknown)}")
    result = unittest.TextTestRunner(resultclass=TestResult, verbosity=1).run(suite)

    totals = {name: Counter() for name in SOURCES}
    current = set()
    for block in blocks:
        key = (block.path, block.fingerprint)
        current.add(key)
        item = evidence.get(key)
        if block.kind == "heading":
            status = "标题"
        elif item and item["test"] in result.passed:
            status = "已验证" if not item.get("remaining") else "部分验证"
        else:
            status = "待验证"
        totals[block.path][status] += 1
        if args.all:
            print(f"{block.path}:{block.line} [{status}] {block.text}")
            if item:
                print(f"  {item['test']}  {item['assertion']}")
                if item.get("remaining"):
                    print(f"  待验证  {item['remaining']}")

    print("\n文档 | 标题 | 已验证 | 部分验证 | 待验证")
    for name, count in totals.items():
        print(f"{name} | {count['标题']} | {count['已验证']} | {count['部分验证']} | {count['待验证']}")
    stale = evidence.keys() - current
    for key in sorted(stale):
        item = evidence[key]
        print(f"待复核原文关联 {item['file']}  {item['assertion']}")
    return int(not result.wasSuccessful())


if __name__ == "__main__":
    raise SystemExit(main())
