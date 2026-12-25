#!/usr/bin/env python3
"""Compare the tables and examples of the docs with the source and the tests.

Reads files only. It runs no example and imports nothing from the package.
"""
import ast
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NOT_RUN = ["every python and bash block: a run needs the package and its dependencies"]

failures = []
compared = []


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def tree(path):
    return ast.parse(read(path))


def check(label, documented, actual):
    compared.append(label)
    if documented != actual:
        failures.append(f"{label}\n  docs:   {documented}\n  source: {actual}")


def rows(page, header):
    """Cells of the table of `page` whose header row is `header`, markdown code marks removed."""
    lines = iter(read(page).splitlines())
    for line in lines:
        if line.strip() == header:
            next(lines)
            out = []
            for row in lines:
                if not row.strip().startswith("|"):
                    break
                out.append([c.strip().replace("`", "") for c in row.strip().strip("|").split("|")])
            return out
    failures.append(f"{page}: no table with the header {header}")
    return []


def methods(path, cls):
    node = next(n for n in tree(path).body if isinstance(n, ast.ClassDef) and n.name == cls)
    return {f.name for f in node.body if isinstance(f, ast.FunctionDef) and not f.name.startswith("_")}


# ── entry points and stage IDs ───────────────────────────────────────────────
entry_points = tomllib.loads(read("pyproject.toml"))["project"]["entry-points"]["opm.pipeline"]
check("entry points (ovos-plugin.md)",
      {r[0]: r[1] for r in rows("docs/ovos-plugin.md", "| Entry point | Class | Behaviour |")},
      {name: target.split(":")[1] for name, target in entry_points.items()})
check("stage IDs (ovos-plugin.md)",
      {r[0]: r[1].split(", ") for r in rows("docs/ovos-plugin.md", "| Plugin | Stage IDs |")},
      {name: [f"{name}-{level}" for level in ("high", "medium", "low")] for name in entry_points})

# ── configuration keys and defaults ──────────────────────────────────────────
defaults = dict(re.findall(r'self\.config\.get\("(\w+)"\) or ([\d.]+)', read("palavreado/opm.py")))
for page in ("README.md", "docs/ovos-plugin.md"):
    check(f"configuration table ({page})",
          {r[0]: r[1] for r in rows(page, "| Key | Default | Effect |")}, defaults)
    for block in re.findall(r"```json\n(.*?)```", read(page), re.S):
        check(f"configuration JSON ({page})", dict(re.findall(r'"(\w+)": ([\d.]+)', block)), defaults)

# ── bus messages ─────────────────────────────────────────────────────────────
subscribed, replies = set(), set()
for node in ast.walk(tree("palavreado/opm.py")):
    if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)):
        continue
    if node.func.attr == "on" and node.args:
        topic = node.args[0]
        if isinstance(topic, ast.Constant):
            subscribed.add(topic.value)
        else:  # str(SpecMessage.INTENT_ENABLE) is the topic ovos.intent.enable
            subscribed.add("ovos." + topic.args[0].attr.lower().replace("_", "."))
    if node.func.attr == "reply" and node.args and isinstance(node.args[0], ast.Constant):
        replies.add(node.args[0].value)
registrations = rows("docs/bus-messages.md", "| Message type | Data that the plugin reads | Effect |")
registrations += [
    [c.strip().replace("`", "") for c in line.strip().strip("|").split("|")]
    for line in read("docs/bus-messages.md").split("## Adapt registration")[1].split("\n\n")[1].splitlines()[2:]]
queries = rows("docs/bus-messages.md", "| Request | Data | Reply | Reply data |")
check("subscribed message types (bus-messages.md)",
      {r[0] for r in registrations} | {r[0] for r in queries}, subscribed)
check("reply message types (bus-messages.md)", {r[2] for r in queries}, replies)

# ── public members ───────────────────────────────────────────────────────────
check("IntentCreator methods (library.md)",
      {r[0] for r in rows("docs/library.md", "| Method | Slot | Samples |")},
      methods("palavreado/builder.py", "IntentCreator"))
check("IntentContainer members (library.md)",
      {r[0] for r in rows("docs/library.md", "| `IntentContainer` member | Effect |")},
      methods("palavreado/__init__.py", "IntentContainer"))
check("HierarchicalIntentContainer methods (library.md)",
      {r[0] for r in rows("docs/library.md", "| `HierarchicalIntentContainer` method | Effect |")},
      methods("palavreado/hierarchical.py", "HierarchicalIntentContainer"))

# ── normalisation and score ──────────────────────────────────────────────────
normaliser = next(n for n in tree("palavreado/bracket_expansion.py").body
                  if isinstance(n, ast.FunctionDef) and n.name == "drop_apostrophes")
