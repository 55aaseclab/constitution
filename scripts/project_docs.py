"""Render the project root documents from its parameters and submodule configuration."""

import argparse
import json
import re
import subprocess
from pathlib import Path
from string import Template
from urllib.parse import urlencode, urlsplit, urlunsplit


TEMPLATES = Path(__file__).resolve().parents[1] / "templates"
DOCUMENTS = ("README.md", "AGENTS.md", "CLAUDE.md")
PROJECT_FIELDS = {
    "project_name", "repository", "issue_prefix", "summary", "description",
    "prd_skill", "bitos", "submodules", "usage",
}


def submodule_rows(root: Path, descriptions: dict[str, str]) -> str:
    data = subprocess.check_output(
        ["git", "config", "--null", "--file", ".gitmodules", "--list"],
        cwd=root,
        text=True,
    )
    modules = {}
    for entry in data.split("\0"):
        key, _, value = entry.partition("\n")
        if not key.startswith("submodule.") or not key.endswith((".path", ".branch", ".url")):
            continue
        if key in modules:
            raise ValueError(f".gitmodules 字段重复 {key}")
        modules[key] = single_line(value, key, table=True)
    paths = {
        key.removesuffix(".path"): value
        for key, value in modules.items()
        if key.startswith("submodule.") and key.endswith(".path")
    }
    sections = {path: section for section, path in paths.items()}
    if len(sections) != len(paths):
        raise ValueError(".gitmodules 的子模块路径须唯一")
    if sections.keys() != descriptions.keys():
        missing = sorted(sections.keys() - descriptions.keys())
        extra = sorted(descriptions.keys() - sections.keys())
        raise ValueError(f"子模块说明与 .gitmodules 不一致，缺少 {missing}，多出 {extra}")
    rows = []
    for path, description in descriptions.items():
        section = sections[path]
        description = single_line(description, path, table=True)
        branch = modules[f"{section}.branch"]
        url = modules[f"{section}.url"]
        if url.startswith("https://"):
            description = f"[{description}]({url.removesuffix('.git')})"
        rows.append(f"| {inline_code(path)} | {description} | {inline_code(branch)} |")
    return "\n".join(rows)


def inline_code(value: str) -> str:
    return f"`{value}`"


def single_line(value: str, field: str, *, table: bool = False) -> str:
    if not isinstance(value, str) or not value.strip() or value.splitlines() != [value]:
        raise ValueError(f"{field} 须为非空的单行文本")
    if "\x00" in value or (table and "|" in value):
        raise ValueError(f"{field} 含有会破坏模板结构的字符")
    return value


def usage_markdown(lines: list[str]) -> str:
    if not isinstance(lines, list) or not all(
        isinstance(line, str) and (not line or line.splitlines() == [line]) for line in lines
    ):
        raise ValueError("usage 须由 Markdown 文本行组成")
    fence = ""
    previous_paragraph = False
    for line in lines:
        match = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line)
        if fence:
            if match and match[1].startswith(fence) and not match[2].strip():
                fence = ""
        elif match:
            fence = match[1]
        else:
            atx_heading = re.match(r"^ {0,3}#{1,2}(?:\s|$)", line)
            setext_heading = previous_paragraph and re.fullmatch(r" {0,3}(?:=+|-+)\s*", line)
            if atx_heading or setext_heading:
                raise ValueError("usage 中的一级或二级标题会改变 README 的固定章节")
            previous_paragraph = bool(line.strip()) and not re.match(
                r"^ {0,3}(?:[#>|]|[-+*] |\d+[.)] |[-=]+\s*$)", line
            )
            continue
        previous_paragraph = False
    if fence:
        raise ValueError("usage 中的代码块须闭合")
    return "\n".join(lines)


