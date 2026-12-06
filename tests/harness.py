"""Turn libFuzzer inputs into parameter, workflow, and release scenarios."""

import json
import re
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch

from mocks import BitOSMock, GitHubMock, accept, check_execution, register_task
from project_docs import check_version, render


PARAMETERS = Path(__file__).resolve().parents[1] / "templates/project.json.example"
GITMODULES = (
    'submodule.constitution.path\nthird_party/constitution\0'
    'submodule.constitution.branch\nmain\0'
    'submodule.constitution.url\nhttps://github.example/org/constitution.git\0'
)
HEADINGS = ["# sample-project", "## 子模块", "## 快速开始", "## 贡献"]
ACTORS = ("owner", "agent", "reviewer", "other")
WORKFLOW_PREFIX = b"W\n"


def headings(markdown: str) -> list[str]:
    result = []
    closing = None
    for line in markdown.splitlines():
        marker = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line)
        if marker:
            if closing is None:
                closing = marker[1]
            elif marker[1].startswith(closing) and not marker[2].strip():
                closing = None
        elif closing is None and re.match(r"^#{1,2} ", line):
            result.append(line)
    return result


class Harness:
    def __init__(self, directory: Path) -> None:
        self.directory = directory
        self.parameters = json.loads(PARAMETERS.read_text(encoding="utf-8"))
        self.targets = (self.project_documents, self.workflow, self.release_versions)

    def run(self, data: bytes) -> set[str]:
        if not data:
            return set()
        if data.startswith(WORKFLOW_PREFIX):
            return self.workflow(data[len(WORKFLOW_PREFIX):], structured=True)
        return self.targets[data[0] % len(self.targets)](data[1:])

    def project_documents(self, data: bytes) -> set[str]:
        choice = (data[0] if data else 0) % 8
        value = data[1:].decode("utf-8", errors="replace")
        config = deepcopy(self.parameters)
        modules = GITMODULES
        if choice == 0:
            try:
                config = json.loads(value)
            except ValueError:
                return set()
            if isinstance(config, dict) and config.keys() == {"project.json", ".gitmodules"}:
                config, modules = config["project.json"], config[".gitmodules"]
                if not isinstance(modules, str):
                    return set()
        elif choice == 1:
            config["summary"] = value
        elif choice == 2:
            config["description"] = value
        elif choice == 3:
            config["usage"] = value.split("\n")
        elif choice == 4:
            config["issue_prefix"] = value
        elif choice == 5:
            config["repository"] = value
        elif choice == 6:
            config["submodules"]["third_party/constitution"] = value
        else:
            modules += value.replace("\\0", "\0")
        (self.directory / "project.json").write_text(json.dumps(config), encoding="utf-8")
        with patch("project_docs.subprocess.check_output", return_value=modules):
            try:
                docs = render(self.directory)
            except (ValueError, KeyError):
                return set()
        expected = [f"# {config['project_name']}", *HEADINGS[1:]]
        assert headings(docs["README.md"]) == expected
        assert headings(docs["AGENTS.md"]) == [
            f"# {config['project_name']} 项目说明", "## 组织规则", "## 项目参数",
        ]
        assert headings(docs["CLAUDE.md"]) == [
            f"# {config['project_name']} 项目说明", "## 组织规则", "## 项目参数",
        ]
        if config["bitos"] and len(config["submodules"]) > 1:
            assert config["bitos"]["team_id"] in docs["AGENTS.md"]
            assert all(path in docs["README.md"] for path in config["submodules"])
            return {"rendered", "rendered-submodules-and-bitos"}
        return {"rendered"}

    def workflow(self, data: bytes, structured: bool = False) -> set[str]:
        github = GitHubMock(self.directory)
        bitos = BitOSMock()
        issue = github.create_issue("example-org/sample", "更新主页", "reviewer")
        task_id = register_task(bitos, issue, "SAMPLE", "owner")
        other = github.create_issue("example-org/other", "更新主页", "reviewer")
        other_id = register_task(bitos, other, "OTHER", "owner")
        observed = set()
        for byte in data[:64]:
            event, actor_index = (byte % 16, byte // 16) if structured else (byte % 9, byte // 9)
            actor = ACTORS[actor_index % len(ACTORS)]
            task = bitos.tasks_get(task_id)
            before_issue = deepcopy(issue)
            try:
                if issue.closed and event not in {7, 8}:
                    raise PermissionError("Issue 已验收，仅可读回或补齐结案")
                if event == 0 and actor == task.owner and task.status in {"todo", "blocked"}:
                    bitos.update_task(task_id, task.version, status="doing")
                elif event in {1, 2, 5}:
                    action = "publish" if event == 2 else "update"
                    ready = event != 2 or "update" in task.progress
                    check_execution(bitos, task_id, actor, action, prerequisites_met=ready)
                    if event == 5:
                        issue.evidence = f"验收证据 {task.progress.count('update')}"
                    else:
                        bitos.add_task_progress(task_id, action)
                elif event == 3 and actor == task.owner and task.status == "doing":
                    bitos.update_task(task_id, task.version, status="blocked")
                elif event == 4 and actor == task.owner:
                    bitos.update_task(task_id, task.version, delegate="agent", scope="update")
                elif event in {6, 7}:
                    accept(bitos, issue, actor, passed=event == 7)
                    if event == 6:
                        observed.add("requested-correction")
                elif event == 8:
                    assert register_task(bitos, issue, "SAMPLE", "owner") == task_id
                elif event == 9 and actor == task.owner and task.status == "blocked":
                    successor = "other" if task.owner == "owner" else "owner"
                    bitos.update_task(task_id, task.version, owner=successor, delegate="")
                    observed.add("handoff")
                elif event in {10, 11}:
                    if self.close_with_timeout(bitos, issue, actor, applied=event == 11):
                        observed.add("timeout-after" if event == 11 else "timeout-before")
            except PermissionError:
                assert bitos.tasks_get(task_id) == task
                assert issue == before_issue
            after = bitos.tasks_get(task_id)
            assert len(bitos.tasks) == 2 and issue.card == task_id
            assert after.issue_url == issue.url and after.name.startswith("SAMPLE#1 ")
            assert bitos.tasks_get(other_id).status == "todo"
            if after.status == "done":
                assert issue.closed
            if issue.closed:
                assert issue.evidence and after.progress.count("通过") == 1
                # A close timeout can leave the Issue closed and the BitOS card open.
                assert after.status == "done" or (after.status == "doing" and "timeout-before" in observed)
            if issue.closed and after.status == "done":
                observed.add("complete")
                if "handoff" in observed:
                    observed.add("complete-after-handoff")
                if "timeout-before" in observed and before_issue.closed and task.status == "doing":
                    observed.add("complete-after-timeout")
                if "requested-correction" in observed:
                    observed.add("complete-after-correction")
        return observed

    @staticmethod
    def close_with_timeout(bitos, issue, actor: str, *, applied: bool) -> bool:
        task = bitos.tasks_get(issue.card)
        if task.status != "doing" or actor != task.reviewer or not issue.evidence or issue.closed:
            return False
        write = bitos.update_task

        def timeout(*args, **changes):
            if applied:
                write(*args, **changes)
            raise TimeoutError("结案响应超时")

        with patch.object(bitos, "update_task", side_effect=timeout):
            try:
                accept(bitos, issue, actor, passed=True)
            except TimeoutError:
                assert issue.closed
                return True

    def release_versions(self, data: bytes) -> set[str]:
        fields = data.decode("utf-8", errors="replace").split("\n", maxsplit=3)
        fields += ["0.1.2"] * (3 - len(fields))
        version, prd, changelog = fields[:3]
        extra = fields[3] if len(fields) == 4 else ""
        (self.directory / "VERSION").write_text(version + "\n", encoding="utf-8")
        (self.directory / "PRD.md").write_text(
            f"# PRD\n\n总仓版本 `{prd}`。\n{extra}", encoding="utf-8",
        )
        (self.directory / "CHANGELOG.md").write_text(
            f"# 发布记录\n\n## {changelog}\n", encoding="utf-8",
        )
        try:
            check_version(self.directory)
        except ValueError:
            return set()
        assert version.strip() == prd == changelog
        return {"version-accepted"}
