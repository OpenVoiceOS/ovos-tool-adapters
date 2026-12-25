# ovos-tool-adapters

Two `ToolBox` plugins (`opm.agents.toolbox`) that give an OVOS agent the tools of an MCP server or of UTCP manuals.

## Map

| Path | Holds |
|---|---|
| `ovos_tool_adapters/mcp.py` | `MCPToolBox` (`ovos-mcp-toolbox`) |
| `ovos_tool_adapters/utcp.py` | `UTCPToolBox` (`ovos-utcp-toolbox`) |
| `ovos_tool_adapters/_schema.py` | JSON Schema to Pydantic, tool names, `AdapterToolOutput` |
| `ovos_tool_adapters/_async_runner.py` | the event loop thread of a toolbox |
| `ovos_tool_adapters/version.py` | the version block |
| `test/` | unit tests with fakes, and live tests with a local MCP server and a local UTCP manual |
| `docs/` | user pages, with `check_examples.py` |

## Commands

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e ".[test]"
.venv/bin/pytest test -v          # .github/workflows/build-tests.yml
ruff check .                      # .github/workflows/lint.yml
python3 docs/check_examples.py    # compares the docs tables with the code
```

`.github/workflows/coverage.yml` runs the same tests with coverage of `ovos_tool_adapters`, with no minimum.

## Rules

- `mcp` and `utcp` are optional extras. Import them inside the method that uses them. A toolbox with a missing SDK returns no tools.
- The MCP transport and session open and close on the same asyncio task (`test/test_mcp_close_regression.py`).
- Create no coroutine that nothing awaits, on any failure path (`test/test_mcp_close_regression.py`, `test/test_utcp.py`).
- `mcp.py` names `streamable_http_client` (`test/test_mcp_http_transport.py`).
- `opm-check.yml` requires the entry point `ovos-mcp-toolbox`, and checks its import and its interface.
- `UTCP_DOCS_URL` in `utcp.py` points to `docs/utcp.md`. Error messages send users there.
- A pull request targets `dev`. `release_workflow.yml` publishes a prerelease after a merge.
- The workflows write `version.py`. Do not edit it.
