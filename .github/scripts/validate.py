"""Checks that the plugin manifests and skills would load after an install."""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PLUGIN_MANIFESTS = [
    ".claude-plugin/plugin.json",
    ".codex-plugin/plugin.json",
    "chatgpt/plugin.json",
]
OTHER_MANIFESTS = [
    ".agents/plugins/marketplace.json",
    ".claude-plugin/marketplace.json",
    ".mcp.json",
    "chatgpt/mcp.json",
    "server.json",
]
errors = []
manifests = {}


def local_paths(value):
    """Every "./..." string in a manifest names a file or folder of this repo."""
    if isinstance(value, str) and value.startswith("./"):
        yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from local_paths(item)
    elif isinstance(value, list):
        for item in value:
            yield from local_paths(item)


for name in PLUGIN_MANIFESTS + OTHER_MANIFESTS:
    try:
        manifests[name] = json.loads((ROOT / name).read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        errors.append(f"{name}: {error}")
        continue
    for path in local_paths(manifests[name]):
        if not (ROOT / path).exists():
            errors.append(f"{name}: {path} does not exist")

# server.json is left out: the MCP Registry entry has its own version.
versions = {name: manifests[name].get("version") for name in PLUGIN_MANIFESTS if name in manifests}
if None in versions.values() or len(set(versions.values())) > 1:
    errors.append(f"plugin versions are missing or differ: {versions}")

skills = sorted(path for path in (ROOT / "skills").glob("*") if path.is_dir())
if not skills:
    errors.append("skills/: no skill found")
for skill in skills:
    file = skill / "SKILL.md"
    text = file.read_text(encoding="utf-8") if file.exists() else ""
    header = re.match(r"---\n(.*?)\n---\n", text, re.DOTALL)
    fields = dict(re.findall(r"^(\w+): *(\S.*)$", header.group(1), re.MULTILINE)) if header else {}
    if fields.get("name") != skill.name:
        errors.append(f"skills/{skill.name}/SKILL.md: name must be {skill.name}")
    if "description" not in fields:
        errors.append(f"skills/{skill.name}/SKILL.md: description is missing")

for error in errors:
    print(f"error: {error}")
if errors:
    sys.exit(1)
print(f"{len(manifests)} manifests and {len(skills)} skills are valid")
