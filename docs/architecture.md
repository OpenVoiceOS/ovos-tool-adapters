# Tool calls
<!-- agent-hint
covers: tool names, argument checks, the result model and the connection lifetime of both toolboxes
source: ovos_tool_adapters/_schema.py, ovos_tool_adapters/_async_runner.py, ovos_tool_adapters/mcp.py, ovos_tool_adapters/utcp.py
generated: no
verify: python3 docs/check_examples.py
see: mcp.md, utcp.md
-->

Both toolboxes treat a remote tool in the same way. This page says what the model sees, what the toolbox sends and when it connects.

## Tool names

A function-calling provider accepts only letters, digits, `_` and `-` in a tool name. The toolbox replaces each other character with `_`, and cuts a name to 64 characters. The toolbox makes the call under the original name.

Two tools can then get the same name. The toolbox keeps the one whose original name sorts first, and writes an error that names both.

## Argument checks

The model gets the argument schema as the server declares it. Before a call, the toolbox checks:

- the required fields,
- the types,
- the `enum` values, when each value in the list is a string, a number or a boolean,
- nested objects and arrays,
- `anyOf`, `oneOf` and local `$ref` references.

It does not check other JSON Schema keywords, such as `minimum` or `pattern`.

The toolbox drops an argument that the schema does not list at the top level. This also applies to a tool whose schema allows more arguments. A nested object with listed properties keeps the extra keys. It refuses them when its schema sets `additionalProperties: false`.

The toolbox does not send an argument that the caller leaves out, so the server applies its default. It sends a `null` only where the schema of the field allows `null`.

A nested object with a property name such as `_id` goes to the server as a plain object, with no check of its fields. When the toolbox cannot build the schema of a tool, it skips that tool, writes an error and loads the others.

## Results

Each call returns an `AdapterToolOutput`:

| Field | Type | Default | Holds |
|---|---|---|---|
| `content` | `str` | `""` | the text of the answer |
| `is_error` | `bool` | `False` | `True` when the server reports an error |
| `raw` | `List[Dict[str, Any]]` | `[]` | the parts of the answer |

See the [MCP results](mcp.md#results) and the [UTCP results](utcp.md#results) for the values.

## Connection lifetime

Each toolbox runs an asyncio event loop in its own thread. The MCP session and the UTCP client live on that loop between calls. So an MCP call uses the open session, and a UTCP call does not load the manuals again. For an HTTP tool, the UTCP client opens a session for each call.

A toolbox reads the tool list when a program builds it. It reads the list again when a caller asks for a name that is not in the list, or calls `refresh_tools()`. A tool discovery request on the bus calls `refresh_tools()`.

- `ovos-mcp-toolbox` opens another connection each time it reads the list again. It does not close the earlier connection at that time. With `stdio`, that starts one more server process.
- `ovos-utcp-toolbox` loads the manuals on a second client, then closes the earlier client. A tool call during that time uses the earlier client.

Call `close()` when you are done with a toolbox.

## From Python

Both classes take the same arguments:

```python
MCPToolBox(config=None, bus=None, toolbox_id="ovos-mcp-toolbox")
UTCPToolBox(config=None, bus=None, toolbox_id="ovos-utcp-toolbox")
```

Import them from `ovos_tool_adapters.mcp` and `ovos_tool_adapters.utcp`. Give each instance its own `toolbox_id` to use several servers at the same time. The other members, such as `call_tool`, `tool_json_list` and `bind`, come from the `ToolBox` class of `ovos-plugin-manager`.

---
[← Prev](utcp.md) · [Home](index.md)
