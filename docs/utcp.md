# UTCP manuals
<!-- agent-hint
covers: the settings, manual entries, tool names, config errors and results of UTCPToolBox
source: ovos_tool_adapters/utcp.py, ovos_tool_adapters/_schema.py, test/test_utcp_live.py
generated: no
verify: python3 docs/check_examples.py
see: configuration.md, architecture.md
-->

A UTCP manual is a JSON document that lists tools and says how to call each one.
The `ovos-utcp-toolbox` plugin loads the manuals that you name, and the UTCP client calls each tool directly.

The toolbox uses the UTCP 1.x client. The `utcp` extra installs the client (`utcp`) and its HTTP plugin (`utcp-http`):

```bash
uv pip install --prerelease=allow "ovos-tool-adapters[utcp]"
```

## Load a manual

The OVOS TTS, STT and translate servers serve a UTCP manual at `GET /utcp`. This section loads the manual of a local [ovos-translate-server](https://github.com/OpenVoiceOS/ovos-translate-server):

```json
{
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
    },
    "timeout": 30
  }
}
```

The manual of that server describes these tools:

| Tool in the manual | Arguments |
|---|---|
| `ovos_translate.translate` | `tgt_lang`, `utterance` |
| `ovos_translate.translate_with_source` | `src_lang`, `tgt_lang`, `utterance` |
| `ovos_translate.detect_language` | `utterance` |
| `ovos_translate.classify_language` | `utterance` |
| `ovos_translate.supported_languages` | none |

Add one entry to `manual_call_templates` for each manual.

## Settings

| Key | Default | Effect |
|---|---|---|
| `utcp_config` | `{}` | the UTCP client config, with one `manual_call_templates` entry for each manual |
| `timeout` | `30` | seconds to load all manuals, and for each tool call |

The toolbox registers each entry of `manual_call_templates`. It gives the other keys of `utcp_config` to `UtcpClientConfig` of the UTCP client. With no manual, the toolbox has no tools.

The keys of a manual entry:

| Key | Value |
|---|---|
| `name` | the name of the manual |
| `call_template_type` | `"http"` for a manual that a server gives over HTTP |
| `url` | the URL of the manual |
| `http_method` | `"GET"` |

The `utcp-http` package also handles the types `sse` and `streamable_http`. Other types need their own UTCP plugin package. For example, `cli` needs `utcp-cli`.

## Tool names

The name that the UTCP client gives a tool starts with the manual name and a dot. In the manual name, the client replaces each character that is not a letter, a digit or `_` with `_`. A function-calling provider refuses a dot, so the model sees `_` in its place: `ovos_translate.translate` becomes `ovos_translate_translate`. The toolbox still calls the UTCP client with the UTCP name, and the client makes the call that the manual describes for that tool. See [Tool names](architecture.md#tool-names) for the full rule.

## Config errors

The toolbox checks the shape of `utcp_config` before it connects. When the check fails, it writes one error to the log and loads no tools:

| Config | The error says |
|---|---|
| `utcp_config` is not an object | `'utcp_config' must be an object` |
| a `tool_providers` or `providers` key | `'utcp_config.tool_providers' is not a UTCP 1.x key` |
| `manual_call_templates` is not a list, or an entry is not an object | which value has the wrong type |
| an entry with no `call_template_type`, or an `http` entry with no `url` | `is missing the required key` |

To convert a `tool_providers` or `providers` entry, rename `provider_type` to `call_template_type`. Keep `name` and `url`, and add `"http_method": "GET"`.

Two failures affect one manual only. The toolbox writes an error that names the manual, and the other manuals load:

| Failure | Example error |
|---|---|
| the client refuses the entry | `manual_call_templates[0] ('bad-method') skipped: http_method: Input should be 'GET', 'POST', 'PUT', 'DELETE' or 'PATCH'.` |
| the client cannot load the manual, for example on a 401 answer | `manual 'locked' loaded no tools:` and the reason |

When the client raises an error for the registration as a whole, no manual loads. A `${VAR}` variable that is not set is one such case. The warning then holds the error text of the client.

The client reads a variable under the manual name, `_` and the variable name. It takes the manual name as [Tool names](#tool-names) describes it, and it doubles each `_` in that name. So `${API_KEY}` in the manual `my_api` reads `my__api_API_KEY`.

## Results

| Answer of the tool | `content` | `is_error` |
|---|---|---|
| a text | the text | `false` |
| an object | its `text` value, else its `content` value, else the whole object as text. It skips a value that is empty, `0`, `false` or `null`. | its `is_error` value |
| any other value | the value as text | `false` |

`raw` holds one entry with the answer. The call fails when the value that the toolbox takes from `text` or `content` is not a text.

---
[← Prev](mcp.md) · [Home](index.md) · [Next →](architecture.md)
