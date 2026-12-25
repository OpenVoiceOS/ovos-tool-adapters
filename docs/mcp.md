# MCP servers
<!-- agent-hint
covers: the settings, transports, tool list and results of MCPToolBox
source: ovos_tool_adapters/mcp.py, ovos_tool_adapters/_schema.py
generated: no
verify: python3 docs/check_examples.py
see: configuration.md, architecture.md
-->

`ovos-mcp-toolbox` connects to one MCP server and turns each of its tools into a tool of the agent. This page gives the settings for each transport.

The toolbox connects when a program builds it, and it keeps the session open for the tool calls. Install it with the `mcp` extra:

```bash
uv pip install --prerelease=allow "ovos-tool-adapters[mcp]"
```

## A server that runs as a command

The `stdio` transport starts the server as a subprocess:

```json
{
  "ovos-mcp-toolbox": {
    "transport": "stdio",
    "command": "uvx",
    "args": ["mcp-server-fetch"],
    "env": {"SERVER_API_KEY": "your-key"},
    "timeout": 60
  }
}
```

The `mcp` SDK does not give the server the whole environment of the agent. It passes a short list of variables, such as `HOME` and `PATH`, and adds the keys of `env`. Put each variable that the server needs in `env`.

## A server with a URL

For streamable HTTP, use `"transport": "http"`:

```json
{
  "ovos-mcp-toolbox": {
    "transport": "http",
    "url": "http://localhost:9686/mcp"
  }
}
```

For Server-Sent Events, use `"transport": "sse"`:

```json
{
  "ovos-mcp-toolbox": {
    "transport": "sse",
    "url": "http://localhost:8080/sse"
  }
}
```

The toolbox passes only the URL to these two transports. It has no setting for an HTTP header or a token.

## An OVOS server

The OVOS TTS, STT and translate servers serve MCP over streamable HTTP at `/mcp` when you start them with `--mcp`. For the [translate server](https://github.com/OpenVoiceOS/ovos-translate-server):

```bash
uv pip install --prerelease=allow "ovos-translate-server[mcp]" <translation-plugin-package>
ovos-translate-server --tx-engine <plugin-name> --mcp
```

The server listens on port `9686`. It offers two tools:

| Tool | Arguments |
|---|---|
| `translate` | `text`, `target_lang`, and the optional `source_lang` |
| `detect_language` | `text` |

## Settings

| Key | Default | Effect |
|---|---|---|
| `transport` | `"stdio"` | `"stdio"`, `"sse"` or `"http"` |
| `command` | `required` | `stdio`: the program that starts the server |
| `args` | `[]` | `stdio`: the arguments of `command` |
| `env` | `none` | `stdio`: more environment variables for the server |
| `url` | `required` | `sse` and `http`: the URL of the server |
| `timeout` | `30` | seconds for the connection and for each tool call |

`timeout` is a whole number of seconds. A tool call that takes longer fails.

## The tool list

The toolbox gives the model the description and the argument schema of each tool.
The [Tool calls](architecture.md) page says how it names the tools and checks the arguments.

The toolbox reads one page of the tool list. When a server splits its list into pages, the tools of the later pages do not load.

## Results

| Field | Value |
|---|---|
| `content` | the `text` blocks of the result, joined with a line break |
| `is_error` | the error flag of the MCP result |
| `raw` | each content block of the result, images and resources included |

The toolbox does not read the structured content of a result.

---
[← Prev](configuration.md) · [Home](index.md) · [Next →](utcp.md)
