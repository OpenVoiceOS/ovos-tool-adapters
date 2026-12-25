# ovos-tool-adapters
<!-- agent-hint
covers: two ToolBox plugins that give an OVOS agent the tools of an MCP server or of UTCP manuals, how to install and configure them
source: pyproject.toml, ovos_tool_adapters/mcp.py, ovos_tool_adapters/utcp.py
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

[![PyPI](https://img.shields.io/pypi/v/ovos-tool-adapters)](https://pypi.org/project/ovos-tool-adapters/)
[![License](https://img.shields.io/badge/license-Apache%202.0-blue)](LICENSE)
[![Tests](https://github.com/OpenVoiceOS/ovos-tool-adapters/actions/workflows/build-tests.yml/badge.svg)](https://github.com/OpenVoiceOS/ovos-tool-adapters/actions/workflows/build-tests.yml)

This package gives an [OpenVoiceOS](https://github.com/OpenVoiceOS) agent the tools of another server. It holds two `ToolBox` plugins:

| Toolbox ID | Class | Connects to |
|---|---|---|
| `ovos-mcp-toolbox` | `MCPToolBox` | a server that speaks MCP (Model Context Protocol) |
| `ovos-utcp-toolbox` | `UTCPToolBox` | the tools that UTCP (Universal Tool Calling Protocol) manuals describe |

## Install

Install the extra for the protocol that you use:

```bash
uv pip install --prerelease=allow "ovos-tool-adapters[mcp]"
uv pip install --prerelease=allow "ovos-tool-adapters[utcp]"
```

The features on these pages are in prereleases, and the package needs a prerelease of `ovos-plugin-manager`. So the command needs `--prerelease=allow`.

Run the command in the environment that runs the agent, then restart the agent. You need an MCP server or a UTCP manual to connect to.

## Configuration

A persona names the toolbox and holds its settings. This persona uses the agentic loop from [ovos-agentic-loop](https://github.com/OpenVoiceOS/ovos-agentic-loop) and a language model from [ovos-openai-plugin](https://github.com/OpenVoiceOS/ovos-openai-plugin):

```json
{
  "name": "translator",
  "handlers": ["ovos-native-toolcall-loop"],
  "ovos-native-toolcall-loop": {
    "brain": "ovos-chat-openai-plugin",
    "ovos-chat-openai-plugin": {
      "api_url": "http://localhost:11434/v1"
    },
    "toolboxes": ["ovos-mcp-toolbox"],
    "ovos-mcp-toolbox": {
      "transport": "http",
      "url": "http://localhost:9686/mcp",
      "timeout": 30
    }
  }
}
```

The toolbox settings go inside the section of the loop, beside `toolboxes`. Add `model` and `key` to the section of the language model when your server needs them. Serve the persona with [ovos-persona-server](https://github.com/OpenVoiceOS/ovos-persona-server):

```bash
uv pip install --prerelease=allow ovos-persona-server ovos-agentic-loop ovos-openai-plugin
ovos-persona-server --persona translator.json
```

Keys of `ovos-mcp-toolbox`:

| Key | Default | Effect |
|---|---|---|
| `transport` | `"stdio"` | `"stdio"`, `"sse"` or `"http"` |
| `command` | `required` | `stdio`: the program that starts the server |
| `args` | `[]` | `stdio`: the arguments of `command` |
| `env` | `none` | `stdio`: more environment variables for the server |
| `url` | `required` | `sse` and `http`: the URL of the server |
| `timeout` | `30` | seconds for the connection and for each tool call |

Keys of `ovos-utcp-toolbox`:

| Key | Default | Effect |
|---|---|---|
| `utcp_config` | `{}` | the UTCP client config, with one `manual_call_templates` entry for each manual |
| `timeout` | `30` | seconds to load all manuals, and for each tool call |

## Example

Use a toolbox from Python. This example needs an [ovos-translate-server](https://github.com/OpenVoiceOS/ovos-translate-server) with `--mcp` on port `9686` (see [MCP servers](docs/mcp.md#an-ovos-server)):

```python
from ovos_tool_adapters.mcp import MCPToolBox

toolbox = MCPToolBox(config={"transport": "http", "url": "http://localhost:9686/mcp"})
print(sorted(toolbox.tools))
result = toolbox.call_tool("translate", {"text": "good morning", "source_lang": "en", "target_lang": "pt"})
print(result.is_error, result.content)
toolbox.close()
```

That server offers the tools `translate` and `detect_language`.

## Documentation

| Page | What you get there |
|---|---|
| [Load a toolbox](docs/configuration.md) | where the settings go, and what to check when no tool appears |
| [MCP servers](docs/mcp.md) | each transport, the environment of a server, the results |
| [UTCP manuals](docs/utcp.md) | manual entries, tool names, config errors |
| [Tool calls](docs/architecture.md) | tool names, argument checks, results and the connection lifetime |
| [OpenVoiceOS technical manual](https://openvoiceos.github.io/beta-technical-manual/ai-agent-persona-uses-tools/) | give a persona MCP and UTCP tools, step by step |

## Credits

Developed by [TigreGótico](https://tigregotico.pt) for
[OpenVoiceOS](https://openvoiceos.org).

[![NGI0 Commons Fund](./ngi.png)](https://nlnet.nl/project/OpenVoiceOS)

This project was funded through the [NGI0 Commons Fund](https://nlnet.nl/commonsfund),
a fund established by [NLnet](https://nlnet.nl) with financial support from the
European Commission's [Next Generation Internet](https://ngi.eu) programme, under
the aegis of [DG Communications Networks, Content and Technology](https://commission.europa.eu/about-european-commission/departments-and-executive-agencies/communications-networks-content-and-technology_en)
under grant agreement No [101135429](https://cordis.europa.eu/project/id/101135429).

## License

Apache 2.0. See [LICENSE](LICENSE).
