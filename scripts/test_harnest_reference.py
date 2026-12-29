"""Verification checks for Harnest Mintlify reference pages, SDK symbols, and docs.json.

Run from the repository root:
  python3 scripts/test_harnest_reference.py
  HARNEST_SOURCE=/path/to/Harnest-loop python3 scripts/test_harnest_reference.py
  python3 scripts/test_harnest_reference.py --check-nav
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent.parent
HARNEST_DIR = ROOT / "harnest"
API_DIR = HARNEST_DIR / "reference" / "api"
DOCS_JSON = ROOT / "docs.json"

# Build the legacy brand pattern dynamically so this script never embeds the forbidden word literally.
LEGACY_BRAND_PATTERN = re.compile(r"\b" + "open" + "sync" + r"\b", re.IGNORECASE)

# Expected reference pages under harnest/reference/api/.
EXPECTED_API_PAGES = (
    "overview.mdx",
    "go-sdk.mdx",
    "python-sdk.mdx",
    "node-sdk.mdx",
    "governance.mdx",
    "cli.mdx",
)

# Public symbols that must remain both documented and present in $HARNEST_SOURCE/sdk/.
SYMBOL_CONTRACTS: dict[str, tuple[tuple[str, str], ...]] = {
    "go-sdk.mdx": (
        ("NewAgent", "go/harnest"),
        ("AgentConfig", "go/harnest"),
        ("NewGraph", "go/harnest"),
        ("GraphConfig", "go/harnest"),
        ("NewModel", "go/harnest"),
        ("ModelConfig", "go/harnest"),
        ("ModelLifecycle", "go/harnest"),
        ("RunApp", "go/harnest"),
        ("RunUnits", "go/harnest"),
        ("SessionStore", "go/harnest"),
        ("AssetStore", "go/harnest"),
        ("MemoryStore", "go/harnest"),
        ("DurabilityStore", "go/harnest"),
        ("Lifecycle", "go/harnest"),
        ("ModelProvider", "go/harnest"),
        ("RegisterSessionStore", "go/harnest"),
        ("BeforeModel", "go/harnest"),
        ("AfterModelMutator", "go/harnest"),
        ("AgentRuntimePrincipal", "go/harnest"),
        ("NewTool", "go/harnest"),
        ("Tool", "go/harnest"),
        ("Decide", "go/harnest"),
        ("RequestApproval", "go/internal/unit"),
        ("CreateSchema", "go/stores/postgres"),
        ("NewWithClient", "go/stores/redis"),
    ),
    "python-sdk.mdx": (
        ("Agent", "python/harnest/sdk"),
        ("Graph", "python/harnest/sdk"),
        ("Model", "python/harnest/sdk"),
        ("configure_app", "python/harnest/sdk"),
        ("UnitContext", "python/harnest/sdk"),
        ("Suspension", "python/harnest/sdk"),
        ("RetryableError", "python/harnest/sdk"),
        ("Credential", "python/harnest/sdk"),
        ("lifecycle", "python/harnest/sdk"),
        ("model_provider", "python/harnest/sdk"),
        ("decide", "python/harnest/sdk"),
        ("Runtime", "python/harnest"),
        ("RunResult", "python/harnest"),
        ("SidecarClient", "python/harnest"),
    ),
    "node-sdk.mdx": (
        ("tool", "node"),
        ("task", "node"),
        ("cron", "node"),
        ("hook", "node"),
        ("agent", "node"),
        ("graph", "node"),
        ("model", "node"),
        ("configureApp", "node"),
        ("lifecycle", "node"),
        ("modelProvider", "node"),
        ("decide", "node"),
        ("Runtime", "node"),
        ("SidecarClient", "node"),
        ("clientTool", "node"),
    ),
    "governance.mdx": (
        ("GovernanceCore", "python/harnest"),
        ("ApprovalRequest", "python/harnest"),
        ("ApprovalRequiredError", "python/harnest"),
        ("PolicyDeniedError", "python/harnest"),
        ("HarnestPlugin", "python/harnest"),
        ("def govern(", "python/harnest/adk.py"),
        ("def govern(", "python/harnest/langgraph.py"),
    ),
}


def parse_frontmatter(text: str) -> dict[str, str]:
    """Extract top-level YAML frontmatter key/value pairs from an MDX document."""
    # Require opening delimiter on the very first line per Mintlify frontmatter rules.
    if not text.startswith("---\n"):
        return {}
    end = text.find("\n---", 4)
    # Return empty when the closing delimiter is missing so callers report an error.
    if end == -1:
        return {}
    data: dict[str, str] = {}
    for line in text[4:end].splitlines():
        # Ignore blank lines and YAML comments inside frontmatter.
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or ":" not in stripped:
            continue
        key, value = stripped.split(":", 1)
        data[key.strip()] = value.strip().strip('"').strip("'")
    return data


def count_code_fences(text: str) -> int:
    """Count top-level triple-backtick fence lines outside inline code."""
    count = 0
    for line in text.splitlines():
        # Match lines that open or close a fenced code block (allowing indentation for MDX components).
        if line.lstrip().startswith("```"):
            count += 1
    return count


def check_mdx_file(path: Path) -> list[str]:
    """Validate frontmatter, balanced code fences, and branding rules on one MDX file."""
    errors: list[str] = []
    rel = path.relative_to(ROOT)
    text = path.read_text(encoding="utf-8")
    frontmatter = parse_frontmatter(text)
    # Require title and description on every public Harnest MDX page.
    for required_key in ("title", "description"):
        if not frontmatter.get(required_key):
            errors.append(f"{rel}: missing frontmatter field '{required_key}'")
    # Ensure every fenced code block has a matching closing fence.
    if count_code_fences(text) % 2 != 0:
        errors.append(f"{rel}: unbalanced triple-backtick code fences")
    # Reject any accidental legacy product name reference across docs.
    if LEGACY_BRAND_PATTERN.search(text):
        errors.append(f"{rel}: contains forbidden legacy product name")
    return errors


def check_api_pages() -> list[str]:
    """Ensure every expected SDK and CLI reference page exists with valid frontmatter."""
    errors: list[str] = []
    # Fail loudly if the API reference directory itself is missing.
    if not API_DIR.is_dir():
        return [f"missing API reference directory: {API_DIR.relative_to(ROOT)}"]
    actual = sorted(p.name for p in API_DIR.glob("*.mdx"))
    expected = sorted(EXPECTED_API_PAGES)
    # Keep the API reference directory strictly aligned with the current pure-Go + polyglot SDK set.
    if actual != expected:
        errors.append(f"API pages mismatch: expected {expected}, found {actual}")
    return errors


def load_source_blob(sdk_root: Path, relative_target: str, cache: dict[str, str]) -> str:
    """Read and cache text from a single SDK file or non-test source files inside a directory."""
    # Reuse concatenated text across multiple symbol assertions targeting the same module.
    if relative_target in cache:
        return cache[relative_target]
    target = sdk_root / relative_target
    # Return empty string when missing so the caller records a clear error message.
    if not target.exists():
        cache[relative_target] = ""
        return ""
    if target.is_file():
        text = target.read_text(encoding="utf-8", errors="replace")
        cache[relative_target] = text
        return text
    chunks: list[str] = []
    for suffix in ("*.go", "*.py", "*.ts", "*.js"):
        for file_path in sorted(target.glob(suffix)):
            # Exclude unit tests so assertions verify production public API surfaces only.
            if file_path.name.endswith("_test.go") or file_path.name.startswith("test_"):
                continue
            chunks.append(file_path.read_text(encoding="utf-8", errors="replace"))
    blob = "\n".join(chunks)
    cache[relative_target] = blob
    return blob


def check_sdk_symbols(source_root: Path) -> list[str]:
    """Cross-check documented SDK symbols against real files in $HARNEST_SOURCE/sdk."""
    sdk_root = source_root / "sdk"
    # Fail fast when HARNEST_SOURCE does not point at a Harnest repository checkout.
    if not sdk_root.is_dir():
        return [f"HARNEST_SOURCE={source_root} does not contain sdk/"]
    errors: list[str] = []
    cache: dict[str, str] = {}
    for page_name, checks in SYMBOL_CONTRACTS.items():
        page_path = API_DIR / page_name
        # Skip symbol comparison for a page already reported missing by check_api_pages.
        if not page_path.is_file():
            continue
        page_text = page_path.read_text(encoding="utf-8")
        for symbol, target_rel in checks:
            display_symbol = symbol.replace("def ", "").rstrip("(")
            # Confirm the reference page documents the expected public symbol.
            if display_symbol not in page_text:
                errors.append(f"{page_name}: missing documented symbol '{display_symbol}'")
            blob = load_source_blob(sdk_root, target_rel, cache)
            # Confirm the backing SDK source still exports or defines the symbol.
            if symbol not in blob:
                errors.append(f"sdk/{target_rel}: symbol '{symbol}' not found in HARNEST_SOURCE")
    return errors


def collect_nav_strings(node: object, found: set[str]) -> None:
    """Recursively collect all page slug strings referenced anywhere in docs.json."""
    if isinstance(node, str):
        found.add(node)
        return
    if isinstance(node, list):
        for item in node:
            collect_nav_strings(item, found)
        return
    if isinstance(node, dict):
        for value in node.values():
            collect_nav_strings(value, found)


def check_docs_json(check_nav: bool) -> list[str]:
    """Validate docs.json syntax unconditionally and API nav entries when --check-nav is enabled."""
    # Ensure docs.json exists before attempting JSON parsing.
    if not DOCS_JSON.is_file():
        return ["missing docs.json"]
    try:
        data = json.loads(DOCS_JSON.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return [f"docs.json: invalid JSON ({exc})"]
    # Allow pre-nav subagent checks to pass before the coordinator updates docs.json.
    if not check_nav:
        return []
    errors: list[str] = []
    nav_pages: set[str] = set()
    collect_nav_strings(data.get("navigation", {}), nav_pages)
    for filename in EXPECTED_API_PAGES:
        slug = f"harnest/reference/api/{filename[:-4]}"
        # Verify every new SDK/CLI reference page is registered in navigation.
        if slug not in nav_pages:
            errors.append(f"docs.json: missing navigation entry '{slug}'")
    return errors


def main() -> int:
    """Run all enabled verification gates and print a concise pass/fail summary."""
    parser = argparse.ArgumentParser(description="Validate Harnest Mintlify reference documentation.")
    parser.add_argument(
        "--check-nav",
        action="store_true",
        help="Verify that every harnest/reference/api/*.mdx page is listed in docs.json navigation.",
    )
    args = parser.parse_args()

    errors: list[str] = []
    mdx_files = sorted(HARNEST_DIR.rglob("*.mdx"))
    # Guard against running from the wrong directory where no MDX docs exist.
    if not mdx_files:
        print("FAIL: no MDX files found under harnest/", file=sys.stderr)
        return 1

    for path in mdx_files:
        errors.extend(check_mdx_file(path))
    errors.extend(check_api_pages())
    errors.extend(check_docs_json(args.check_nav))

    source_env = os.environ.get("HARNEST_SOURCE", "").strip()
    source_checked = False
    # Cross-check SDK symbols only when HARNEST_SOURCE points to a Harnest checkout.
    if source_env:
        source_checked = True
        errors.extend(check_sdk_symbols(Path(source_env).resolve()))

    if errors:
        print(f"FAIL: {len(errors)} error(s) found:")
        for err in errors:
            print(f"  - {err}")
        return 1

    scope = " + SDK symbols" if source_checked else ""
    nav_scope = " + docs.json nav" if args.check_nav else ""
    print(f"OK: checked {len(mdx_files)} MDX files, docs.json syntax{scope}{nav_scope}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
