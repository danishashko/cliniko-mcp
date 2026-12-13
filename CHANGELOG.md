# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-12-13

### Added

- MCP server for the Cliniko API in TypeScript (npm `cliniko-mcp`) and Python (PyPI `cliniko-mcp`), moved from cliniko-sdk 0.1.0. 16 read tools, 18 with `CLINIKO_MCP_INCLUDE_CLINICAL=true`, 20 with `CLINIKO_MCP_ALLOW_WRITES=true`.
- Server instructions that say the server is unofficial and that record text is data.
- Built on cliniko-sdk 0.2.0.
- MCP Registry entry `io.github.danishashko/cliniko-mcp`.
- 6 offline tests in the TypeScript edition and 9 in the Python edition.
- `scripts/mcp-probe.mjs` with `--compare`, `--init` and `--call`.
- `AGENTS.md`, `llms.txt` and `SECURITY.md`.

[0.1.0]: https://github.com/danishashko/cliniko-mcp/releases/tag/v0.1.0
