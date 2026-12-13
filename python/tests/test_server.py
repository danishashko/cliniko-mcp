"""MCP server tests, the same cases as test/mcp.test.ts."""

from __future__ import annotations

import json
import re
from typing import Any

import pytest
from cliniko_sdk import Cliniko
from helpers import cliniko, list_env
from mcp.shared.memory import create_connected_server_and_client_session

from cliniko_mcp.server import build_server

PATIENT = {
    "id": "3",
    "first_name": "Ana",
    "last_name": "Lee",
    "email": "ana@example.test",
    "date_of_birth": "1990-05-01",
    "patient_phone_numbers": [{"number": "0400 000 000", "phone_type": "Mobile"}],
    "address_1": "1 Main St",
    "medicare": "1234",
    "notes": "Knee pain since March",
    "occupation": "Teacher",
}

BOOK_ARGS = {
    "business_id": "1",
    "practitioner_id": "2",
    "appointment_type_id": "3",
    "patient_id": "4",
    "starts_at": "2099-01-02T10:00:00Z",
    "confirm": True,
}


async def call(c: Cliniko, env: dict[str, str], name: str, arguments: dict[str, Any]) -> Any:
    async with create_connected_server_and_client_session(build_server(env, c)._mcp_server) as session:
        return await session.call_tool(name, arguments)


async def tool_names(env: dict[str, str]) -> list[str]:
    c, _, _ = cliniko([])
    async with create_connected_server_and_client_session(build_server(env, c)._mcp_server) as session:
        return [t.name for t in (await session.list_tools()).tools]


def text_of(result: Any) -> str:
    return result.content[0].text


@pytest.mark.anyio
async def test_mcp_is_read_only_and_clinical_tools_are_off() -> None:
    """MCP is read-only, and clinical tools are off, unless the clinic turns them on"""
    base = await tool_names({})
    assert len(base) == 16
    assert not any(
        word in n for n in base for word in ("book", "cancel_appointment", "memo", "arrived", "treatment", "alert")
    )
    assert not any(word in n for n in base for word in ("delete", "archive"))
    writes = await tool_names({"CLINIKO_MCP_ALLOW_WRITES": "true"})
    assert sorted(n for n in writes if n not in base) == [
        "add_memo",
        "book_appointment",
        "cancel_appointment",
        "mark_arrived",
    ]
    clinical = await tool_names({"CLINIKO_MCP_INCLUDE_CLINICAL": "true"})
    assert sorted(n for n in clinical if n not in base) == ["list_medical_alerts", "list_treatment_notes"]
    assert len(clinical) == 18
    assert len(writes) == 20


@pytest.mark.anyio
async def test_mcp_hides_contact_details_and_clinical_notes() -> None:
    """MCP hides contact details and clinical notes by default"""
    c, _, _ = cliniko([{"body": PATIENT}, {"body": PATIENT}])
    plain = json.loads(text_of(await call(c, {}, "get_patient", {"patient_id": "3"})))
    assert sorted(plain) == ["first_name", "id", "last_name", "occupation"]
    full = json.loads(
        text_of(await call(c, {"CLINIKO_MCP_INCLUDE_CONTACT": "true"}, "get_patient", {"patient_id": "3"}))
    )
    assert full["email"] == "ana@example.test"
    assert "notes" not in full


@pytest.mark.anyio
async def test_mcp_will_not_book_a_time_cliniko_does_not_offer() -> None:
    """MCP will not book a time that Cliniko does not offer"""
    offered = {"body": list_env("available_times", [{"appointment_start": "2099-01-02T09:00:00Z"}])}
    c, calls, _ = cliniko([{"body": {"id": "1", "time_zone_identifier": "UTC"}}, offered, offered, offered])
    r = await call(c, {"CLINIKO_MCP_ALLOW_WRITES": "true"}, "book_appointment", BOOK_ARGS)
    assert r.isError is True
    assert "not open" in text_of(r)
    assert all(x.method == "GET" for x in calls)


