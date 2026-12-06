"""Local GitHub repositories and BitOS task state used by the tests."""

import os
import subprocess
from copy import deepcopy
from dataclasses import dataclass, field
from pathlib import Path


GIT_ENV = {
    **{name: value for name, value in os.environ.items() if not name.startswith("GIT_")},
    "GIT_CONFIG_NOSYSTEM": "1",
    "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_TERMINAL_PROMPT": "0",
}


def git(repo: Path, *args: str, actor: str = "project-owner") -> str:
    command = [
        "git", "-c", "protocol.allow=never", "-c", "protocol.file.allow=always",
        "-c", f"user.name={actor}", "-c", f"user.email={actor}@example.test", *args,
    ]
    return subprocess.run(
        command, cwd=repo, env=GIT_ENV, check=True, capture_output=True, text=True,
    ).stdout.strip()


def commit(repo: Path, message: str, actor: str = "project-owner") -> str:
    git(repo, "add", "--all")
    git(repo, "commit", "-m", message, actor=actor)
    return git(repo, "rev-parse", "HEAD")


@dataclass
class Issue:
    repository: str
    number: int
    title: str
    reporter: str
    card: str = ""
    evidence: str = ""
    review: str = ""
    evidence_needing_correction: str = ""
    closed: bool = False

    @property
    def url(self) -> str:
        return f"https://github.example/{self.repository}/issues/{self.number}"


class GitHubMock:
    """Use bare repositories for Git operations and in-memory Issue and PR records."""

    def __init__(self, directory: Path):
        self.directory = directory
        self.issues: dict[str, list[Issue]] = {}
        self.pull_requests: dict[tuple[str, int], tuple[str, str]] = {}

    def create_repository(self, name: str) -> tuple[Path, Path]:
        remote = self.directory / f"{name}.git"
        repo = self.directory / name
        git(self.directory, "init", "--bare", "-b", "main", str(remote))
        git(self.directory, "init", "-b", "main", str(repo))
        git(repo, "remote", "add", "origin", str(remote))
        return repo, remote

    def create_issue(self, repository: str, title: str, reporter: str) -> Issue:
        issues = self.issues.setdefault(repository, [])
        issue = Issue(repository, len(issues) + 1, title, reporter)
        issues.append(issue)
        return issue

    def record_pull_request(self, issue: Issue, repository: str, commit_sha: str) -> str:
        number = 1 + sum(repo == repository for repo, _ in self.pull_requests)
        self.pull_requests[repository, number] = (issue.url, commit_sha)
        return f"https://github.example/{repository}/pull/{number}"


@dataclass
class Task:
    id: str
    name: str
    issue_url: str
    owner: str
    reviewer: str
    status: str = "todo"
    delegate: str = ""
    scope: str = ""
    version: int = 1
    progress: list[str] = field(default_factory=list)
    field_versions: dict[str, int] = field(default_factory=dict)


class BitOSMock:
    """Return task snapshots and model the MCP version and progress behavior."""

    def __init__(self):
        self.tasks: dict[str, Task] = {}

    def list_tasks(self) -> list[Task]:
        return [self.tasks_get(task_id) for task_id in self.tasks]

    def create_task(self, name: str, issue_url: str, owner: str, reviewer: str) -> str:
        task_id = f"T-{len(self.tasks) + 1:03}"
        self.tasks[task_id] = Task(task_id, name, issue_url, owner, reviewer)
        return task_id

    def tasks_get(self, task_id: str) -> Task:
        return deepcopy(self.tasks[task_id])

    def update_task(self, task_id: str, expected_version: int, **changes: str) -> None:
        task = self.tasks[task_id]
        changed = {name: value for name, value in changes.items() if getattr(task, name) != value}
        if any(task.field_versions.get(name, 0) > expected_version for name in changed):
            raise ValueError("version_conflict")
        if not changed:
            return
        task.version += 1
        for field_name, value in changed.items():
            setattr(task, field_name, value)
            task.field_versions[field_name] = task.version

    def add_task_progress(self, task_id: str, message: str) -> None:
        task = self.tasks[task_id]
        task.progress.append(message)
        if task.status == "todo":
            self.update_task(task_id, task.version, status="doing")


def register_task(bitos: BitOSMock, issue: Issue, prefix: str, owner: str) -> str:
    matches = [task.id for task in bitos.list_tasks() if task.issue_url == issue.url]
    if len(matches) > 1:
        raise ValueError("同一 Issue 有多张匹配卡")
    issue.card = (
        matches[0] if matches else
        bitos.create_task(f"{prefix}#{issue.number} {issue.title}", issue.url, owner, issue.reporter)
    )
    return issue.card


def check_execution(
    bitos: BitOSMock, task_id: str, actor: str, action: str, prerequisites_met: bool = True,
) -> None:
    task = bitos.tasks_get(task_id)
    authorized = bool(actor) and (actor == task.owner or (actor == task.delegate and action == task.scope))
    if task.status != "doing" or not authorized or not prerequisites_met:
        raise PermissionError("任务尚不具备执行条件")


def accept(bitos: BitOSMock, issue: Issue, reviewer: str, passed: bool) -> None:
    task = bitos.tasks_get(issue.card)
    if reviewer != task.reviewer or not issue.evidence:
        raise PermissionError("任务尚不具备验收条件")
    if issue.closed and issue.review == "通过" and passed:
        if task.status == "doing":
            bitos.update_task(task.id, task.version, status="done")
        elif task.status != "done":
            raise PermissionError("请核对原卡当前状态")
        return
    if issue.closed or task.status != "doing":
        raise PermissionError("任务尚不具备验收条件")
    if passed and issue.evidence == issue.evidence_needing_correction:
        raise PermissionError("请提交补正后的证据")
    issue.review = "通过" if passed else "请补正"
    bitos.add_task_progress(task.id, issue.review)
    if passed:
        task = bitos.tasks_get(task.id)
        issue.closed = True
        bitos.update_task(task.id, task.version, status="done")
    else:
        issue.evidence_needing_correction = issue.evidence
