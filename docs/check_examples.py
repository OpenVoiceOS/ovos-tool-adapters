#!/usr/bin/env python3
"""Compare the tables and JSON blocks of the pages with the source files.

Reads the source as text and AST. It imports no package code.
"""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]
SRC = ROOT / "ovos_tool_adapters"
failures = []


def compare(what, documented, expected, count=None):
    print(f"compared {what}: {len(expected) if count is None else count} item(s)")
    if documented != expected:
        failures.append(f"{what}\n  documented: {documented}\n  source:     {expected}")


def tables(page, *header):
    """Return the rows of each table of *page* whose header starts with *header*."""
    found, rows = [], None
    for line in page.read_text(encoding="utf-8").splitlines() + [""]:
        cells = [c.strip() for c in line.strip().strip("|").split("|")] if line.startswith("|") else None
        if cells is None:
            rows = None
        elif rows is None:
            rows = []
            if cells[:len(header)] == list(header):
                found.append(rows)
        elif not set(cells[0]) <= {"-", ":"}:
            rows.append(cells)
    return found


def code(cell):
    return cell.strip("`")


def config_keys(module):
    """Map each key that *module* reads from ``self.config`` to its documented default."""
    keys = {}
    for node in ast.walk(ast.parse((SRC / module).read_text(encoding="utf-8"))):
        if isinstance(node, ast.Subscript) and ast.unparse(node.value) == "self.config":
            keys[node.slice.value] = "required"
        elif isinstance(node, ast.Call) and ast.unparse(node.func) == "self.config.get":
            default = ast.literal_eval(node.args[1]) if len(node.args) > 1 else None
            keys[node.args[0].value] = "none" if default is None else json.dumps(default)
    return keys


project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
entry_points = {name: target.split(":") for name, target in project["entry-points"]["opm.agents.toolbox"].items()}
keys = {name: config_keys(module.rsplit(".", 1)[1] + ".py") for name, (module, _) in entry_points.items()}

compare("README toolbox table",
        {code(r[0]): code(r[1]) for t in tables(PAGES[0], "Toolbox ID", "Class") for r in t},
        {name: cls for name, (_, cls) in entry_points.items()})

readme_tables = tables(PAGES[0], "Key", "Default")
for index, (name, page) in enumerate((("ovos-mcp-toolbox", "mcp.md"), ("ovos-utcp-toolbox", "utcp.md"))):
    page_table = tables(ROOT / "docs" / page, "Key", "Default")
    for where, table in ((f"README.md {name}", readme_tables[index:index + 1]), (f"docs/{page}", page_table[:1])):
        compare(f"settings of {where}", {code(r[0]): code(r[1]) for t in table for r in t}, keys[name])

output = next(n for n in ast.parse((SRC / "_schema.py").read_text(encoding="utf-8")).body
              if isinstance(n, ast.ClassDef) and n.name == "AdapterToolOutput")
fields = {}
for node in output.body:
    if isinstance(node, ast.AnnAssign):
        args = {k.arg: k.value for k in node.value.keywords}
        default = ast.literal_eval(node.value.args[0]) if node.value.args else []
        fields[node.target.id] = (ast.unparse(node.annotation), json.dumps(default) if default in ("", []) else repr(default))
compare("result fields of docs/architecture.md",
        {code(r[0]): (code(r[1]), code(r[2])) for t in tables(ROOT / "docs" / "architecture.md", "Field", "Type") for r in t},
        fields)

limit = int(re.search(r"^_MAX_TOOL_NAME_LENGTH = (\d+)$", (SRC / "_schema.py").read_text(encoding="utf-8"), re.M)[1])
compare("name length in docs/architecture.md",
        re.findall(r"cuts a name to (\d+) characters", (ROOT / "docs" / "architecture.md").read_text(encoding="utf-8")),
        [str(limit)])

sections, extras = 0, set()
for page in PAGES:
    text = page.read_text(encoding="utf-8")
    extras.update(re.findall(r"ovos-tool-adapters\[([a-z]+)\]", text))
    for block in re.findall(r"^```json\n(.*?)^```", text, re.M | re.S):
        pending = [json.loads(block)]
        while pending:
            node = pending.pop()
            for key, value in node.items():
                if key == "toolboxes":
                    compare(f"toolbox IDs in {page.name}", sorted(set(value) - set(entry_points)), [], len(value))
                elif key in keys:
                    sections += 1
                    compare(f"keys of {key} in {page.name}", sorted(set(value) - set(keys[key])), [], len(value))
                elif isinstance(value, dict):
                    pending.append(value)
compare("install extras named in the pages", sorted(extras - set(project["optional-dependencies"])), [], len(extras))
print(f"pages: {len(PAGES)}, toolbox sections in JSON blocks: {sections}")

for failure in failures:
    print(f"DIFFERENCE {failure}")
print(f"differences: {len(failures)}")
sys.exit(1 if failures else 0)
