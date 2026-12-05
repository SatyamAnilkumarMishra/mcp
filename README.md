# eval-harness-mcp

A Model Context Protocol (MCP) server implemented in standard-library Python without third-party MCP SDKs. It communicates via JSON-RPC 2.0 over stdio and exposes `llm_eval_harness` capabilities (tools, resources, and prompts) to MCP clients.

## Architecture

```
client (Claude Desktop / MCP Inspector / test suite)
        |  JSON-RPC 2.0 over stdio
        v
   server.py   <-- transport, handshake, capability routing
        |
        v
   harness.py  <-- sync adapter over llm_eval_harness
        |
        v
   llm_eval_harness/  <-- DatasetLoader, EvaluationRunner, evaluators, MetricsTracker
```

- `server.py`: Line-delimited JSON-RPC 2.0 stdio server implementing `initialize`, `notifications/initialized`, `tools/list`, `tools/call`, `resources/list`, `resources/read`, `prompts/list`, and `prompts/get`.
- `harness.py`: Wraps the async `llm_eval_harness` pipeline into synchronous handlers and manages session run state.
- `llm_eval_harness/`: Evaluation framework with dataset loading, provider targets, evaluators, metrics aggregation, and JSONL result recording.
- `test_server.py`: Subprocess-based regression suite covering protocol lifecycle, tools, resources, prompts, and error handling.

## Capabilities

### Tools

| Tool | Description |
|---|---|
| `list_datasets` | List dataset files in `llm_eval_harness/dataset/` with sample counts |
| `run_eval` | Run a dataset against a model through the evaluation pipeline |
| `get_results` | Retrieve summary or per-sample (`detail: true`) results for a run |
| `list_run_history` | List all runs completed in the current server session |

### Resources

- `eval://dataset/<filename>`: Read raw JSON dataset files.
- `eval://reports/<run_id>`: Read detailed JSON results for completed session runs.

### Prompts

- `evaluate_career_advisor`: Domain evaluation template for Career Advisor responses.
- `analyze_benchmark_report`: Benchmark failure and pass-rate analysis prompt.

## Setup

```bash
pip install -r llm_eval_harness/requirements.txt
```

Set `GEMINI_API_KEY`, `OPENAI_API_KEY`, or `GROQ_API_KEY` in `.env` as needed.

## Usage

### Manual stdio testing

```bash
python server.py
```

### Regression test suite

```bash
python test_server.py
```

Protocol, resource, prompt, and error-path tests always run. The end-to-end `run_eval` test runs when `GEMINI_API_KEY` or `OPENAI_API_KEY` is set in the environment.

### MCP Inspector

```bash
npx @modelcontextprotocol/inspector python server.py
```

### Claude Desktop

Add to `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "eval-harness": {
      "command": "python",
      "args": ["/absolute/path/to/server.py"]
    }
  }
}
```
