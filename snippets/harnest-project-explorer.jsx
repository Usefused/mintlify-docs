export const HarnestProjectExplorer = () => {
  // Pair every path with its requirement and preview to keep selection consistent.
  const entries = [
  {
    "label": "config.yaml",
    "path": "config.yaml",
    "description": "Configure metadata, interfaces, model environment variables, and optional entrypoint. Keep secrets in the runtime environment.",
    "code": "apiVersion: harnest.dev/v1alpha1\nkind: Agent\nmetadata:\n  name: support-agent\n  displayName: Support Agent\nspec:\n  interfaces:\n    cli: true\n  # Set your OpenAI-compatible endpoint and model before making live calls.\n  environment:\n    OPENAI_MODEL: your-model\n    OPENAI_BASE_URL: https://models.example.invalid/v1",
    "language": "yaml",
    "optional": false,
    "href": "/harnest/build/project-configuration",
    "example": false
  },
  {
    "label": "instructions.md",
    "path": "instructions.md",
    "description": "Describe how the agent should respond and when to use its tools.",
    "code": "You are Support Agent.\n\nAnswer clearly, acknowledge uncertainty, and use discovered tools when they are relevant.",
    "language": "markdown",
    "optional": false,
    "href": "/harnest/build/project-configuration",
    "example": false
  },
  {
    "label": "agent-card.yaml",
    "path": "agent-card.yaml",
    "description": "Advertise the agent’s public capabilities and A2A 1.0 interfaces.",
    "code": "name: support-agent\ndescription: Native Go Fused agent support-agent\nversion: 1.0.0\nsupportedInterfaces:\n  - url: http://127.0.0.1:1907/a2a\n    protocolBinding: JSONRPC\n    protocolVersion: \"1.0\"\ndefaultInputModes: [text/plain]\ndefaultOutputModes: [text/plain]\nskills:\n  - id: default\n    name: Default\n    description: General assistance\n    tags: [general]",
    "language": "yaml",
    "optional": false,
    "href": "/harnest/runtime/a2a/serve",
    "example": false
  },
  {
    "label": "harnest.lock",
    "path": "harnest.lock",
    "description": "Commit the project schema version written by harnest init and upgraded by harnest upgrade.",
    "code": "apiVersion: harnest.dev/v1alpha1\nkind: ProjectLock\nprojectSchema: 8",
    "language": "yaml",
    "optional": false,
    "href": "/harnest/build/project-configuration",
    "example": false
  },
  {
    "label": ".gitignore",
    "path": ".gitignore",
    "description": "Keep local caches, compiled outputs, and temporary files out of source control.",
    "code": ".harnest/\ndist/\n__pycache__/\nnode_modules/",
    "language": "text",
    "optional": false,
    "href": "/harnest/build/project-configuration",
    "example": false
  },
  {
    "label": "agent.go",
    "path": "agent.go",
    "description": "Optional Go-authored root created with harnest init support-agent --lang go. Pair with go.mod and spec.entrypoint: agent:RootAgent.",
    "code": "package main\n\nimport \"github.com/usefused/harnest/sdk/go/harnest\"\n\nvar RootAgent = harnest.NewAgent(harnest.AgentConfig{\n    Name:  \"support_agent\",\n    Model: harnest.FromOpenAIEnvironment(),\n})",
    "language": "go",
    "optional": true,
    "href": "/harnest/reference/api/go-sdk",
    "example": true
  },
  {
    "label": "tools/",
    "path": "tools/lookup_order.go",
    "description": "Add model-callable tools in Go, TypeScript, Python, or WASM. Run harnest units sync after adding Go or TypeScript units.",
    "code": "package main\n\nimport \"github.com/usefused/harnest/sdk/go/unit\"\n\ntype OrderInput struct {\n    OrderID string `json:\"order_id\" doc:\"Order identifier\"`\n}\n\nfunc main() {\n    unit.Run(\"lookup_order\", unit.Tool(func(ctx *unit.Ctx, in OrderInput) (any, error) {\n        return map[string]any{\"order_id\": in.OrderID, \"status\": \"shipped\"}, nil\n    }))\n}",
    "language": "go",
    "optional": true,
    "href": "/harnest/build/agent-tools",
    "example": true,
    "title": "Go",
    "alternatives": [
      {
        "title": "TypeScript",
        "path": "tools/lookup_order.ts",
        "description": "TypeScript tools use @harnest/sdk with typed schema builders.",
        "code": "import { tool, s } from \"@harnest/sdk\";\n\nexport default tool({\n  description: \"Look up order status by ID.\",\n  input: { orderId: s.string(\"Order identifier\") },\n  async run(_ctx, { orderId }) {\n    return { orderId, status: \"shipped\" };\n  },\n});",
        "language": "typescript",
        "example": true,
        "href": "/harnest/build/agent-tools"
      },
      {
        "title": "Python",
        "path": "tools/lookup_order.py",
        "description": "Python tools run on host Python 3.13+ using the stdlib-only harnest.sdk — no virtualenv or wheels required.",
        "code": "from harnest.sdk import tool\n\n\n@tool\ndef lookup_order(order_id: str) -> dict:\n    \"\"\"Look up order status by ID.\"\"\"\n    return {\"order_id\": order_id, \"status\": \"shipped\"}",
        "language": "python",
        "example": true,
        "href": "/harnest/build/agent-tools"
      }
    ]
  },
  {
    "label": "tasks/",
    "path": "tasks/prepare_report.ts",
    "description": "Background tasks written in Go, TypeScript, or Python. Queue them from tools or hooks with ctx.deferTask.",
    "code": "import { task, s } from \"@harnest/sdk\";\n\nexport default task({\n  description: \"Prepare a report in the background.\",\n  queue: \"reports\",\n  maxRetries: 3,\n  input: { subject: s.string(\"Report subject\") },\n  async run(_ctx, { subject }) {\n    return { subject, status: \"ready\" };\n  },\n});",
    "language": "typescript",
    "optional": true,
    "href": "/harnest/build/queued-tasks",
    "example": true,
    "title": "TypeScript",
    "alternatives": [
      {
        "title": "Python",
        "path": "tasks/prepare_report.py",
        "description": "Python background tasks use the stdlib-only harnest.sdk.",
        "code": "from harnest.sdk import task\n\n\n@task(queue=\"reports\", max_retries=3)\ndef prepare_report(subject: str) -> dict:\n    \"\"\"Prepare a report result without external side effects.\"\"\"\n    return {\"subject\": subject, \"status\": \"ready\"}",
        "language": "python",
        "example": true,
        "href": "/harnest/build/queued-tasks"
      }
    ]
  },
  {
    "label": "cron/",
    "path": "cron/daily_report.ts",
    "description": "Five-column UTC cron schedules implemented in Go, TypeScript, or Python.",
    "code": "import { cron } from \"@harnest/sdk\";\n\nexport default cron({\n  description: \"Prepare a report on weekday mornings at 09:00 UTC.\",\n  schedule: \"0 9 * * 1-5\",\n  queue: \"reports\",\n  maxRetries: 3,\n  async run() {\n    return { status: \"ready\" };\n  },\n});",
    "language": "typescript",
    "optional": true,
    "href": "/harnest/build/scheduled-tasks",
    "example": true,
    "title": "TypeScript",
    "alternatives": [
      {
        "title": "Python",
        "path": "cron/daily_report.py",
        "description": "Python cron jobs run on host Python 3.13+ with zero extra dependencies.",
        "code": "from harnest.sdk import cron\n\n\n@cron(\"0 9 * * 1-5\", queue=\"reports\", max_retries=3)\ndef daily_report() -> dict:\n    \"\"\"Prepare a report on weekday mornings at 09:00 UTC.\"\"\"\n    return {\"status\": \"ready\"}",
        "language": "python",
        "example": true,
        "href": "/harnest/build/scheduled-tasks"
      }
    ]
  },
  {
    "label": "skills/",
    "path": "skills/getting-started/SKILL.md",
    "description": "Give each skill a directory and a SKILL.md with a name and description.",
    "code": "---\nname: getting-started\ndescription: Apply the agent's core instructions when answering a general request that does not require a more specialized skill.\n---\n\n# Getting started\n\n1. Identify the user's requested outcome before acting.\n2. Use a discovered tool only when it materially helps produce that outcome.\n3. State uncertainty plainly and never invent tool results or external facts.\n4. Return a concise answer with the most useful result first.",
    "language": "markdown",
    "optional": true,
    "href": "/harnest/build/agent-skills",
    "example": true
  },
  {
    "label": "mcp/",
    "path": "mcp/knowledge.yaml",
    "description": "Declare remote or stdio MCP servers declaratively. Read tokens from environment variables.",
    "code": "apiVersion: harnest.dev/v1alpha1\nkind: MCPServer\nmetadata:\n  name: knowledge\nspec:\n  transport: streamable_http\n  urlEnv: HARNEST_MCP_URL\n  prefix: knowledge",
    "language": "yaml",
    "optional": true,
    "href": "/harnest/build/mcp-client",
    "example": true
  },
  {
    "label": "lifecycle/",
    "path": "lifecycle/redact_tool_output.py",
    "description": "Add lifecycle hooks in Go, TypeScript, or Python to inspect or transform model and tool calls on every request.",
    "code": "from harnest.sdk import lifecycle\n\n\n@lifecycle.after_tool\ndef redact_tool_output(ctx, request):\n    \"\"\"Remove sensitive tokens from tool output before it reaches the model.\"\"\"\n    return {\"result\": request.get(\"result\")}",
    "language": "python",
    "optional": true,
    "href": "/harnest/runtime/lifecycle",
    "example": true,
    "title": "Python hook",
    "alternatives": [
      {
        "title": "TypeScript hook",
        "path": "lifecycle/audit_model.ts",
        "description": "Use @harnest/sdk lifecycle helpers for typed TypeScript hooks.",
        "code": "import { lifecycle } from \"@harnest/sdk\";\n\nexport default lifecycle.beforeModel(async (ctx, request) => {\n  ctx.log(\"info\", `calling model ${request.model ?? \"default\"}`);\n  return {};\n});",
        "language": "typescript",
        "example": true,
        "href": "/harnest/runtime/lifecycle"
      }
    ]
  },
  {
    "label": "subagents/",
    "path": "subagents/helper/instructions.md",
    "description": "Add a specialist agent folder with its own instructions and optional tools.",
    "code": "You are a research helper.\n\nSummarize the request, check the available sources, and flag missing details clearly.",
    "language": "markdown",
    "optional": true,
    "href": "/harnest/build/subagents",
    "example": true
  },
  {
    "label": "agent-plugins/",
    "path": "agent-plugins/warehouse/plugin.json",
    "description": "Add skills/ or mcp.json beside the plugin manifest.",
    "code": "{\n  \"$schema\": \"https://agent-plugins.org/schemas/1.0.0/plugin.schema.json\",\n  \"name\": \"warehouse\",\n  \"version\": \"1.0.0\",\n  \"description\": \"Query the shared warehouse\"\n}",
    "language": "json",
    "optional": true,
    "href": "/harnest/build/agent-plugins",
    "example": true
  },
  {
    "label": "extensions/",
    "path": "extensions/starter_runtime/extension.yaml",
    "description": "Package reusable tools, hooks, and capabilities under extensions/.",
    "code": "apiVersion: harnest.dev/v1alpha1\nkind: Extension\nmetadata:\n  name: starter_runtime\n  version: 0.1.0\ncapabilities: []",
    "language": "yaml",
    "optional": true,
    "href": "/harnest/build/extensions/create",
    "example": true
  },
  {
    "label": "tests/evals/",
    "path": "tests/evals/starter.evalset.json",
    "description": "Run offline evaluation sets with harnest test . --evals. The set ID must match the filename.",
    "code": "{\n  \"eval_set_id\": \"starter\",\n  \"name\": \"Starter evaluation\",\n  \"eval_cases\": [\n    {\n      \"evalId\": \"answers_greeting\",\n      \"conversation\": [\n        {\n          \"userContent\": {\"role\": \"user\", \"parts\": [{\"text\": \"Say hello briefly.\"}]},\n          \"finalResponse\": {\"role\": \"model\", \"parts\": [{\"text\": \"Hello!\"}]}\n        }\n      ],\n      \"sessionInput\": {\"appName\": \"support_agent\", \"userId\": \"eval-user\", \"state\": {}}\n    }\n  ]\n}",
    "language": "json",
    "optional": true,
    "href": "/harnest/build/evaluations/eval-sets-and-configuration",
    "example": true
  }
];
  const [selectedIndex, setSelectedIndex] = useState(0);
  const [previewIndex, setPreviewIndex] = useState(0);
  const entry = entries[selectedIndex];
  const previews = [entry, ...(entry.alternatives || [])];
  const selected = previews[previewIndex];
  // Native buttons keep every path reachable with Tab, Enter, and Space.
  const selectEntry = (event) => {
    // Each folder opens on its own default file, even after previewing an optional example.
    setPreviewIndex(0);
    setSelectedIndex(Number(event.currentTarget.value));
  };
  return (
    <div className="harnest-explorer not-prose">
      <style>{`
        .harnest-explorer { border: 1px solid #8883; border-radius: 12px; overflow: hidden; display: grid; grid-template-columns: 210px minmax(0, 1fr); margin: 24px 0; font-size: 13px; }
        .harnest-explorer-nav { border-right: 1px solid #8883; min-width: 0; }
        .harnest-explorer-heading { padding: 14px 16px; border-bottom: 1px solid #8883; font-weight: 500; min-height: 49px; }
        .harnest-explorer-paths { padding: 8px; max-height: 520px; overflow-y: auto; }
        .harnest-explorer-path { display: flex; align-items: center; justify-content: space-between; gap: 8px; width: 100%; padding: 9px 10px; border: 0; border-radius: 6px; background: transparent; color: inherit; text-align: left; cursor: pointer; font: inherit; }
        .harnest-explorer-path:hover { background: #8881; }
        .harnest-explorer-path[aria-pressed="true"] { background: #8882; font-weight: 600; }
        .harnest-explorer-path:focus-visible, .harnest-explorer a:focus-visible { outline: 2px solid currentColor; outline-offset: -2px; }
        .harnest-explorer-options { display: flex; gap: 4px; flex-wrap: wrap; padding: 8px; border-bottom: 1px solid #8883; }
        .harnest-explorer-options button { width: auto; padding: 7px 9px; }
        .harnest-explorer-tag { font: 10px ui-monospace, monospace; font-weight: 400; opacity: .65; }
        .harnest-explorer-preview { min-width: 0; height: 0; min-height: 100%; display: flex; flex-direction: column; }
        .harnest-explorer-description { padding: 14px 16px; border-bottom: 1px solid #8883; line-height: 1.65; }
        .harnest-explorer-description p { margin: 0 0 8px; }
        .harnest-explorer-description a { color: inherit; text-decoration: underline; text-underline-offset: 3px; }
        .harnest-explorer-example { font-size: 12px; opacity: .65; }
        /* Let the folder list set the desktop height; long code scrolls within the remaining space. */
        .harnest-explorer-code { height: 0; min-height: 0; flex: 1; overflow: auto; }
        .harnest-explorer-code > .code-block { margin: 0; min-height: 100%; border: 0; border-radius: 0; }
        .harnest-explorer-code [data-component-part="code-block-root"] { border-radius: 0; }
        @media (max-width: 640px) {
          .harnest-explorer { grid-template-columns: minmax(0, 1fr); }
          .harnest-explorer-nav { border-right: 0; border-bottom: 1px solid #8883; }
          .harnest-explorer-paths { max-height: 190px; }
          /* Stacked panels need their own code height once there is no adjacent folder column. */
          .harnest-explorer-preview { height: auto; min-height: 0; }
          .harnest-explorer-code { height: auto; flex: none; max-height: 400px; }
        }
      `}</style>
      <div className="harnest-explorer-nav">
        <div className="harnest-explorer-heading">support-agent/</div>
        <nav className="harnest-explorer-paths" aria-label="Generated project files and folders">
          {entries.map((entry, index) => (
            <button key={entry.label} type="button" className="harnest-explorer-path" value={index} aria-pressed={index === selectedIndex} aria-controls="harnest-file-preview" onClick={selectEntry}>
              <span>{entry.label}</span>
              {entry.optional && <span className="harnest-explorer-tag">optional</span>}
            </button>
          ))}
        </nav>
      </div>
      <section id="harnest-file-preview" className="harnest-explorer-preview" aria-label="Selected file preview" aria-live="polite" aria-atomic="true">
        {/* Show alternatives only where a folder has multiple language or file examples. */}
        {previews.length > 1 && (
          <div className="harnest-explorer-options" role="group" aria-label="Example variants">
            {previews.map((preview, index) => (
              <button key={preview.path} type="button" className="harnest-explorer-path" aria-pressed={index === previewIndex} onClick={() => setPreviewIndex(index)}>
                {preview.title}
              </button>
            ))}
          </div>
        )}
        <div className="harnest-explorer-heading">{selected.path}</div>
        <div className="harnest-explorer-description">
          <p>{selected.description}</p>
          {/* Label illustrative files so readers do not mistake them for generated files. */}
          {selected.example && <p className="harnest-explorer-example">Example file</p>}
          <a href={selected.href}>Read the guide →</a>
        </div>
        <div className="harnest-explorer-code">
          <CodeBlock key={selected.path} language={selected.language} lines>{selected.code}</CodeBlock>
        </div>
      </section>
    </div>
  );
};