variants = next(n.value for n in ast.walk(normaliser) if isinstance(n, ast.Assign))
check("characters that become a space (matching.md)",
      [r[0] for r in rows("docs/matching.md", "| Code point | Character |")],
      [f"U+{ord(c.value):04X}" for c in variants.elts])

core = read("palavreado/__init__.py")
patterns = [r"partial_conf = ([\d.]+) / n_req",
            r"partial_opt_conf = ([\d.]+) / \(n_opt",
            r"key=lambda x: len\(x\.split\(\)\), reverse=True\), (0\.\d+)",
            r"conf \+= partial_conf \* ([\d.]+)",
            r"conf \+= partial_opt_conf \* (0\.2)\b",
            r"\(r_words / q_words\) \* ([\d.]+)",
            r"coverage \* ([\d.]+)",
            r"max\(n_total_slots, 1\)\) \* ([\d.]+)"]
constants = [m.group(1) if (m := re.search(p, core)) else None for p in patterns]
check("score constants (matching.md)",
      [r[1].split(",")[0] for r in rows("docs/matching.md", "| Part of the score | Value |")], constants)


# ── examples against the test assertions ─────────────────────────────────────
def slots_and_name(nodes):
    """{intent name: {slot: samples}} for each IntentCreator chain under `nodes`."""
    intents, variables, strings = {}, {}, {}
    for stmt in nodes:
        if isinstance(stmt, ast.Assign) and isinstance(stmt.value, ast.Constant):
            strings[stmt.targets[0].id] = stmt.value.value
    for node in (n for stmt in nodes for n in ast.walk(stmt)):
        if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)):
            continue
        if not node.func.attr.startswith(("require", "optional")) or len(node.args) != 2:
            continue
        root = node.func.value
        while isinstance(root, ast.Call) and isinstance(root.func, ast.Attribute):
            root = root.func.value
        if not (isinstance(root, ast.Call) and getattr(root.func, "id", "") == "IntentCreator"):
            continue
        key, value = node.args
        samples = strings[value.id] if isinstance(value, ast.Name) else ast.literal_eval(value)
        intents.setdefault(root.args[0].value, {})[(node.func.attr, key.value)] = samples
    return intents


asserted = {}
for func in (n for n in ast.walk(tree("test/test_palavreado.py")) if isinstance(n, ast.FunctionDef)):
    intents = slots_and_name(func.body)
    for node in ast.walk(func):
        if (isinstance(node, ast.Call) and getattr(node.func, "attr", "") == "assertEqual"
                and isinstance(node.args[0], ast.Call)
                and getattr(node.args[0].func, "attr", "") == "calc_intent"
                and isinstance(node.args[1], ast.Dict)):
            expected = ast.literal_eval(node.args[1])
            asserted[node.args[0].args[0].value] = (expected, intents.get(expected["name"]))

examples = 0
for page in ["README.md"] + sorted(f"docs/{p.name}" for p in (ROOT / "docs").glob("*.md")):
    for code, output in re.findall(r"```python\n((?:(?!```).)*?)```\n\n```text\n(.*?)```", read(page), re.S):
        examples += 1
        body = ast.parse(code).body
        query = next(n.args[0].value for n in ast.walk(ast.parse(code))
                     if isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "calc_intent")
        if query not in asserted:
            failures.append(f"{page}: no test asserts the result of {query!r}")
            continue
        expected, registered = asserted[query]
        name, conf, keywords, remainder = output.splitlines()
        # a dict comparison: the test literal does not fix the order of the keys
        check(f"output of {query!r} ({page})",
              {"name": name, "conf": float(conf), "keywords": ast.literal_eval(keywords),
               "utterance_remainder": remainder},
              {k: expected[k] for k in ("name", "conf", "keywords", "utterance_remainder")})
        check(f"slots of {expected['name']!r} ({page})", slots_and_name(body).get(expected["name"]), registered)
check("examples with output", examples, 3)

# ── data set counts and page index ───────────────────────────────────────────
dataset = {n.targets[0].id: n.value for n in tree("benchmark/dataset.py").body if isinstance(n, ast.Assign)}
check("data set counts (benchmark.md)",
      re.search(r"has (\d+) intents in (\d+) domains", read("docs/benchmark.md")).groups(),
      (str(len(dataset["INTENTS"].keys)), str(len(dataset["DOMAINS"].keys))))
pages = {p.name for p in (ROOT / "docs").glob("*.md")} - {"index.md"}
check("page table (index.md)", set(re.findall(r"\]\((\w[\w-]*\.md)\)", read("docs/index.md"))), pages)
check("page table (README.md)", set(re.findall(r"\]\(docs/([\w-]+\.md)\)", read("README.md"))), pages)

for label in compared:
    print(f"compared: {label}")
for item in NOT_RUN:
    print(f"NOT_RUN: {item}")
for failure in failures:
    print(f"DIFF: {failure}")
print(f"{len(compared)} comparisons, {len(failures)} differences")
sys.exit(1 if failures else 0)