def render(root: Path) -> dict[str, str]:
    config = json.loads((root / "project.json").read_text(encoding="utf-8"))
    if not isinstance(config, dict) or config.keys() != PROJECT_FIELDS:
        raise ValueError("project.json 的字段须与项目参数模板一致")
    issue_prefix = single_line(config["issue_prefix"], "issue_prefix")
    if not re.fullmatch(r"[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)*", issue_prefix):
        raise ValueError("交付记号须由大写字母、数字和连字符组成")
    repo = single_line(config["repository"], "repository")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]*/[\w.-]+", repo, re.ASCII) or repo.endswith(("/.", "/..")):
        raise ValueError("GitHub 仓库须使用 owner/repo 格式")
    project_name = single_line(config["project_name"], "project_name")
    summary = single_line(config["summary"], "summary")
    description = config["description"]
    if not isinstance(description, str) or not description.strip():
        raise ValueError("description 须为一段非空的简介")
    description_lines = description.splitlines()
    if "\n".join(description_lines) != description:
        raise ValueError("description 须为一段非空的简介")
    for line in description_lines:
        single_line(line, "description")
    if any(
        re.match(r"^ {0,3}(?:#{1,6}(?:\s|$)|[=-]+\s*$|`{3,}|~{3,})", line)
        for line in (summary, *description_lines)
    ):
        raise ValueError("summary 和 description 须填介绍文本")
    skill = single_line(config["prd_skill"], "prd_skill", table=True)
    submodules = config["submodules"]
    if not isinstance(submodules, dict):
        raise ValueError("submodules 须以子模块路径为键、用途说明为值")
    bitos = config["bitos"]
    if bitos is not None and (
        not isinstance(bitos, dict) or bitos.keys() != {"mcp", "team_name", "team_id", "project"}
    ):
        raise ValueError("BitOS 参数须包含 MCP、团队名称、团队 ID 和项目")
    team = "—"
    if bitos:
        for field in ("mcp", "team_name", "team_id", "project"):
            single_line(bitos[field], f"bitos.{field}", table=True)
        endpoint = urlsplit(bitos["mcp"])
        if endpoint.scheme not in {"http", "https"} or not endpoint.hostname:
            raise ValueError("BitOS MCP 须为完整 HTTP 或 HTTPS 地址")
        query = urlencode({"team": bitos["team_id"]})
        team_url = urlunsplit((endpoint.scheme, endpoint.netloc, "/switch", query, ""))
        team = f'[{bitos["team_name"]}]({team_url})（{bitos["team_id"]}）'
    values = {
        "project_name": project_name,
        "summary": summary,
        "description": description,
        "repository_link": f"[{repo}](https://github.com/{repo})",
        "issue_prefix": issue_prefix,
        "prd_skill": inline_code(skill),
        "bitos_mcp": inline_code(bitos["mcp"]) if bitos else "未接入",
        "bitos_team": team,
        "bitos_project": inline_code(bitos["project"]) if bitos else "—",
        "submodule_rows": submodule_rows(root, submodules),
        "usage": usage_markdown(config["usage"]),
    }
    return {
        name: Template((TEMPLATES / f"{name}.example").read_text(encoding="utf-8"))
        .substitute(values).rstrip() + "\n"
        for name in DOCUMENTS
    }


def check_version(root: Path) -> None:
    version = (root / "VERSION").read_text(encoding="utf-8").strip()
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError("VERSION 须为三级版本号")
    prd = (root / "PRD.md").read_text(encoding="utf-8")
    changelog = (root / "CHANGELOG.md").read_text(encoding="utf-8")
    prd_header = prd.partition("\n## ")[0]
    prd_versions = re.findall(r"总仓版本[ \t]+`(\d+\.\d+\.\d+)`(?!`)", prd_header)
    latest_release = re.search(r"^## (\d+\.\d+\.\d+)$", changelog, re.M)
    if not prd_versions or not latest_release:
        raise ValueError("请在总 PRD 首部和 CHANGELOG.md 填写总仓版本")
    competing_version = re.search(r"PRD[ \t]*版本[ \t]*[:：]?[ \t]*`?\d+\.\d+\.\d+", prd_header, re.I)
    if competing_version or prd_versions != [version] or latest_release[1] != version:
        raise ValueError("VERSION、总 PRD 首部与 CHANGELOG.md 的最新版本须一致")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="项目总仓路径")
    parser.add_argument("--check", action="store_true", help="检查模板输出和总仓版本")
    args = parser.parse_args()
    try:
        documents = render(args.root)
        if args.check:
            mismatches = [
                name for name, expected in documents.items()
                if not (args.root / name).is_file()
                or (args.root / name).read_text(encoding="utf-8") != expected
            ]
            if mismatches:
                raise ValueError(f"模板输出有差异，请重新生成 {', '.join(mismatches)}")
            check_version(args.root)
            print("项目模板和总仓版本一致。")
        else:
            for name, contents in documents.items():
                (args.root / name).write_text(contents, encoding="utf-8")
    except (OSError, ValueError, TypeError, KeyError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
