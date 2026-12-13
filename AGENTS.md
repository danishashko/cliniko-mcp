# AGENTS.md

Unofficial MCP server for the Cliniko API. Not affiliated with Cliniko.

## Related packages

- cliniko-sdk, the client this server is built on: [GitHub](https://github.com/danishashko/cliniko-sdk), [npm](https://www.npmjs.com/package/cliniko-sdk), [PyPI](https://pypi.org/project/cliniko-sdk/).
- cliniko-cli, the command line: [GitHub](https://github.com/danishashko/cliniko-cli), [npm](https://www.npmjs.com/package/cliniko-cli), [PyPI](https://pypi.org/project/cliniko-cli/).

This server never imports cliniko-cli. Shared helpers (`formatError`, `redact`, `slimPatient`, `slimAppointment`, `reasonCode`) come from cliniko-sdk.

## Layout

- `src/`, `test/`: TypeScript edition (npm `cliniko-mcp`, bin `cliniko-mcp`). Build output goes to `dist/`, and `npm run build` deletes `dist/` first.
- `python/`: Python edition (PyPI `cliniko-mcp`, script `cliniko-mcp`), same behaviour. Sources in `python/src/cliniko_mcp/`, tests in `python/tests/`.
- `server.json`: the MCP Registry entry, name `io.github.danishashko/cliniko-mcp`.
- `scripts/check-release.mjs`: versions, labelling, registry entry, tarball contents, SDK source, license copies, related-package links and test parity.
- `scripts/mcp-probe.mjs`: boots a server over stdio. `--compare` diffs both editions, `--init` prints the server info and instructions, `--call <tool>` runs one tool.

## Commands

TypeScript, from the repo root:

```
npm ci
npm test            # builds, then runs 6 offline tests
npm run typecheck
```

Python, from `python/`:

```
uv sync
uv run pytest -q    # 9 tests
uv run ruff check .
```

Release gates, from the repo root: `node scripts/check-release.mjs` and `node scripts/mcp-probe.mjs --compare`.

## Local SDK link and the --dev flag

Before cliniko-sdk 0.2.0 is on the registries, development links the sibling folder: `cliniko-sdk` is `file:../cliniko-kit` in `package.json`, and `python/pyproject.toml` has a `[tool.uv.sources]` path entry. `node scripts/check-release.mjs --dev` skips the registry check (C9) for that case. Never pass `--dev` in CI or at release. Before a release, switch to `^0.2.0` and `>=0.2,<0.3` from the registries and run the script without the flag.

## Parity rule

A change in one edition is owed to the other. Every TypeScript test title has a Python test with the same first docstring line. `check-release.mjs` and `mcp-probe.mjs --compare` fail when the editions drift. Both editions send the same `INSTRUCTIONS` text.

## Safety defaults that stay as they are

- The server is read-only by default. Write tools appear only with `CLINIKO_MCP_ALLOW_WRITES=true`, and booking and cancelling also need `confirm: true`.
- Contact details and clinical notes are redacted unless `CLINIKO_MCP_INCLUDE_CONTACT` or `CLINIKO_MCP_INCLUDE_CLINICAL` is `true`.
- There are no delete, archive, settings or user admin tools.
- A POST is never retried. A create may already have gone through.
- The API key is never sent to a host other than the account's own.
- Ids stay strings. Cliniko ids exceed JavaScript's safe integer range.
- Stdout carries JSON-RPC only. Logs go to stderr.
- The Python `tool()` wrapper keeps the `from` argument working (FastMCP passes it by alias). Its regression test stays.

## Secrets

Never commit `.env` or any file holding a real API key. Tests use mocked transports and need no credentials. Live checks read only, print tool names and sizes, and run from a developer machine.

## Docs voice

Plain sentences. No em or en dashes, no exclamation marks, no marketing words. Headings name the thing.
