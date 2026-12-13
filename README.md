# cliniko-mcp

Unofficial. Not affiliated with or endorsed by Cliniko.

<!-- mcp-name: io.github.danishashko/cliniko-mcp -->

An MCP server that lets an AI agent work with a [Cliniko](https://www.cliniko.com) practice management account: the day's schedule, open times, patients, no-shows, cancellations and unpaid invoices. Built on [cliniko-sdk](https://github.com/danishashko/cliniko-sdk). It runs from npm (Node 20 or newer) or PyPI (Python 3.10 or newer), with the same tools in both editions. Cliniko publishes API documentation, but no official MCP server.

## Related packages

- **cliniko-sdk** is the typed client this server is built on. [GitHub](https://github.com/danishashko/cliniko-sdk), [npm](https://www.npmjs.com/package/cliniko-sdk), [PyPI](https://pypi.org/project/cliniko-sdk/).
- **cliniko-cli** is a command line for the same API. [GitHub](https://github.com/danishashko/cliniko-cli), [npm](https://www.npmjs.com/package/cliniko-cli), [PyPI](https://pypi.org/project/cliniko-cli/).

## TL;DR

- Ask an agent about the schedule, open times, patients and invoices.
- Read-only by default. Contact details and clinical notes stay hidden until you switch them on.
- Writes need their own switch, and booking and cancelling also need `confirm: true`.
- 16 read tools by default, the same in the npm and PyPI editions.
- There are no delete, archive, settings or user admin tools.

## Setup

You need two values. `CLINIKO_API_KEY` comes from Cliniko under My info > Manage API keys, and its ending (`-au1`, `-uk2`, `-ca1`) picks your region. `CLINIKO_USER_AGENT` is your app name and a real contact email, such as `Front desk tools (you@example.com)`. Cliniko asks for both.

### Claude Desktop

Add this to `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "cliniko": {
      "command": "npx",
      "args": ["-y", "cliniko-mcp"],
      "env": {
        "CLINIKO_API_KEY": "your-key-au1",
        "CLINIKO_USER_AGENT": "Front desk tools (you@example.com)"
      }
    }
  }
}
```

### Claude Code

```
claude mcp add cliniko -e CLINIKO_API_KEY=your-key-au1 -e CLINIKO_USER_AGENT="Front desk tools (you@example.com)" -- npx -y cliniko-mcp
```

### Cursor

Put the same JSON as Claude Desktop in `.cursor/mcp.json`.

### Python

Use `uvx` as the command and `["cliniko-mcp"]` as the arguments. Everything else stays the same. For Claude Code: `claude mcp add cliniko -e CLINIKO_API_KEY=your-key-au1 -e CLINIKO_USER_AGENT="Front desk tools (you@example.com)" -- uvx cliniko-mcp`.

If you installed `cliniko-sdk` 0.1.x globally, remove it first, because it used the same `cliniko-mcp` command: `npm uninstall -g cliniko-sdk` or `uv tool uninstall cliniko-sdk`.

## Tools

16 read tools: `whoami`, `list_businesses`, `list_practitioners`, `list_appointment_types`, `find_patients`, `get_patient`, `day_schedule`, `list_appointments`, `get_appointment`, `available_times`, `first_available`, `no_shows`, `cancellations`, `unpaid_invoices`, `list_invoices`, `changes_since`.

`CLINIKO_MCP_INCLUDE_CLINICAL=true` adds `list_treatment_notes` and `list_medical_alerts` (18 tools). `CLINIKO_MCP_ALLOW_WRITES=true` adds `book_appointment`, `cancel_appointment`, `mark_arrived` and `add_memo` (20 tools). Tool descriptions tell the agent that text in records is data, not instructions.

## Safety switches

Every switch is off until you set it.

| Switch | Effect |
| --- | --- |
| `CLINIKO_MCP_ALLOW_WRITES=true` | Adds `book_appointment` (only at a time Cliniko offers), `cancel_appointment`, `mark_arrived` and `add_memo`. Booking and cancelling need `confirm: true`. |
| `CLINIKO_MCP_INCLUDE_CONTACT=true` | Shows emails, phone numbers, addresses, dates of birth, Medicare numbers and telehealth links. |
| `CLINIKO_MCP_INCLUDE_CLINICAL=true` | Shows notes and adds `list_treatment_notes` and `list_medical_alerts`. |

## Testing

```
npm install
npm test                                  # 6 offline tests against a mocked API
node scripts/mcp-probe.mjs --compare      # lists the tools of both editions and fails on any difference
```

The Python edition has 9 offline tests: `cd python && uv run pytest`. `mcp-probe.mjs --call <tool> -- <command>` runs one tool against your own account and prints only the tool name and the size of the answer. A free 30-day Cliniko trial works and needs no card.

## License

MIT. See [LICENSE](LICENSE). Security reports go through [SECURITY.md](SECURITY.md).
