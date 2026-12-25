# Load a toolbox
<!-- agent-hint
covers: where an agent loop and the persona server read the settings of a toolbox, and why a toolbox has no tools
source: pyproject.toml, ovos_tool_adapters/mcp.py, ovos_tool_adapters/utcp.py
generated: no
verify: python3 docs/check_examples.py
see: mcp.md, utcp.md
-->

A toolbox takes a dictionary of settings. This page says where each program reads that dictionary, and what to check when no tool appears.

## In an agentic loop

A loop from [ovos-agentic-loop](https://github.com/OpenVoiceOS/ovos-agentic-loop) builds the toolboxes that its `toolboxes` list names. It reads the settings of each toolbox from its own section, under the toolbox ID:

```json
{
  "name": "helper",
  "handlers": ["ovos-native-toolcall-loop"],
  "ovos-native-toolcall-loop": {
    "brain": "ovos-chat-openai-plugin",
    "ovos-chat-openai-plugin": {
      "api_url": "http://localhost:11434/v1"
    },
    "toolboxes": ["ovos-utcp-toolbox", "ovos-mcp-toolbox"],
    "ovos-utcp-toolbox": {
      "utcp_config": {
        "manual_call_templates": [
          {
            "name": "ovos_translate",
            "call_template_type": "http",
            "url": "http://localhost:9686/utcp",
            "http_method": "GET"
          }
        ]
      }
    },
    "ovos-mcp-toolbox": {
      "transport": "stdio",
      "command": "uvx",
      "args": ["mcp-server-fetch"]
    }
  }
}
```

A section at the top level of the persona does not reach the loop. The loop then gives the toolbox an empty config.

The toolbox ID is the key of the settings, so one loop has one MCP server. One `ovos-utcp-toolbox` can load several manuals.

When you list both toolboxes, put `ovos-utcp-toolbox` first. The loop asks each toolbox for a tool in list order. A toolbox that does not know a name reads its tool list again. For `ovos-mcp-toolbox` that opens another connection (see [Connection lifetime](architecture.md#connection-lifetime)).

## In the persona server

[ovos-persona-server](https://github.com/OpenVoiceOS/ovos-persona-server) builds each installed toolbox. It needs no `toolboxes` list. It reads the settings from the top level of its default persona:

```json
{
  "name": "translator",
  "handlers": ["ovos-chat-openai-plugin"],
  "ovos-chat-openai-plugin": {
    "api_url": "http://localhost:11434/v1"
  },
  "ovos-mcp-toolbox": {
    "transport": "http",
    "url": "http://localhost:9686/mcp"
  }
}
```

The server offers the tools to the model when a handler of the persona supports tool calls, as `ovos-chat-openai-plugin` does. An installed toolbox that has no section gets the whole persona as its config, and it loads no tools.

## Check that the toolboxes are installed

```bash
python -c "from ovos_plugin_manager.persona import find_toolbox_plugins; print(list(find_toolbox_plugins()))"
```

The list holds `ovos-mcp-toolbox` and `ovos-utcp-toolbox`.

## When a toolbox has no tools

A toolbox that cannot connect does not stop the agent. It has an empty tool list and writes one message to the log:

| Log message starts with | Level | Cause |
|---|---|---|
| `MCPToolBox: mcp package is required` | warning | the `mcp` extra is not installed |
| `MCPToolBox: failed to connect to MCP server` | warning | a missing key, an unknown transport, or no answer from the server |
| `UTCPToolBox: utcp package is required` | warning | the `utcp` extra is not installed |
| `UTCPToolBox: failed to connect to UTCP server` | warning | the client failed to load the manuals, or the load passed `timeout` |
| `UTCPToolBox: 'utcp_config` or `UTCPToolBox: manual_call_templates` | error | see [Config errors](utcp.md#config-errors) |

---
[Home](index.md) · [Next →](mcp.md)
