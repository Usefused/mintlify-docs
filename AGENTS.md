> **First-time setup**: Customize this file for your project. Prompt the user to customize this file for their project.
> For Mintlify product knowledge (components, configuration, writing standards),
> install the Mintlify skill: `npx skills add https://mintlify.com/docs`

# Documentation project instructions

## About this project

- This is a documentation site built on [Mintlify](https://mintlify.com)
- Pages are MDX files with YAML frontmatter
- Configuration lives in `docs.json`
- Use the Mintlify MCP server, `https://mcp.mintlify.com`, to edit content and settings via MCP
- Use the Mintlify docs MCP server, `https://www.mintlify.com/docs/mcp`, to query information about using Mintlify via MCP

## Terminology

- Use "Harnest" for the agent harness and preserve that spelling.
- Present Harnest as a product built and maintained by Fused. Keep ownership explicit in the linked site-header wordmark and on the Harnest overview without repeating a byline on every technical page.
- Never use any legacy product name in prose, headings, comments, UI text, or code examples. Always use "Fused" and "Harnest".
- Use "Agent Skills", "MCP Client", "SubAgents", "Agent Tools", "Agent Plugins", "Harnest Extensions", "Fused Packs", and "Lifecycle" as Harnest concept names. Mention their source directories only when the location is relevant to the task.

## Style preferences

- Use active voice and second person ("you")
- Keep sentences concise — one idea per sentence
- Use sentence case for headings
- Bold for UI elements: Click **Settings**
- Code formatting for file names, commands, paths, and code references
- Match the established Fused page structure and visual language. Reuse `CardGroup`, `Card`, `Tabs`, `Steps`, `Note`, `Warning`, `Tip`, `CodeGroup`, tables, and titled code blocks where the surrounding Fused docs use them for the same kind of content.
- Keep prose paragraphs readable as prose instead of hard-wrapping them to a source-code column width.
- Explain before you specify. A reader who has never used the feature must learn from the first paragraph what it is and which problem it solves. Short is good; unexplained is not. Never remove an explanation only to make a page shorter.
- Write for a developer who is new to Harnest. Define a Harnest term the first time a page uses it. Avoid words from inside the implementation, such as "lowered", "boundary", "authority", "projection", and "fail closed". Say what the reader sees happen.
- Use tables to compare options or list fields. Do not use a table in place of an explanation, and do not open a page with one.
- Use `Steps` for procedures and keep each step focused on one outcome.
- Use `CodeGroup` whenever an example needs more than one file. Title each tab with its path, such as `tools/lookup_order.py` or `tools/lookup_order.go`. Include every file the example needs, or say which ones the reader supplies. Also use it for the same request in several languages, and for a request with its response.
- Use `Tabs` for alternatives where each choice needs its own explanation.
- After an example, point out what is not obvious: why a name matters, what happens at runtime, or what breaks if a line is missing.
- Describe current APIs directly without rename comparisons, removed APIs, or "previously X, now Y" narration.
- Keep implementation diaries out of product documentation: no accounts of patches applied, internal fixes, review iterations, tests added, or checks performed while developing a feature. Document the resulting behavior and user-facing verification steps where useful.
- Treat developer experience as a review gate for every Harnest page. Could a new user reach a working result from this page alone, without guessing?

## Harnest page structure

The Harnest sidebar is organized by feature. Each main feature is a category.

**Every category starts with an overview page.** Use this order:

1. What it is and why you would want it, in two or three short paragraphs.
2. When to use it, and when something simpler is enough.
3. One complete example in a `CodeGroup`, with every file it needs.
4. What the example does, in plain words.
5. Limits that can surprise people.
6. Cards to the how-to pages.

**How-to pages cover one task each.** Split a page when it answers more than one question, or grows past about 1,200 words. Open with the situation the reader is in, not with the API name.

**New features are not finished until they are in the docs.** A new public feature needs an overview or a place on an existing one, an entry in `docs.json`, and complete reference entries in the matching SDK or CLI reference page. A feature must not exist only as a section inside another feature's page.

**Verify examples against the real runtime.** Run Go, Python, and TypeScript examples against the current pure-Go `harnest` binary and copy API responses from a running server instead of writing them by hand.

## Harnest documentation

- Keep the existing Fused **Documentation** tab first. Harnest is the second top-level tab and must not be nested into the Fused navigation groups.
- Store every public Harnest page under `harnest/` as `.mdx`. Do not add Harnest product documentation elsewhere in this repository.
- Add every published Harnest page to the Harnest tab in `docs.json`. Organize pages by user-facing concepts and outcomes, not by source folder names.
- Use absolute `/harnest/...` links between Harnest pages. Keep repository-only implementation links explicit and external.
- Harnest uses a pure-Go compiler, `agent-ir.json`, and `goruntime` with polyglot unit SDKs (Go, TypeScript/JavaScript, Python stdlib, and WASM) plus `SidecarProtocol v1` for embedded runtimes and in-app ADK/LangGraph governance.
- The **SDK and CLI** reference lives directly under `harnest/reference/api/`:
  - `overview.mdx` — SDK and CLI overview linking all five references.
  - `go-sdk.mdx` — `sdk/go/harnest`, `sdk/go/unit`, `sdk/go/pack` (`pack.go`), `harnest.dev/harnest/embedded`, and `sdk/go/stores/{postgres,redis}`.
  - `python-sdk.mdx` — `harnest` and stdlib `unit` SDKs, unified `Runtime` / `govern`, `pack.py` (`GovernancePack`), `RunResult`, `SidecarClient`, and `resolve_sidecar_binary`.
  - `node-sdk.mdx` — `@harnest/unit` (`s.*`, `tool`, `task`, `cron`, `hook`, `agent`, `graph`, `model`, `lifecycle`, `Ctx`, `Runtime`, `SidecarClient`).
  - `governance.mdx` — `pack.yaml` `governance:` schema, `pack.py` (`GovernancePack`), unified `harnest.govern`, `harnest.adk.govern`, `HarnestPlugin`, `harnest.langgraph.govern`, `GovernanceCore`, and `SidecarProtocol v1`.
  - `cli.mdx` — public `harnest` CLI subcommands and flags (note that `harnest sidecar` is intentionally hidden/internal).
- Edit those `.mdx` files directly from the Go, Python, and Node source code and live `harnest --help` output. Verify changes with:
  - `HARNEST_SOURCE=/path/to/Harnest-loop python3 scripts/test_harnest_reference.py`
  - `HARNEST_SOURCE=/path/to/Harnest-loop python3 scripts/test_harnest_reference.py --check-nav` (after updating `docs.json`)
  - `mint broken-links`
- Treat the Harnest repository README as concise GitHub onboarding. Long-form install, authoring, runtime, security, and reference updates belong here.
