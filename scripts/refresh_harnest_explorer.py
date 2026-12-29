#!/usr/bin/env python3
"""Refresh the Harnest project explorer from files produced by the Harnest CLI."""

import argparse
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
from textwrap import indent


LANGUAGES = {"go": "go", "ts": "ts", "python": "py"}
FILES = {
    "config": "config.yaml",
    "instructions": "instructions.md",
    "card": "agent-card.yaml",
    "ignore": ".gitignore",
    "agent": "agent.{ext}",
    "tools": "tools/lookup_order.{ext}",
    "tasks": "tasks/prepare_report.{ext}",
    "cron": "cron/daily_report.{ext}",
    "skills": "skills/getting-started/SKILL.md",
    "mcp": "mcp/knowledge.yaml",
    "lifecycle": "lifecycle/compaction.{ext}",
    "subagents": "subagents/helper/instructions.md",
    "plugins": "agent-plugins/starter/plugin.json",
    "extensions": "extensions/support_resources/extension.{ext}",
    "evals": "tests/evals/starter.evalset.json",
}
HIGHLIGHTING = {
    "": "text",
    ".go": "go",
    ".json": "json",
    ".md": "markdown",
    ".py": "python",
    ".ts": "typescript",
    ".yaml": "yaml",
}
START = "  // Begin generated CLI scaffolds.\n"
END = "  // End generated CLI scaffolds.\n"


def scaffold(binary, project, language):
    """Create the same sample resources for each supported project language."""
    subprocess.run(
        [binary, "init", str(project), "--lang", language, "--example"],
        cwd=project.parent,
        stdout=subprocess.DEVNULL,
        check=True,
    )
    commands = [
        ("add", "tool", "lookup-order"),
        ("add", "task", "prepare-report"),
        ("add", "cron", "daily-report", "--schedule", "0 9 * * 1-5"),
        ("add", "subagent", "helper"),
        ("add", "mcp", "knowledge", "--url", "https://mcp.example.invalid/mcp", "--token-env", "KNOWLEDGE_MCP_TOKEN"),
        ("extensions", "init", "support_resources"),
    ]
    # Use the project's working directory so every command follows its scaffolded language.
    for command in commands:
        subprocess.run([binary, *command], cwd=project, stdout=subprocess.DEVNULL, check=True)


def preview(project, path):
    """Read a rendered file and attach the code block's syntax language."""
    source = project / path
    return {
        "path": path,
        "language": HIGHLIGHTING[source.suffix],
        "code": source.read_text(encoding="utf-8").removesuffix("\n"),
    }


def snapshots(binary):
    """Collect language variants and store identical files once."""
    with tempfile.TemporaryDirectory(prefix="harnest-explorer-") as temporary:
        projects = {}
        # Keep the agent name identical so only the selected language can change the output.
        for language in LANGUAGES:
            project = Path(temporary) / language / "support-agent"
            project.parent.mkdir()
            scaffold(binary, project, language)
            projects[language] = project

        files = {}
        # Generate every section from all three projects, including language-neutral formats.
        for section, pattern in FILES.items():
            variants = {
                language: preview(projects[language], pattern.format(ext=extension))
                for language, extension in LANGUAGES.items()
            }
            go_preview = variants["go"]
            # Share a preview only when both its path and rendered content match across projects.
            files[section] = {"shared": go_preview} if all(
                variant == go_preview for variant in variants.values()
            ) else variants
        return files


def main():
    """Generate the source block or verify the checked-in previews."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--harnest", default="harnest", help="Path to the Harnest CLI for the docs version.")
    parser.add_argument("--check", action="store_true", help="Fail if any checked-in previews differ.")
    args = parser.parse_args()
    binary = shutil.which(args.harnest)
    # Resolve the executable before changing into the disposable projects.
    if binary is None:
        parser.error(f"Harnest executable not found: {args.harnest}")
    binary = str(Path(binary).resolve())

    snippet = Path(__file__).resolve().parents[1] / "snippets" / "harnest-project-explorer.jsx"
    original = snippet.read_text(encoding="utf-8")
    before, start, source = original.partition(START)
    _, end, after = source.partition(END)
    # Refuse to update the snippet unless the generated block has both boundaries.
    if not start or not end:
        parser.error(f"Missing generated block in {snippet}")

    generated = indent("const files = " + json.dumps(snapshots(binary), indent=2, ensure_ascii=False) + ";\n", "  ")
    updated = before + start + generated + end + after
    # Validation should never modify the working tree.
    if args.check:
        # Report drift so docs can be refreshed alongside scaffold changes.
        if original != updated:
            parser.exit(1, "Project previews are out of date. Rerun without --check.\n")
    else:
        snippet.write_text(updated, encoding="utf-8")


# Keep the generator importable for tooling without rewriting the snippet on import.
if __name__ == "__main__":
    main()
