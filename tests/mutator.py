"""Generate and mutate whole workflow events, project fields, and release tuples."""

import json
import random
from copy import deepcopy

import atheris

from harness import GITMODULES, PARAMETERS, WORKFLOW_PREFIX


DOCUMENT_PREFIX = b"00"
BASE_PROJECT = json.loads(PARAMETERS.read_text(encoding="utf-8"))
# Structured workflow bytes keep the operation and actor in separate nibbles.
SCENARIOS = (
    bytes((0, 4, 17, 21, 39)),
    bytes((0, 4, 17, 3, 9, 48, 50, 53, 39)),
    bytes((0, 1, 5, 38, 1, 5, 39)),
    bytes((0, 1, 5, 42, 1, 39)),
    bytes((0, 1, 5, 43, 39)),
    bytes((8, 8, 1, 0, 1, 2, 5, 39)),
)
MARKDOWN = ("普通简介", "示例 🧪", "## 新章节", "~~~sh", "说明\n----", "", "##\t新章节")


def generate_project(rng: random.Random) -> dict:
    config = deepcopy(BASE_PROJECT)
    suffix = rng.randrange(10_000)
    config["project_name"] = f"示例项目 {suffix}"
    config["repository"] = f"example-org/sample-{suffix}"
    config["issue_prefix"] = f"SAMPLE-{suffix}"
    config["usage"] = ["在本地运行检查。", "", "```sh", "# 示例", "echo ok", "```"]
    modules = GITMODULES
    if rng.choice((False, True)):
        config["bitos"] = {
            "mcp": "https://bitos.example/mcp",
            "team_id": f"team-{suffix}",
            "team_name": f"示例团队 {suffix}",
            "project": f"sample-{suffix}",
        }
    for index in range(rng.randrange(4)):
        name = f"child-{index}"
        path = f"third_party/{name}"
        config["submodules"][path] = f"子仓 {index}"
        modules += (
            f"submodule.{name}.path\n{path}\0"
            f"submodule.{name}.branch\nrelease\0"
            f"submodule.{name}.url\nhttps://github.example/org/{name}.git\0"
        )
    return {"project.json": config, ".gitmodules": modules}


def parse_project(data: bytes):
    if data.startswith(DOCUMENT_PREFIX):
        try:
            value = json.loads(data[len(DOCUMENT_PREFIX):])
        except (ValueError, UnicodeError):
            return None
        if (
            isinstance(value, dict)
            and value.keys() == {"project.json", ".gitmodules"}
            and isinstance(value["project.json"], dict)
            and isinstance(value[".gitmodules"], str)
        ):
            return value
    return None


def encode_project(value: dict) -> bytes:
    return DOCUMENT_PREFIX + json.dumps(value, ensure_ascii=True, separators=(",", ":")).encode()


def mutate_project(value: dict, rng: random.Random) -> bytes:
    config = value["project.json"]
    field = rng.choice(("summary", "description", "usage", "issue_prefix", "repository", "bitos"))
    if field == "usage":
        lines = config.get(field)
        if isinstance(lines, list) and len(lines) < 18:
            config[field] = [*lines, "", rng.choice(MARKDOWN)]
        else:
            config[field] = [rng.choice(MARKDOWN)]
    elif field == "bitos" and isinstance(config.get(field), dict):
        selected = rng.choice(("mcp", "team_id", "team_name", "project"))
        config[field][selected] = rng.choice(MARKDOWN)
    elif rng.randrange(3) == 0:
        config[field] = rng.choice(MARKDOWN)
    else:
        original = str(config.get(field, ""))[:120].encode("utf-8", errors="replace")
        config[field] = atheris.Mutate(original[:120], 120).decode("utf-8", errors="replace")
    return encode_project(value)


def mutate_workflow(data: bytes, rng: random.Random) -> bytes:
    events = bytearray(data[:64] or rng.choice(SCENARIOS))
    index = rng.randrange(len(events))
    choice = rng.randrange(5)
    if choice == 0 and len(events) > 1:
        del events[index]
    elif choice == 1:
        events.insert(index, events[index])
    elif choice == 2:
        events[index] = (rng.randrange(4) << 4) | (events[index] & 15)
    elif choice == 3:
        events[index] = (events[index] & 0x30) | rng.randrange(12)
    else:
        previous = rng.randrange(len(events))
        events[index], events[previous] = events[previous], events[index]
    return WORKFLOW_PREFIX + bytes(events[:64])


def release_tuple(rng: random.Random) -> bytes:
    version = f"{rng.randrange(4)}.{rng.randrange(10)}.{rng.randrange(100)}"
    fields = [version] * 3
    if rng.random() < 0.35:
        fields[rng.randrange(3)] += rng.choice((" ", ".0", "-rc1", "\t"))
    if rng.random() < 0.20:
        fields.append(f"PRD 版本 `{version}`。")
    return b"2" + "\n".join(fields).encode()


def fit(data: bytes, max_size: int) -> bytes:
    if len(data) <= max_size:
        return data
    # Truncation can discard complete events. Keep structural project inputs whole.
    if data.startswith(WORKFLOW_PREFIX):
        return data[:max_size]
    return (WORKFLOW_PREFIX + SCENARIOS[0])[:max_size]


def mutate(data: bytes, max_size: int, seed: int) -> bytes:
    rng = random.Random(seed)
    if rng.random() < 0.12:
        return atheris.Mutate(data[:max_size], max_size)
    project = parse_project(data)
    if project and rng.random() < 0.75:
        return fit(mutate_project(project, rng), max_size)
    if data.startswith(WORKFLOW_PREFIX) and rng.random() < 0.75:
        return fit(mutate_workflow(data[len(WORKFLOW_PREFIX):], rng), max_size)
    choice = rng.randrange(3)
    if choice == 0:
        return fit(encode_project(generate_project(rng)), max_size)
    if choice == 1:
        return fit(WORKFLOW_PREFIX + rng.choice(SCENARIOS), max_size)
    return fit(release_tuple(rng), max_size)


def crossover(left: bytes, right: bytes, max_size: int, seed: int) -> bytes:
    rng = random.Random(seed)
    if left.startswith(WORKFLOW_PREFIX) and right.startswith(WORKFLOW_PREFIX):
        left, right = left[2:], right[2:]
        events = left[:rng.randrange(len(left) + 1)] + right[rng.randrange(len(right) + 1):]
        return fit(WORKFLOW_PREFIX + events[:64], max_size)
    first, second = parse_project(left), parse_project(right)
    if first and second:
        # Keep submodule declarations and their descriptions from the same parent.
        first["project.json"].update({
            "submodules": second["project.json"].get("submodules"),
            "bitos": second["project.json"].get("bitos"),
        })
        first[".gitmodules"] = second[".gitmodules"]
        return fit(encode_project(first), max_size)
    return mutate(left, max_size, seed)