@pytest.mark.anyio
async def test_mcp_books_an_offered_time_and_reports_any_clash() -> None:
    """MCP books an offered time and reports any clash"""
    c, calls, _ = cliniko(
        [
            {"body": {"id": "1", "time_zone_identifier": "UTC"}},
            {"body": list_env("available_times", [{"appointment_start": "2099-01-02T09:00:00Z"}])},
            {"body": {"id": "50", "starts_at": "2099-01-02T09:00:00Z", "patient_name": "Ana Lee"}},
            {"body": {"conflicts": {"exist": False}}},
        ]
    )
    args = {**BOOK_ARGS, "starts_at": "2099-01-02T09:00:00.000Z"}
    r = json.loads(text_of(await call(c, {"CLINIKO_MCP_ALLOW_WRITES": "true"}, "book_appointment", args)))
    assert r["booked"]["id"] == "50"
    assert r["conflicts"] is False
    post = next(x for x in calls if x.method == "POST")
    assert post.body == {
        "business_id": "1",
        "practitioner_id": "2",
        "appointment_type_id": "3",
        "patient_id": "4",
        "starts_at": "2099-01-02T09:00:00Z",
    }


@pytest.mark.anyio
async def test_mcp_write_tools_refuse_without_confirm() -> None:
    """MCP write tools refuse to run without confirm: true"""
    c, calls, _ = cliniko([])
    r = await call(
        c, {"CLINIKO_MCP_ALLOW_WRITES": "true"}, "cancel_appointment", {"appointment_id": "6", "reason": "sick"}
    )
    assert r.isError is True
    assert len(calls) == 0


@pytest.mark.anyio
async def test_the_server_says_it_is_unofficial_and_not_affiliated_with_cliniko() -> None:
    """the server says it is unofficial and not affiliated with Cliniko"""
    c, _, _ = cliniko([])
    text = build_server({}, c).instructions or ""
    assert re.search(r"\bunofficial\b", text, re.I)
    assert re.search(r"\bnot affiliated with (or endorsed by )?Cliniko\b", text, re.I)


@pytest.mark.anyio
async def test_tool_schemas_match_the_typescript_server() -> None:
    """Tool annotations, required lists and the from argument match src/mcp.ts"""
    c, _, _ = cliniko([])
    env = {"CLINIKO_MCP_ALLOW_WRITES": "true", "CLINIKO_MCP_INCLUDE_CLINICAL": "true"}
    async with create_connected_server_and_client_session(build_server(env, c)._mcp_server) as session:
        tools = {t.name: t for t in (await session.list_tools()).tools}
    assert tools["list_appointments"].inputSchema["required"] == ["from", "to"]
    assert "from" in tools["available_times"].inputSchema["properties"]
    assert tools["available_times"].inputSchema["required"] == ["business_id", "practitioner_id", "appointment_type_id"]
    assert (
        tools["book_appointment"].inputSchema["required"][-1] == "confirm"
        or "confirm" in tools["book_appointment"].inputSchema["required"]
    )
    assert tools["whoami"].annotations.readOnlyHint is True
    assert tools["cancel_appointment"].annotations.destructiveHint is True
    assert tools["book_appointment"].annotations.readOnlyHint is False
    assert tools["whoami"].outputSchema is None


@pytest.mark.anyio
async def test_a_tool_error_comes_back_as_is_error() -> None:
    """An API error is returned to the agent as an error result with the request named"""
    c, _, _ = cliniko([{"status": 404, "body": {"message": "gone"}}])
    r = await call(c, {}, "get_patient", {"patient_id": "3"})
    assert r.isError is True
    assert "GET" in text_of(r)
    assert "gone" in text_of(r)


@pytest.mark.anyio
async def test_from_argument_reaches_the_tools() -> None:
    """The wire argument "from" reaches list_appointments, available_times and first_available"""
    times = {"body": list_env("available_times", [{"appointment_start": "2099-01-02T09:00:00Z"}])}
    c, calls, _ = cliniko([{"body": {"id": "1", "time_zone_identifier": "UTC"}}, times])
    ids = {"business_id": "1", "practitioner_id": "2", "appointment_type_id": "3"}
    args = {**ids, "from": "2099-01-01", "to": "2099-01-03"}
    r = await call(c, {}, "available_times", args)
    assert r.isError is not True, text_of(r)
    assert json.loads(text_of(r)) == ["2099-01-02T09:00:00Z"]
    assert "from=2099-01-01" in calls[-1].url

    c, calls, _ = cliniko([{"body": list_env("individual_appointments", [])}])
    r = await call(c, {}, "list_appointments", {"from": "2099-01-01", "to": "2099-01-03"})
    assert r.isError is not True, text_of(r)
    assert "2099-01-01" in calls[-1].url

    c, _, _ = cliniko([{"body": {"id": "1", "time_zone_identifier": "UTC"}}, {"body": list_env("practitioners", [])}])
    r = await call(c, {}, "first_available", {"business_id": "1", "appointment_type_id": "3", "from": "2099-01-01"})
    assert r.isError is not True, text_of(r)
