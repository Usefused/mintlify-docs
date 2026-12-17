export const HarnestProjectExplorer = () => {
  // Pair every path with its requirement and preview to keep selection consistent.
  const entries = [
  {
    "label": "agent.py",
    "path": "agent.py",
    "description": "Choose the framework in config.yaml. Use durable.Agent for a recoverable run.",
    "code": "from harnest.agent import Agent\nfrom harnest.model import LiteLLMModel\n\n\nroot_agent = Agent(\n    name=\"support_agent\",\n    history=\"session\",\n    model=LiteLLMModel.from_openai_environment(),\n)",
    "language": "python",
    "optional": false,
    "href": "/harnest/build/agents-and-graphs",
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
    "label": "config.yaml",
    "path": "config.yaml",
    "description": "Set the model, endpoint and framework here. Keep credentials in the runtime environment.",
    "code": "apiVersion: harnest.dev/v1alpha1\nkind: Agent\nmetadata:\n  name: support-agent\n  displayName: Support Agent\nspec:\n  enabled: true\n  entrypoint: agent:root_agent\n  framework:\n    name: adk\n    mode: managed\n  runtime:\n    version: \"3.14\"\n    dependencyFile: pyproject.toml\n  # Set your OpenAI-compatible endpoint and model before making live calls.\n  environment:\n    OPENAI_MODEL: your-model\n    OPENAI_BASE_URL: https://models.example.invalid/v1\n    OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT: NO_CONTENT\n    ADK_CAPTURE_MESSAGE_CONTENT_IN_SPANS: \"false\"",
    "language": "yaml",
    "optional": false,
    "href": "/harnest/build/project-configuration",
    "example": false
  },
  {
    "label": "agent-card.yaml",
    "path": "agent-card.yaml",
    "description": "Advertise the agent’s public capabilities and A2A interfaces.",
    "code": "name: Support Agent\ndescription: A self-contained Harnest agent.\nversion: 0.1.0\nsupportedInterfaces:\n  - url: http://127.0.0.1:1907\n    protocolBinding: HTTP+JSON\n    protocolVersion: \"1.0\"\ncapabilities:\n  streaming: true\ndefaultInputModes:\n  - text/plain\ndefaultOutputModes:\n  - text/plain\nskills:\n  - id: respond\n    name: Respond\n    description: Responds clearly to user requests.\n    tags: [assistant]",
    "language": "yaml",
    "optional": false,
    "href": "/harnest/runtime/a2a/serve",
    "example": false
  },
  {
    "label": "pyproject.toml",
    "path": "pyproject.toml",
    "description": "Declare application dependencies here. Harnest supplies the framework.",
    "code": "[project]\nname = \"support-agent\"\nversion = \"0.1.0\"\nrequires-python = \">=3.14,<3.15\"\ndependencies = []\n\n[dependency-groups]\ndev = [\"pytest>=8,<9\"]\n\n[tool.uv]\npackage = false",
    "language": "toml",
    "optional": false,
    "href": "/harnest/build/project-configuration",
    "example": false
  },
  {
    "label": "harnest.lock",
    "path": "harnest.lock",
    "description": "Commit the schema version and the framework pin added by environment sync.",
    "code": "apiVersion: harnest.dev/v1alpha1\nkind: ProjectLock\nprojectSchema: 8",
    "language": "yaml",
    "optional": false,
    "href": "/harnest/build/project-configuration",
    "example": false
  },
  {
    "label": ".gitignore",
    "path": ".gitignore",
    "description": "Keep generated environments and local caches out of source control.",
    "code": ".harnest/\n.venv\n__pycache__/\n.pytest_cache/",
    "language": "text",
    "optional": false,
    "href": "/harnest/build/project-configuration",
    "example": false
  },
  {
    "label": "lib/",
    "path": "lib/messages.py",
    "description": "Import shared helpers through harnest.lib.messages.",
    "code": "def normalize(message: str) -> str:\n    \"\"\"Collapse whitespace in a message.\"\"\"\n    return \" \".join(message.split())",
    "language": "python",
    "optional": true,
    "href": "/harnest/build/data-models-and-shared-libraries",
    "example": true
  },
  {
    "label": "models/",
    "path": "models/messages.py",
    "description": "Import validated contracts through harnest.models.messages.",
    "code": "from pydantic import BaseModel, Field\n\n\nclass Message(BaseModel):\n    \"\"\"Validate a non-empty message.\"\"\"\n\n    text: str = Field(min_length=1)",
    "language": "python",
    "optional": true,
    "href": "/harnest/build/data-models-and-shared-libraries",
    "example": true
  },
  {
    "label": "tools/",
    "path": "tools/echo.py",
    "description": "Match the tool name to the filename. Use @durable.tool for replayable async calls.",
    "code": "from harnest.agent import tool\n\n\n@tool\ndef echo(message: str) -> str:\n    \"\"\"Return a message unchanged.\"\"\"\n    return message",
    "language": "python",
    "optional": true,
    "href": "/harnest/build/agent-tools",
    "example": true
  },
  {
    "label": "tasks/",
    "path": "tasks/prepare_report.py",
    "description": "Call directly to run inline or use .defer() to queue local work. Use @durable.task for replay.",
    "code": "from harnest.task import task\n\n\n@task(queue=\"reports\", max_retries=3)\nasync def prepare_report(subject: str) -> dict[str, str]:\n    \"\"\"Prepare a report result without external side effects.\"\"\"\n    return {\"subject\": subject, \"status\": \"ready\"}",
    "language": "python",
    "optional": true,
    "href": "/harnest/build/queued-tasks",
    "example": true
  },
  {
    "label": "cron/",
    "path": "cron/daily_report.py",
    "description": "Fixed schedules run locally in UTC. Use @durable.cron with shared storage to coordinate replicas.",
    "code": "from harnest.cron import cron\n\n\n@cron(\n    \"0 9 * * 1-5\",\n    queue=\"reports\",\n    max_retries=3,\n    arguments={\"subject\": \"daily\"},\n)\nasync def daily_report(subject: str) -> dict[str, str]:\n    \"\"\"Prepare a report on weekday mornings at 09:00 UTC.\"\"\"\n    return {\"subject\": subject, \"status\": \"ready\"}",
    "language": "python",
    "optional": true,
    "href": "/harnest/build/scheduled-tasks",
    "example": true
  },
  {
    "label": "subagents/",
    "path": "subagents/helper.py",
    "description": "Reference this helper by name in a graph. Use a folder for private capabilities.",
    "code": "from harnest.agent import Agent\nfrom harnest.model import LiteLLMModel\n\n\nhelper = Agent(\n    name=\"helper\",\n    model=LiteLLMModel.from_openai_environment(),\n    instruction=\"Summarize the request and acknowledge missing information.\",\n)",
    "language": "python",
    "optional": true,
    "href": "/harnest/build/subagents",
    "example": true
  },
  {
    "label": "mcp/",
    "path": "mcp/knowledge.py",
    "description": "Set HARNEST_MCP_URL to your server endpoint.",
    "code": "import os\n\nfrom harnest.mcp import MCPClient\n\n\ndef client():\n    \"\"\"Read the endpoint when Harnest discovers this client.\"\"\"\n    return MCPClient.streamable_http(\n        os.environ[\"HARNEST_MCP_URL\"],\n        prefix=\"knowledge\",\n    )",
    "language": "python",
    "optional": true,
    "href": "/harnest/build/mcp-client",
    "example": true
  },
  {
    "label": "lifecycle/",
    "path": "lifecycle/storage.py",
    "description": "The generated session store keeps conversation history in memory until the server stops.",
    "code": "\"\"\"Provide in-memory session storage for the managed agent.\"\"\"\n\nfrom harnest import lifecycle\nfrom harnest.store import MemoryStore\n\n\n@lifecycle.storage.sessions\ndef state_store():\n    \"\"\"Keep conversation history until the server stops.\"\"\"\n    return MemoryStore()",
    "language": "python",
    "optional": false,
    "href": "/harnest/runtime/session-storage",
    "example": false,
    "title": "Sessions",
    "alternatives": [
      {
        "title": "Recovery",
        "path": "lifecycle/recovery.py",
        "description": "Persist durable work on one host. For conversations to survive a restart, persist sessions too.",
        "code": "from harnest import lifecycle\nfrom harnest.durability import SQLiteDurabilityStore\n\n\n@lifecycle.storage.durability\ndef recovery():\n    return SQLiteDurabilityStore(\"/var/lib/support/runs.db\")",
        "language": "python",
        "example": true,
        "href": "/harnest/runtime/task-storage"
      },
      {
        "title": "Online evaluation",
        "path": "lifecycle/quality.py",
        "description": "Score sampled responses in the background. Use a writable directory for the evaluation database.",
        "code": "from harnest import evals, lifecycle\n\n\n@lifecycle.storage.custom(\"quality\")\ndef quality():\n    return evals.SQLiteEvalStore(\n        \"/var/lib/support/quality.db\",\n        namespace=\"support\",\n    )\n\n\n@evals.online(store=\"quality\", sample_rate=0.05)\ndef completion(event: evals.Event):\n    return evals.evaluate(metrics=[\"completed\"])",
        "language": "python",
        "example": true,
        "href": "/harnest/build/evaluations/online-evaluation"
      }
    ]
  },
  {
    "label": "extensions/",
    "path": "extensions/starter_runtime/extension.yaml",
    "description": "Pair the manifest with extension.py and put package hooks under lifecycle/.",
    "code": "apiVersion: harnest.dev/v1alpha1\nkind: Extension\nmetadata:\n  name: starter_runtime\n  version: 0.1.0\nruntime:\n  entrypoint: extension:extension\ncapabilities: []",
    "language": "yaml",
    "optional": true,
    "href": "/harnest/build/extensions/create",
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
    "label": "sandbox/",
    "path": "sandbox/calculations.py",
    "description": "Install the Docker example extension and assign calculations to the agent before using this sandbox.",
    "code": "from harnest.extensions.docker import docker\nfrom harnest.sandbox import SandboxNetworkPolicy\n\n\ncalculations = docker.sandbox(\n    image=\"python:3.12-slim\",\n    network_policy=SandboxNetworkPolicy.none(),\n    timeout_seconds=120,\n    max_output_bytes=1_048_576,\n)",
    "language": "python",
    "optional": true,
    "href": "/harnest/build/sandboxing",
    "example": true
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
    "label": "tests/evals/",
    "path": "tests/evals/starter.evalset.json",
    "description": "Run offline cases with harnest test . --evals. The set ID must match the filename.",
    "code": "{\n  \"eval_set_id\": \"starter\",\n  \"name\": \"Starter evaluation\",\n  \"eval_cases\": [\n    {\n      \"evalId\": \"answers_greeting\",\n      \"conversation\": [\n        {\n          \"userContent\": {\"role\": \"user\", \"parts\": [{\"text\": \"Say hello briefly.\"}]},\n          \"finalResponse\": {\"role\": \"model\", \"parts\": [{\"text\": \"Hello!\"}]}\n        }\n      ],\n      \"sessionInput\": {\"appName\": \"support_agent\", \"userId\": \"eval-user\", \"state\": {}}\n    }\n  ]\n}",
    "language": "json",
    "optional": true,
    "href": "/harnest/build/evaluations/eval-sets-and-configuration",
    "example": true
  },
  {
    "label": "tests/unit/",
    "path": "tests/unit/test_agent.py",
    "description": "Run unit tests with harnest test . and include live tests from tests/smoke/ with --smoke.",
    "code": "def test_agent_name(agent):\n    \"\"\"Check the generated agent’s public name without a model call.\"\"\"\n    assert agent.name == \"support_agent\"",
    "language": "python",
    "optional": true,
    "href": "/harnest/build/testing-and-compilation",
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
          {/* The guided project includes a session factory even before optional hooks are added. */}
          {entries.map((entry, index) => (
            <button key={entry.label} type="button" className="harnest-explorer-path" value={index} aria-pressed={index === selectedIndex} aria-controls="harnest-file-preview" onClick={selectEntry}>
              <span>{entry.label}</span>
              {entry.optional && <span className="harnest-explorer-tag">optional</span>}
            </button>
          ))}
        </nav>
      </div>
      <section id="harnest-file-preview" className="harnest-explorer-preview" aria-label="Selected file preview" aria-live="polite" aria-atomic="true">
        {/* Show alternatives only where a folder has multiple example files. */}
        {previews.length > 1 && (
          <div className="harnest-explorer-options" role="group" aria-label="Lifecycle examples">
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
