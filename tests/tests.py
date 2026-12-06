"""Exercise the collaboration protocol with local GitHub and BitOS mocks."""

import json
import random
import re
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch

from mocks import GIT_ENV, BitOSMock, GitHubMock, accept, check_execution, commit, git, register_task


CONSTITUTION = Path(__file__).resolve().parents[1]


class CollaborationSimulation(unittest.TestCase):
    def setUp(self) -> None:
        workspace = tempfile.TemporaryDirectory(prefix="ssc-protocol-", dir="/tmp")
        self.addCleanup(workspace.cleanup)
        self.directory = Path(workspace.name)
        self.github = GitHubMock(self.directory)
        self.bitos = BitOSMock()

    def run_template(self, parent: Path, *args: str, check: bool = True):
        return subprocess.run(
            [sys.executable, "third_party/constitution/scripts/project_docs.py", *args],
            cwd=parent, env=GIT_ENV, check=check, capture_output=True, text=True,
        )

    def set_release(self, parent: Path, version: str) -> None:
        (parent / "VERSION").write_text(version + "\n", encoding="utf-8")
        (parent / "PRD.md").write_text(
            f"# 示例项目 PRD\n\n总仓版本 `{version}`。\n", encoding="utf-8",
        )
        changelog = parent / "CHANGELOG.md"
        releases = changelog.read_text(encoding="utf-8").partition("\n\n")[2] if changelog.exists() else ""
        changelog.write_text(f"# 发布记录\n\n## {version}\n\n- 示例发行。\n\n{releases}", encoding="utf-8")

    def publish_parent(self, parent: Path, remote: Path, check_name: str) -> Path:
        self.run_template(parent)
        self.run_template(parent, "--check")
        revision = commit(parent, f"Release {check_name}")
        checkout = self.directory / check_name
        git(self.directory, "clone", "--recurse-submodules", str(parent), str(checkout))
        self.assertEqual(git(checkout, "rev-parse", "HEAD"), revision)
        self.assertEqual(git(checkout, "status", "--porcelain"), "")
        self.run_template(checkout, "--check")
        git(parent, "push", "origin", "main")
        self.assertEqual(git(remote, "rev-parse", "refs/heads/main"), revision)
        return checkout

    def test_repositories_templates_and_releases(self) -> None:
        constitution, constitution_remote = self.github.create_repository("constitution")
        for name in ("README.md", "GENERAL_PRINCIPLES.md", "BYLAWS.md", "PROTOCOL.md", "VERSION"):
            shutil.copyfile(CONSTITUTION / name, constitution / name)
        shutil.copytree(CONSTITUTION / "templates", constitution / "templates")
        (constitution / "scripts").mkdir()
        shutil.copyfile(CONSTITUTION / "scripts/project_docs.py", constitution / "scripts/project_docs.py")
        rules_sha = commit(constitution, "Publish constitution")
        git(constitution, "push", "origin", "main")

        parent, parent_remote = self.github.create_repository("sample")
        git(parent, "submodule", "add", "-b", "main", str(constitution_remote), "third_party/constitution")
        parameters = json.loads((constitution / "templates/project.json.example").read_text(encoding="utf-8"))
        (parent / "project.json").write_text(json.dumps(parameters), encoding="utf-8")
        self.set_release(parent, "0.1.0")
        fresh = self.publish_parent(parent, parent_remote, "verify-bootstrap")
        self.assertEqual(git(fresh / "third_party/constitution", "rev-parse", "HEAD"), rules_sha)

        documents = ("README.md", "AGENTS.md", "CLAUDE.md")
        for name in documents:
            document = parent / name
            document.write_text(document.read_text(encoding="utf-8") + "\n## 临时规则\n", encoding="utf-8")
        rejected = self.run_template(parent, "--check", check=False)
        self.assertNotEqual(rejected.returncode, 0)
        self.assertTrue(all(name in rejected.stderr for name in documents))
        self.run_template(parent)
        (parent / "VERSION").write_text("0.1.1\n", encoding="utf-8")
        self.assertIn("最新版本须一致", self.run_template(parent, "--check", check=False).stderr)

        child, child_remote = self.github.create_repository("website")
        page = child / "index.html"
        page.write_text("<h1>Demo</h1>\n", encoding="utf-8")
        initial_sha = commit(child, "Publish website", actor="implementer")
        git(child, "push", "origin", "main")
        git(parent, "submodule", "add", "-b", "main", str(child_remote), "third_party/website")
        parameters["submodules"]["third_party/website"] = "示例主页"
        (parent / "project.json").write_text(json.dumps(parameters), encoding="utf-8")
        self.set_release(parent, "0.1.1")
        fresh = self.publish_parent(parent, parent_remote, "verify-integration")
        self.assertEqual(git(fresh / "third_party/website", "rev-parse", "HEAD"), initial_sha)
        self.assertIn("third_party/website", (fresh / "README.md").read_text(encoding="utf-8"))

        issue = self.github.create_issue("example-org/sample", "更新示例主页", "reporter")
        task_id = register_task(self.bitos, issue, "SAMPLE", "implementer")
        task = self.bitos.tasks_get(task_id)
        self.bitos.update_task(task_id, task.version, status="doing", delegate="agent", scope="update")
        check_execution(self.bitos, task_id, "agent", "update")
        page.write_text("<h1>Updated demo</h1>\n", encoding="utf-8")
        updated_sha = commit(child, "Update website", actor="implementer")
        included = parent / "third_party/website"
        git(included, "fetch", "origin", "main")
        with self.assertRaises(subprocess.CalledProcessError):
            git(included, "merge-base", "--is-ancestor", updated_sha, "FETCH_HEAD")
        self.assertEqual(git(included, "rev-parse", "HEAD"), initial_sha)

        task = self.bitos.tasks_get(task_id)
        self.bitos.update_task(task_id, task.version, status="blocked")
        self.bitos.add_task_progress(task_id, f"已有提交 {updated_sha}，待发布并集成。")
        check_execution_blocked = self.bitos.tasks_get(task_id)
        self.bitos.update_task(task_id, check_execution_blocked.version, owner="release-owner", delegate="")
        with self.assertRaises(PermissionError):
            check_execution(self.bitos, task_id, "release-owner", "publish")
        task = self.bitos.tasks_get(task_id)
        self.bitos.update_task(task_id, task.version, status="doing")
        with self.assertRaises(PermissionError):
            check_execution(self.bitos, task_id, "agent", "publish")
        check_execution(self.bitos, task_id, "release-owner", "publish")
        git(child, "push", "origin", "main")
        git(included, "fetch", "origin", "main")
        git(included, "merge-base", "--is-ancestor", updated_sha, "FETCH_HEAD")
        git(included, "checkout", "--detach", updated_sha)
        self.set_release(parent, "0.1.2")
        fresh = self.publish_parent(parent, parent_remote, "verify-upgrade")
        self.assertEqual(git(fresh / "third_party/website", "rev-parse", "HEAD"), updated_sha)
        self.assertEqual((fresh / "third_party/website/index.html").read_text(), page.read_text())
        issue.evidence = self.github.record_pull_request(issue, "example-org/website", updated_sha)
        self.assertEqual(self.github.pull_requests["example-org/website", 1], (issue.url, updated_sha))
        accept(self.bitos, issue, "reporter", passed=True)
        self.assertTrue(issue.closed)
        self.assertEqual(self.bitos.tasks_get(task_id).status, "done")

    def test_issue_identity_reuse_and_workflow(self) -> None:
        issue = self.github.create_issue("example-org/sample", "更新主页", "reporter")
        other = self.github.create_issue("example-org/website", "同名工作", "reporter")
        task_id = register_task(self.bitos, issue, "SAMPLE", "implementer")
        issue.card = ""
        self.assertEqual(register_task(self.bitos, issue, "SAMPLE", "implementer"), task_id)
        other_id = register_task(self.bitos, other, "WEB", "implementer")
        self.assertEqual((issue.number, other.number), (1, 1))
        self.assertEqual(self.bitos.tasks_get(task_id).name, "SAMPLE#1 更新主页")
        self.assertEqual(self.bitos.tasks_get(other_id).name, "WEB#1 同名工作")

        with self.assertRaises(PermissionError):
            check_execution(self.bitos, task_id, "agent", "update")
        first = self.bitos.tasks_get(task_id)
        self.bitos.update_task(task_id, first.version, status="doing", delegate="agent", scope="update")
        with self.assertRaisesRegex(ValueError, "version_conflict"):
            self.bitos.update_task(task_id, first.version, status="blocked")
        with self.assertRaises(PermissionError):
            check_execution(self.bitos, task_id, "agent", "update", prerequisites_met=False)
        with self.assertRaises(PermissionError):
            check_execution(self.bitos, task_id, "agent", "publish")
        with self.assertRaises(PermissionError):
            check_execution(self.bitos, task_id, "another-person", "update")
        check_execution(self.bitos, task_id, "agent", "update")
        self.bitos.add_task_progress(task_id, "已验证更新，转交复核。")
        issue.evidence = self.github.record_pull_request(issue, "example-org/website", "a" * 40)
        self.assertEqual(self.github.pull_requests["example-org/website", 1][0], issue.url)
        with self.assertRaises(PermissionError):
            accept(self.bitos, issue, "agent", passed=True)
        accept(self.bitos, issue, "reporter", passed=False)
        self.assertFalse(issue.closed)
        check_execution(self.bitos, task_id, "implementer", "update")
        issue.evidence = self.github.record_pull_request(issue, "example-org/website", "b" * 40)
        accept(self.bitos, issue, "reporter", passed=True)
        self.assertTrue(issue.closed)
        self.assertEqual(self.bitos.tasks_get(task_id).status, "done")

    def test_direct_delivery_without_pull_request(self) -> None:
        issue = self.github.create_issue("example-org/sample", "核对发布版本", "owner")
        task_id = register_task(self.bitos, issue, "SAMPLE", "owner")
        task = self.bitos.tasks_get(task_id)
        self.bitos.update_task(task_id, task.version, status="doing")
        check_execution(self.bitos, task_id, "owner", "verify")
        issue.evidence = "已核对发布内容与验收条件。"
        accept(self.bitos, issue, "owner", passed=True)
        self.assertTrue(issue.closed)
        self.assertEqual(len(self.github.pull_requests), 0)

    def test_constitution_links_and_version(self) -> None:
        readme = (CONSTITUTION / "README.md").read_text(encoding="utf-8")
        release = (CONSTITUTION / "VERSION").read_text(encoding="utf-8").strip()
        self.assertIn(f"当前版本为 `{release}`", readme)
        for line in re.findall(r"\]\(([^()]+)\)", readme):
            with self.subTest(link=line):
                name, separator, anchor = line.partition("#")
                self.assertTrue(separator)
                target = (CONSTITUTION / name).read_text(encoding="utf-8")
                headings = re.findall(r"^#{1,6} (.+)$", target, re.M)
                slugs = {
                    re.sub(r"[^\w -]", "", title.lower()).replace(" ", "-")
                    for title in headings
                }
                self.assertIn(anchor, slugs)

    def test_fuzz_template_parameters(self) -> None:
        generator = runpy.run_path(str(CONSTITUTION / "scripts/project_docs.py"))
        config = json.loads((CONSTITUTION / "templates/project.json.example").read_text())
        modules = (
            '[submodule "constitution"]\n'
            '  path = third_party/constitution\n'
            '  branch = main\n'
            '  url = https://github.example/org/rules.git\n'
        )
        config_file = self.directory / "project.json"
        modules_file = self.directory / ".gitmodules"
        modules_file.write_text(modules)
        randomizer = random.Random(5532)
        for case in range(320):
            text = randomizer.choice(("样例", "éclair", "München", "⌘", "99"))
            variant = case % 20
            with self.subTest(case=case, variant=variant, value=text):
                candidate = deepcopy(config)
                candidate["project_name"] = f"示例 {text} {case}"
                candidate["description"] = f"示例 {text}。\n简介延续在同一段。"
                candidate["usage"] = [
                    "### 本地启动", "", "~~~sh", "# 注释", "echo 示例", "~~~", "", "---",
                ]
                candidate["bitos"] = {
                    "mcp": "https://bitos.example/mcp",
                    "team_id": "team-sample",
                    "team_name": f"示例 {text}",
                    "project": "sample-project",
                }
                bad_values = {
                    0: ("project_name", ""),
                    1: ("project_name", f"{text}\n\n## 额外章节"),
                    2: ("description", f"{text}\n\n## 额外章节"),
                    3: ("summary", f"## {text}"),
                    4: ("usage", text),
                    5: ("usage", ["## 额外章节", text]),
                    6: ("usage", [text, "-----"]),
                    7: ("usage", ["~~~", text]),
                    8: ("repository", "../.."),
                    9: ("repository", "org/.."),
                    10: ("issue_prefix", "SAMPLE#1"),
                    11: ("submodules", {"third_party/constitution": f"{text} | 额外列"}),
                    12: ("bitos", {**candidate["bitos"], "project": f"{text}\n| 补充 | 值 |"}),
                    13: ("submodules", {}),
                    15: ("submodules", []),
                    16: ("bitos", []),
                    17: ("issue_prefix", None),
                }
                if variant in bad_values:
                    name, value = bad_values[variant]
                    candidate[name] = value
                if variant == 14:
                    modules_file.write_text(modules + modules.replace('"constitution"', '"second"'))
                else:
                    modules_file.write_text(modules)
                config_file.write_text(json.dumps(None if variant == 18 else candidate, ensure_ascii=False))
                if variant == 19:
                    documents = generator["render"](self.directory)
                    headings = [
                        line for line in documents["README.md"].splitlines()
                        if line.startswith("## ")
                    ]
                    self.assertEqual(headings, ["## 子模块", "## 快速开始", "## 贡献"])
                    self.assertIn(text, documents["AGENTS.md"])
                else:
                    with self.assertRaises(ValueError):
                        generator["render"](self.directory)

    def test_fuzz_prd_release_header(self) -> None:
        generator = runpy.run_path(str(CONSTITUTION / "scripts/project_docs.py"))
        self.set_release(self.directory, "0.1.2")
        prd = self.directory / "PRD.md"
        header = prd.read_text()
        for other_version in ("0.1.2", "0.1.3", "1.0.0"):
            for label in ("总仓版本", "PRD 版本"):
                for separator in ("", "\n"):
                    with self.subTest(label=label, other_version=other_version, separator=separator):
                        prd.write_text(header.rstrip() + separator + f"{label} `{other_version}`。\n")
                        with self.assertRaises(ValueError):
                            generator["check_version"](self.directory)
        prd.write_text(header)
        generator["check_version"](self.directory)

    def test_fuzz_execution_order(self) -> None:
        issue = self.github.create_issue("example-org/sample", "更新主页", "reviewer")
        task_id = register_task(self.bitos, issue, "SAMPLE", "owner")
        for status in ("todo", "doing", "blocked", "done"):
            for actor in ("owner", "agent", "other", ""):
                for action in ("update", "publish"):
                    for prerequisites_met in (False, True):
                        with self.subTest(
                            status=status, actor=actor, action=action, prerequisites=prerequisites_met,
                        ):
                            task = self.bitos.tasks_get(task_id)
                            self.bitos.update_task(
                                task_id, task.version, status=status, delegate="agent", scope="update",
                            )
                            if status == "doing" and prerequisites_met and (
                                actor == "owner" or (actor == "agent" and action == "update")
                            ):
                                check_execution(self.bitos, task_id, actor, action, prerequisites_met)
                            else:
                                with self.assertRaises(PermissionError):
                                    check_execution(self.bitos, task_id, actor, action, prerequisites_met)

    def test_retry_close_after_lost_response(self) -> None:
        for write_succeeded in (False, True):
            with self.subTest(write_succeeded=write_succeeded):
                issue = self.github.create_issue("example-org/sample", "验收示例", "reviewer")
                task_id = register_task(self.bitos, issue, "SAMPLE", "owner")
                task = self.bitos.tasks_get(task_id)
                self.bitos.update_task(task_id, task.version, status="doing")
                issue.evidence = "验收证据"
                update_task = self.bitos.update_task

                def timed_out(*args, **fields):
                    if write_succeeded:
                        update_task(*args, **fields)
                    raise TimeoutError("结案响应超时")

                with patch.object(self.bitos, "update_task", side_effect=timed_out):
                    with self.assertRaises(TimeoutError):
                        accept(self.bitos, issue, "reviewer", passed=True)
                self.assertTrue(issue.closed)
                accept(self.bitos, issue, "reviewer", passed=True)
                self.assertEqual(self.bitos.tasks_get(task_id).progress, ["通过"])
                self.assertEqual(self.bitos.tasks_get(task_id).status, "done")


if __name__ == "__main__":
    unittest.main(verbosity=2)
