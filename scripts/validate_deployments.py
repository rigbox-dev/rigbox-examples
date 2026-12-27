#!/usr/bin/env python3
"""Check the examples: python3 scripts/validate_deployments.py (needs PyYAML)."""
import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
MODELS = {"google/gemini-4-hydrogen", "openai/gpt-4o", "anthropic/claude-sonnet-5.6"}
DEFAULTS = {"kind": "service", "memory": "512MB", "visibility": "private"}
problems = []


def check(ok, where, message):
    if not ok:
        problems.append(f"{where}: {message}")


def check_app(folder, app):
    name = folder.name
    check(app.get("port") and app.get("start"), name, "an app needs a port and a start command")
    for key, value in DEFAULTS.items():
        check(app.get(key) != value, name, f"{key}: {value} is the default")
    commands = f"{app.get('install')} {app.get('build')} {app['start']}"
    check("sudo" not in commands, name, "a command uses sudo")
    code = folder / app.get("path", ".")
    check(code.is_dir(), name, f"{code} is missing")
    for path in code.glob("package.json"):
        check((code / "package-lock.json").is_file(), name, f"{path} has no lockfile")
        package = json.loads(path.read_text())
        for package_name, version in {**package["dependencies"], **package["devDependencies"]}.items():
            check(version[0].isdigit(), name, f"{package_name} is not pinned")
    for path in code.glob("requirements.txt"):
        for line in path.read_text().split():
            check("==" in line, name, f"{line} is not pinned")


def check_example(folder):
    name = folder.name
    readme = (folder / "README.md").read_text()
    check(len(readme.splitlines()) <= 20, name, "the README is too long")
    check(f"cd {name}\n" in readme, name, f"the README does not say cd {name}")
    manifest = folder / "rig.yaml"
    if not manifest.exists():
        return
    doc = yaml.safe_load(manifest.read_text())
    check(doc["name"] == name, name, "rig.yaml has another name")
    check("rig deploy -e staging" in readme, name, "the README does not deploy to an environment")
    check(("workspace" in doc) == (name == "workspace-to-production"), name, "only workspace-to-production has a workspace")
    for app in doc.get("apps", {"app": doc}).values():
        check_app(folder, app)
    for secret in doc.get("secrets", []):
        check(f"rig secret set --name {secret}" in readme, name, f"the README does not set {secret}")


def main():
    index = (ROOT / "README.md").read_text()
    folders = [path.parent for path in sorted(ROOT.glob("*/README.md"))]
    for folder in folders:
        check(f"](./{folder.name}/)" in index, folder.name, "is not in the root README")
        check_example(folder)
        for path in folder.rglob("*"):
            if path.is_file() and path.suffix in {".md", ".yaml", ".py", ".js", ".ts", ".tsx", ".html"}:
                text = path.read_text()
                for model in set(re.findall(r"(?:google|openai|anthropic|rigbox)/[a-z][\w.-]*\w", text)) - MODELS:
                    check(False, path.relative_to(ROOT), f"names the model {model}")
                check(not re.search(r"rb_\w{16,}|sk-[\w-]{20,}", text), path.relative_to(ROOT), "holds a key")
    for link in re.findall(r"\]\(\./([^)]+)\)", index):
        check((ROOT / link).is_dir(), "README.md", f"links to {link}, which is missing")
    if problems:
        sys.exit("\n".join(problems))
    print(f"{len(folders)} examples checked.")


if __name__ == "__main__":
    main()
