# Security

## Supported versions

Version 0.1.x receives security fixes.

## Reporting a vulnerability

Use GitHub private vulnerability reporting: open the Security tab of [danishashko/cliniko-mcp](https://github.com/danishashko/cliniko-mcp/security) and choose "Report a vulnerability". Please do not open a public issue for a vulnerability.

## Scope

- The server is read-only by default. Writes, contact details and clinical notes each need their own switch.
- Patient contact details and notes are redacted from tool output unless the matching switch is on.
- Booking and cancelling need `confirm: true` on top of the writes switch.
- The API key goes only to the host its region selects. That rule lives in [cliniko-sdk](https://github.com/danishashko/cliniko-sdk/security), where reports about the client belong.
- Never put a real API key in an issue, a pull request or a test.
