// HarnestProjectExplorer compares the CLI scaffolds without leaving the selected section.
export const HarnestProjectExplorer = () => {
  // Refresh this block with python3 scripts/refresh_harnest_explorer.py.
  // Begin generated CLI scaffolds.
  const files = {
    "config": {
      "go": {
        "path": "config.yaml",
        "language": "yaml",
        "code": "apiVersion: harnest.dev/v1alpha1\nkind: Agent\nmetadata:\n  name: support-agent\n  displayName: Support Agent\nspec:\n  framework:\n    name: harnest\n  entrypoint: agent:RootAgent\n  interfaces:\n    cli: true\n  # Set your OpenAI-compatible endpoint and model before making live calls.\n  environment:\n    OPENAI_MODEL: your-model\n    OPENAI_BASE_URL: https://models.example.invalid/v1\n    # Optional: writes memory, summaries and skill drafts. Off until both values are set.\n    SMALL_MODEL: \"\"\n    SMALL_MODEL_BASE_URL: \"\"\n    # Optional: scores finished runs and compares workflows. Off until both values are set.\n    # Harnest never guesses an address, so conversations go only where you point them.\n    DECISION_MODEL: \"\"\n    DECISION_MODEL_BASE_URL: \"\"\n    # Set the keys in your shell or secret store, never in this file.\n    SMALL_MODEL_API_KEY: \"\"\n    DECISION_MODEL_API_KEY: \"\"\n  storage:\n    evals:\n      kind: sqlite\n    skills:\n      kind: sqlite"
      },
      "ts": {
        "path": "config.yaml",
        "language": "yaml",
        "code": "apiVersion: harnest.dev/v1alpha1\nkind: Agent\nmetadata:\n  name: support-agent\n  displayName: Support Agent\nspec:\n  framework:\n    name: harnest\n  entrypoint: agent:default\n  interfaces:\n    cli: true\n  # Set your OpenAI-compatible endpoint and model before making live calls.\n  environment:\n    OPENAI_MODEL: your-model\n    OPENAI_BASE_URL: https://models.example.invalid/v1\n    # Optional: writes memory, summaries and skill drafts. Off until both values are set.\n    SMALL_MODEL: \"\"\n    SMALL_MODEL_BASE_URL: \"\"\n    # Optional: scores finished runs and compares workflows. Off until both values are set.\n    # Harnest never guesses an address, so conversations go only where you point them.\n    DECISION_MODEL: \"\"\n    DECISION_MODEL_BASE_URL: \"\"\n    # Set the keys in your shell or secret store, never in this file.\n    SMALL_MODEL_API_KEY: \"\"\n    DECISION_MODEL_API_KEY: \"\"\n  storage:\n    evals:\n      kind: sqlite\n    skills:\n      kind: sqlite"
      },
      "python": {
        "path": "config.yaml",
        "language": "yaml",
        "code": "apiVersion: harnest.dev/v1alpha1\nkind: Agent\nmetadata:\n  name: support-agent\n  displayName: Support Agent\nspec:\n  framework:\n    name: harnest\n  entrypoint: agent:root_agent\n  interfaces:\n    cli: true\n  # Set your OpenAI-compatible endpoint and model before making live calls.\n  environment:\n    OPENAI_MODEL: your-model\n    OPENAI_BASE_URL: https://models.example.invalid/v1\n    # Optional: writes memory, summaries and skill drafts. Off until both values are set.\n    SMALL_MODEL: \"\"\n    SMALL_MODEL_BASE_URL: \"\"\n    # Optional: scores finished runs and compares workflows. Off until both values are set.\n    # Harnest never guesses an address, so conversations go only where you point them.\n    DECISION_MODEL: \"\"\n    DECISION_MODEL_BASE_URL: \"\"\n    # Set the keys in your shell or secret store, never in this file.\n    SMALL_MODEL_API_KEY: \"\"\n    DECISION_MODEL_API_KEY: \"\"\n  storage:\n    evals:\n      kind: sqlite\n    skills:\n      kind: sqlite"
      }
    },
    "instructions": {
      "shared": {
        "path": "instructions.md",
        "language": "markdown",
        "code": "Be concise, accurate, and helpful."
      }
    },
    "card": {
      "shared": {
        "path": "agent-card.yaml",
        "language": "yaml",
        "code": "name: support-agent\ndescription: Native Go Fused agent support-agent\nversion: 1.0.0\nsupportedInterfaces:\n  - url: http://127.0.0.1:1907/a2a\n    protocolBinding: JSONRPC\n    protocolVersion: \"1.0\"\ndefaultInputModes: [text/plain]\ndefaultOutputModes: [text/plain]\nskills:\n  - id: default\n    name: Default\n    description: General assistance\n    tags: [general]"
      }
    },
    "ignore": {
      "shared": {
        "path": ".gitignore",
        "language": "text",
        "code": "# Local data, such as conversations, and the generated SDK\n.harnest/\n.env\nnode_modules/\n__pycache__/"
      }
    },
    "agent": {
      "go": {
        "path": "agent.go",
        "language": "go",
        "code": "// Root agent configuration for this Fused Harnest bundle.\npackage agent\n\nimport \"github.com/usefused/harnest/sdk/go/harnest\"\n\n// RootAgent configures the root Harnest agent for this bundle.\nvar RootAgent = harnest.NewAgent(harnest.AgentConfig{\n\tName:        \"support_agent\",\n\tModel:       harnest.FromOpenAIEnvironment(),\n\tDescription: \"Helpful assistant.\",\n\tHistory:     \"session\",\n})"
      },
      "ts": {
        "path": "agent.ts",
        "language": "typescript",
        "code": "// Root agent configuration compiled to agent-ir.json and executed by the Fused Go loop.\nimport { agent } from \"@harnest/sdk\";\n\nexport default agent({\n  name: \"support-agent\",\n  description: \"Helpful assistant.\",\n});"
      },
      "python": {
        "path": "agent.py",
        "language": "python",
        "code": "\"\"\"Root agent configuration compiled to agent-ir.json and executed by the Fused Go loop.\"\"\"\n\nfrom harnest.sdk import Agent\n\nroot_agent = Agent(\n    name=\"support-agent\",\n    description=\"Helpful assistant.\",\n)"
      }
    },
    "tools": {
      "go": {
        "path": "tools/lookup_order.go",
        "language": "go",
        "code": "// Tool lookup_order for this Fused Harnest bundle.\npackage tools\n\nimport \"github.com/usefused/harnest/sdk/go/harnest\"\n\n// LookupOrderInput carries the input arguments for lookup_order.\ntype LookupOrderInput struct {\n\tQuery string `json:\"query\" desc:\"Input query\"`\n}\n\n// LookupOrder handles model tool invocations.\nvar LookupOrder = harnest.NewTool(func(ctx *harnest.Ctx, in LookupOrderInput) (any, error) {\n\treturn map[string]any{\"result\": in.Query}, nil\n})"
      },
      "ts": {
        "path": "tools/lookup_order.ts",
        "language": "typescript",
        "code": "import { s, tool } from \"@harnest/sdk\";\n\nexport default tool({\n  description: \"Handle one lookup order request.\",\n  input: {\n    request: s.string(\"What to handle\"),\n  },\n  async run(ctx, input) {\n    return { result: input.request };\n  },\n});"
      },
      "python": {
        "path": "tools/lookup_order.py",
        "language": "python",
        "code": "from harnest.sdk import tool\n\n\n@tool\ndef lookup_order(request: str) -> str:\n    \"\"\"Handle one lookup order request.\"\"\"\n    return request"
      }
    },
    "tasks": {
      "go": {
        "path": "tasks/prepare_report.go",
        "language": "go",
        "code": "// Task prepare_report for this Fused Harnest bundle.\npackage tasks\n\nimport \"github.com/usefused/harnest/sdk/go/harnest\"\n\n// PrepareReportInput carries the payload for prepare_report.\ntype PrepareReportInput struct {\n\tValue string `json:\"value\" desc:\"Task input value\"`\n}\n\n// PrepareReport executes background work on the default queue.\nvar PrepareReport = harnest.NewTask(func(ctx *harnest.Ctx, in PrepareReportInput) (any, error) {\n\treturn map[string]any{\"status\": \"completed\", \"value\": in.Value}, nil\n})"
      },
      "ts": {
        "path": "tasks/prepare_report.ts",
        "language": "typescript",
        "code": "import { s, task } from \"@harnest/sdk\";\n\nexport default task({\n  description: \"Perform one durable prepare report operation.\",\n  queue: \"default\",\n  maxRetries: 3,\n  input: {\n    payload: s.string(\"What to process\"),\n  },\n  async run(ctx, input) {\n    return { payload: input.payload, status: \"completed\" };\n  },\n});"
      },
      "python": {
        "path": "tasks/prepare_report.py",
        "language": "python",
        "code": "from harnest.sdk import task\n\n\n@task(queue=\"default\", max_retries=3)\nasync def prepare_report(payload: str) -> dict[str, str]:\n    \"\"\"Perform one prepare report operation.\"\"\"\n    return {\"payload\": payload, \"status\": \"completed\"}"
      }
    },
    "cron": {
      "go": {
        "path": "cron/daily_report.go",
        "language": "go",
        "code": "// Scheduled job daily_report for this Fused Harnest bundle.\npackage cron\n\nimport \"github.com/usefused/harnest/sdk/go/harnest\"\n\n// DailyReport runs on its configured UTC cron schedule.\nvar DailyReport = harnest.NewCron(\"0 9 * * 1-5\", func(ctx *harnest.Ctx) (any, error) {\n\treturn map[string]any{\"status\": \"completed\"}, nil\n})"
      },
      "ts": {
        "path": "cron/daily_report.ts",
        "language": "typescript",
        "code": "import { cron } from \"@harnest/sdk\";\n\nexport default cron({\n  description: \"Perform the scheduled daily report work.\",\n  schedule: \"0 9 * * 1-5\",\n  async run(ctx) {\n    return { status: \"completed\" };\n  },\n});"
      },
      "python": {
        "path": "cron/daily_report.py",
        "language": "python",
        "code": "from harnest.sdk import cron\n\n\n@cron(schedule=\"0 9 * * 1-5\", queue=\"default\", max_retries=3)\nasync def daily_report(ctx, data) -> dict[str, str]:\n    \"\"\"Perform the scheduled work and return a serializable result.\"\"\"\n    return {\"status\": \"completed\"}"
      }
    },
    "skills": {
      "shared": {
        "path": "skills/getting-started/SKILL.md",
        "language": "markdown",
        "code": "---\nname: getting-started\ndescription: Apply the agent's core instructions when answering a general request that does not require a more specialized skill.\n---\n\n# Getting started\n\n1. Identify the user's requested outcome before acting.\n2. Use a discovered tool only when it materially helps produce that outcome.\n3. State uncertainty plainly and never invent tool results or external facts.\n4. Return a concise answer with the most useful result first."
      }
    },
    "mcp": {
      "shared": {
        "path": "mcp/knowledge.yaml",
        "language": "yaml",
        "code": "transport: streamable_http\nurl: https://mcp.example.invalid/mcp\nheadersEnv:\n  Authorization: \"Bearer ${KNOWLEDGE_MCP_TOKEN}\"\nallowTools: []\ndenyTools: []"
      }
    },
    "lifecycle": {
      "go": {
        "path": "lifecycle/compaction.go",
        "language": "go",
        "code": "// Keeps long conversations within the model's context. Delete this file to turn summaries off.\npackage lifecycle\n\nimport \"github.com/usefused/harnest/sdk/go/harnest\"\n\nfunc init() {\n\tharnest.Lifecycle.Compaction(harnest.CompactionFeature{\n\t\tKeepMessages: 4, // the newest messages always stay word for word\n\n\t\t// Swap any step for your own function.\n\t\tWhen:      harnest.NearContextLimit(0.8), // part of the context that is full\n\t\tSummarize: harnest.SummarizeHistory,      // small model\n\t})\n}"
      },
      "ts": {
        "path": "lifecycle/compaction.ts",
        "language": "typescript",
        "code": "// Keeps long conversations within the model's context. Delete this file to turn summaries off.\nimport { lifecycle, nearContextLimit, summarizeHistory } from \"@harnest/sdk\";\n\nlifecycle.compaction({\n  keepMessages: 4, // the newest messages always stay word for word\n\n  // Swap any step for your own function.\n  when: nearContextLimit(0.8), // part of the context that is full\n  summarize: summarizeHistory, // small model\n});"
      },
      "python": {
        "path": "lifecycle/compaction.py",
        "language": "python",
        "code": "\"\"\"Keeps long conversations within the model's context. Delete this file to turn summaries off.\"\"\"\n\nfrom harnest.sdk import lifecycle, near_context_limit, summarize_history\n\nlifecycle.compaction(\n    keep_messages=4,  # the newest messages always stay word for word\n    # Swap any step for your own function.\n    when=near_context_limit(0.8),  # part of the context that is full\n    summarize=summarize_history,  # small model\n)"
      }
    },
    "subagents": {
      "shared": {
        "path": "subagents/helper/instructions.md",
        "language": "markdown",
        "code": "Handle delegated tasks for helper concisely and accurately."
      }
    },
    "plugins": {
      "shared": {
        "path": "agent-plugins/starter/plugin.json",
        "language": "json",
        "code": "{\n  \"$schema\": \"https://agent-plugins.org/schemas/1.0.0/plugin.schema.json\",\n  \"name\": \"starter\"\n}"
      }
    },
    "extensions": {
      "go": {
        "path": "extensions/support_resources/extension.go",
        "language": "go",
        "code": "// Application-local support_resources Harnest Extension for Fused.\npackage extension\n\nimport \"github.com/usefused/harnest/sdk/go/harnest\"\n\n// Extension owns reusable capabilities, tools, MCP connections, or lifecycle hooks for support_resources.\nvar Extension = harnest.NewExtension(\"support_resources\", \"0.1.0\")\n\nfunc init() {\n\t// Register this extension with the process-wide Harnest app registry on import.\n\tharnest.RegisterExtension(Extension)\n}"
      },
      "ts": {
        "path": "extensions/support_resources/extension.ts",
        "language": "typescript",
        "code": "// Identifies the support_resources extension bundled with the application worker.\nexport const extension = { name: \"support_resources\" } as const;"
      },
      "python": {
        "path": "extensions/support_resources/extension.py",
        "language": "python",
        "code": "\"\"\"Defines the support_resources extension for this Harnest agent.\"\"\"\n\n\nclass SupportResourcesExtension:\n    \"\"\"Identify the extension whose contributions are declared in extension.yaml.\"\"\"\n\n    name = \"support_resources\"\n\n\nextension = SupportResourcesExtension()"
      }
    },
    "evals": {
      "shared": {
        "path": "tests/evals/starter.evalset.json",
        "language": "json",
        "code": "{\n  \"eval_set_id\": \"starter\",\n  \"name\": \"Starter evaluation\",\n  \"eval_cases\": [\n    {\n      \"evalId\": \"answers_greeting\",\n      \"conversation\": [\n        {\n          \"userContent\": {\"role\": \"user\", \"parts\": [{\"text\": \"Say hello briefly.\"}]},\n          \"finalResponse\": {\"role\": \"model\", \"parts\": [{\"text\": \"Hello!\"}]}\n        }\n      ],\n      \"sessionInput\": {\"appName\": \"support-agent\", \"userId\": \"eval-user\", \"state\": {}}\n    }\n  ]\n}"
      }
    }
  };
  // End generated CLI scaffolds.

  const languages = { go: "Go", ts: "TypeScript", python: "Python" };
  const languageIcon = (id) => {
    if (id === "go") {
      return (
        <svg className="harnest-explorer-lang-icon" width="15" height="15" viewBox="0 0 24 24" fill="none" aria-hidden="true">
          <path d="M2.5 9.5h5M1.5 12h4.5M3 14.5h3.5" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" />
          <path d="M13.8 8.2a4.3 4.3 0 1 0 0 7.6 4.3 4.3 0 0 0 1.4-3.3h-3.1" stroke="currentColor" strokeWidth="1.9" strokeLinecap="round" strokeLinejoin="round" />
          <circle cx="19.5" cy="12" r="3.2" stroke="currentColor" strokeWidth="1.9" />
        </svg>
      );
    }
    if (id === "ts") {
      return (
        <svg className="harnest-explorer-lang-icon" width="15" height="15" viewBox="0 0 24 24" fill="none" aria-hidden="true">
          <rect x="2.5" y="2.5" width="19" height="19" rx="3.5" stroke="currentColor" strokeWidth="1.8" />
          <path d="M6.8 11.2h5.2M9.4 11.2v6.6M17.8 12.1c-.5-.6-1.2-.9-2.1-.9-1.2 0-2 .6-2 1.6 0 1 .7 1.4 2.1 1.7 1.4.3 2.2.8 2.2 2 0 1.2-1 2-2.4 2-1.1 0-2-.4-2.6-1.1" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round" />
        </svg>
      );
    }
    return (
      <svg className="harnest-explorer-lang-icon" width="15" height="15" viewBox="0 0 24 24" fill="none" aria-hidden="true">
        <path d="M12 3c-3.2 0-3 1.4-3 1.4V6.8h6v.8H7.2S4 7.3 4 11.8s2.7 4.3 2.7 4.3h1.6v-2.1s-.1-2.7 2.6-2.7h4.5s2.5 0 2.5-2.4V5.4S18.3 3 12 3Z" stroke="currentColor" strokeWidth="1.6" strokeLinejoin="round" />
        <path d="M12 21c3.2 0 3-1.4 3-1.4v-2.4H9v-.8h7.8s3.2.3 3.2-4.2-2.7-4.3-2.7-4.3h-1.6v2.1s.1 2.7-2.6 2.7H8.6s-2.5 0-2.5 2.4v3.5S5.7 21 12 21Z" stroke="currentColor" strokeWidth="1.6" strokeLinejoin="round" />
        <circle cx="10" cy="5.3" r="0.9" fill="currentColor" />
        <circle cx="14" cy="18.7" r="0.9" fill="currentColor" />
      </svg>
    );
  };
  const sections = [
    { id: "config", description: "Set the root entry point, interfaces, model environment, and storage.", href: "/harnest/build/project-configuration" },
    { id: "instructions", description: "Tell the agent how to respond.", href: "/harnest/build/project-configuration" },
    { id: "card", description: "Publish the agent's A2A capabilities and interfaces.", href: "/harnest/runtime/a2a/serve" },
    { id: "ignore", description: "Keep local caches and build output out of source control.", href: "/harnest/build/project-configuration" },
    { id: "agent", description: "Define the root agent for the entry point in config.yaml.", href: "/harnest/build/agents-and-graphs" },
    { id: "tools", label: "tools/", description: "Define a function the model can call.", href: "/harnest/build/agent-tools" },
    { id: "tasks", label: "tasks/", description: "Queue work to run in the background.", href: "/harnest/build/queued-tasks" },
    { id: "cron", label: "cron/", description: "Run work on a UTC schedule.", href: "/harnest/build/scheduled-tasks" },
    { id: "skills", label: "skills/", description: "Give the agent instructions it can load when needed.", href: "/harnest/build/agent-skills" },
    { id: "mcp", label: "mcp/", description: "Declare a remote MCP server and reference its token by environment variable.", href: "/harnest/build/mcp-client" },
    { id: "lifecycle", label: "lifecycle/", description: "Configure when Harnest summarizes long conversations.", href: "/harnest/runtime/lifecycle" },
    { id: "subagents", label: "subagents/", description: "Give a specialist agent its own instructions.", href: "/harnest/build/subagents" },
    { id: "plugins", label: "agent-plugins/", description: "Reuse portable resources such as skills and MCP connections.", href: "/harnest/build/agent-plugins" },
    { id: "extensions", label: "extensions/", description: "Define the entry point of a reusable Harnest Extension.", href: "/harnest/build/extensions/create" },
    { id: "evals", label: "tests/evals/", description: "Record expected answers in an evaluation set.", href: "/harnest/build/evaluations/eval-sets-and-configuration" },
  ];
  const [language, setLanguage] = useState("go");
  const [menuOpen, setMenuOpen] = useState(false);
  const [sectionIndex, setSectionIndex] = useState(0);
  const menuRef = useRef(null);
  const section = sections[sectionIndex];

  // Close the language popover when clicking outside or pressing Escape.
  useEffect(() => {
    if (!menuOpen) return;
    const onPointerDown = (event) => {
      if (menuRef.current && !menuRef.current.contains(event.target)) setMenuOpen(false);
    };
    const onKeyDown = (event) => {
      if (event.key === "Escape") setMenuOpen(false);
    };
    document.addEventListener("mousedown", onPointerDown);
    document.addEventListener("keydown", onKeyDown);
    return () => {
      document.removeEventListener("mousedown", onPointerDown);
      document.removeEventListener("keydown", onKeyDown);
    };
  }, [menuOpen]);

  // Language-neutral files have a single preview shared by all three projects.
  const fileFor = (id) => files[id][language] ?? files[id].shared;
  const selected = fileFor(section.id);

  // Keep the current section selected when comparing another language.
  const chooseLanguage = (id) => {
    setLanguage(id);
    setMenuOpen(false);
  };
  // Keep the comparison language selected when moving to another section.
  const selectSection = (event) => setSectionIndex(Number(event.currentTarget.value));
  return (
    <div className="harnest-explorer not-prose">
      <style>{`
        .harnest-explorer { border: 1px solid #8883; border-radius: 12px; overflow: visible; display: grid; grid-template-columns: 210px minmax(0, 1fr); margin: 24px 0; font-size: 13px; }
        .harnest-explorer-languages { grid-column: 1 / -1; display: flex; align-items: center; gap: 10px; padding: 10px 14px; border-bottom: 1px solid #8883; }
        .harnest-explorer-languages-label { font-weight: 500; opacity: 0.75; }
        .harnest-explorer-dropdown { position: relative; display: inline-block; }
        .harnest-explorer-trigger { display: inline-flex; align-items: center; gap: 7px; padding: 5px 10px; border: 1px solid #8884; border-radius: 7px; background: transparent; color: inherit; font: inherit; font-weight: 500; cursor: pointer; }
        .harnest-explorer-trigger:hover { background: #8881; }
        .harnest-explorer-trigger:focus-visible, .harnest-explorer-option:focus-visible { outline: 2px solid currentColor; outline-offset: -2px; }
        .harnest-explorer-lang-icon { flex-shrink: 0; opacity: 0.85; }
        .harnest-explorer-chevron { flex-shrink: 0; opacity: 0.65; margin-left: 2px; transition: transform 120ms ease; }
        .harnest-explorer-chevron[data-open="true"] { transform: rotate(180deg); }
        .harnest-explorer-menu { position: absolute; top: calc(100% + 6px); left: 0; min-width: 156px; padding: 4px; border: 1px solid #8884; border-radius: 9px; background: Canvas; color: CanvasText; box-shadow: 0 8px 24px rgba(0, 0, 0, 0.22); z-index: 30; }
        .harnest-explorer-option { display: flex; align-items: center; gap: 8px; width: 100%; padding: 7px 9px; border: 0; border-radius: 6px; background: transparent; color: inherit; font: inherit; text-align: left; cursor: pointer; }
        .harnest-explorer-option:hover { background: #8882; }
        .harnest-explorer-option[aria-selected="true"] { background: #8882; font-weight: 600; }
        .harnest-explorer-check { margin-left: auto; opacity: 0.8; }
        .harnest-explorer-nav { border-right: 1px solid #8883; min-width: 0; border-bottom-left-radius: 12px; overflow: hidden; }
        .harnest-explorer-heading { padding: 14px 16px; border-bottom: 1px solid #8883; font-weight: 500; overflow-wrap: anywhere; }
        .harnest-explorer-paths { padding: 8px; max-height: 520px; overflow-y: auto; }
        .harnest-explorer-path { display: flex; align-items: center; width: 100%; padding: 9px 10px; border: 0; border-radius: 6px; background: transparent; color: inherit; text-align: left; cursor: pointer; font: inherit; }
        .harnest-explorer-path:hover { background: #8881; }
        .harnest-explorer-path[aria-pressed="true"] { background: #8882; font-weight: 600; }
        .harnest-explorer-path:focus-visible, .harnest-explorer a:focus-visible { outline: 2px solid currentColor; outline-offset: -2px; }
        .harnest-explorer-preview { min-width: 0; height: 0; min-height: 100%; display: flex; flex-direction: column; border-bottom-right-radius: 12px; overflow: hidden; }
        .harnest-explorer-description { padding: 14px 16px; border-bottom: 1px solid #8883; line-height: 1.65; }
        .harnest-explorer-description p { margin: 0 0 8px; }
        .harnest-explorer-description a { color: inherit; text-decoration: underline; text-underline-offset: 3px; }
        /* Let the file list set the desktop height so long code can scroll inside the preview. */
        .harnest-explorer-code { height: 0; min-height: 0; flex: 1; overflow: auto; }
        .harnest-explorer-code > .code-block { margin: 0; min-height: 100%; border: 0; border-radius: 0; }
        .harnest-explorer-code [data-component-part="code-block-root"] { border-radius: 0; }
        @media (max-width: 640px) {
          .harnest-explorer { grid-template-columns: minmax(0, 1fr); }
          .harnest-explorer-nav { border-right: 0; border-bottom: 1px solid #8883; border-bottom-left-radius: 0; }
          .harnest-explorer-paths { max-height: 190px; }
          /* Stacked panels need their own code height because they have no adjacent file list. */
          .harnest-explorer-preview { height: auto; min-height: 0; border-bottom-left-radius: 12px; }
          .harnest-explorer-code { height: auto; flex: none; max-height: 400px; }
        }
      `}</style>
      <div className="harnest-explorer-languages">
        <span className="harnest-explorer-languages-label" id="harnest-language-label">Language</span>
        {/* Custom listbox dropdown renders language icons to match Mintlify's CodeGroup dropdown. */}
        <div className="harnest-explorer-dropdown" ref={menuRef}>
          <button
            type="button"
            className="harnest-explorer-trigger"
            aria-haspopup="listbox"
            aria-expanded={menuOpen}
            aria-labelledby="harnest-language-label"
            aria-controls="harnest-language-menu"
            onClick={() => setMenuOpen((open) => !open)}
          >
            {languageIcon(language)}
            <span>{languages[language]}</span>
            <svg className="harnest-explorer-chevron" data-open={menuOpen} width="12" height="12" viewBox="0 0 12 12" fill="none" aria-hidden="true">
              <path d="M3 4.5L6 7.5L9 4.5" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" />
            </svg>
          </button>
          {menuOpen && (
            <div id="harnest-language-menu" role="listbox" aria-labelledby="harnest-language-label" className="harnest-explorer-menu">
              {Object.entries(languages).map(([id, label]) => (
                <button
                  key={id}
                  type="button"
                  role="option"
                  aria-selected={id === language}
                  className="harnest-explorer-option"
                  onClick={() => chooseLanguage(id)}
                >
                  {languageIcon(id)}
                  <span>{label}</span>
                  {id === language && (
                    <svg className="harnest-explorer-check" width="13" height="13" viewBox="0 0 16 16" fill="none" aria-hidden="true">
                      <path d="M3.5 8.5L6.5 11.5L12.5 5" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" />
                    </svg>
                  )}
                </button>
              ))}
            </div>
          )}
        </div>
      </div>
      <div className="harnest-explorer-nav">
        <div className="harnest-explorer-heading">support-agent/</div>
        <nav className="harnest-explorer-paths" aria-label="Project files and folders">
          {/* Keep folder labels stable while root filenames follow the selected language. */}
          {sections.map(({ id, label }, index) => (
            <button key={id} type="button" className="harnest-explorer-path" value={index} aria-pressed={index === sectionIndex} aria-controls="harnest-file-preview" onClick={selectSection}>
              {label ?? fileFor(id).path}
            </button>
          ))}
        </nav>
      </div>
      <section id="harnest-file-preview" className="harnest-explorer-preview" aria-label="Selected file preview" aria-live="polite" aria-atomic="true">
        <div className="harnest-explorer-heading">{selected.path}</div>
        <div className="harnest-explorer-description">
          <p>{section.description}</p>
          <a href={section.href}>Read the guide →</a>
        </div>
        <div className="harnest-explorer-code">
          <CodeBlock key={selected.path + language} language={selected.language} lines>{selected.code}</CodeBlock>
        </div>
      </section>
    </div>
  );
};
