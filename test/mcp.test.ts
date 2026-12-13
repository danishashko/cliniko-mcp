import { test } from "node:test";
import assert from "node:assert/strict";
import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { InMemoryTransport } from "@modelcontextprotocol/sdk/inMemory.js";
import type { Cliniko } from "cliniko-sdk";
import { buildServer } from "../src/mcp.js";
import { cliniko, list } from "./helpers.js";

async function connect(c: Cliniko, env: Record<string, string | undefined> = {}) {
  const server = buildServer(env, c);
  const [a, b] = InMemoryTransport.createLinkedPair();
  const client = new Client({ name: "test", version: "1" });
  await Promise.all([server.connect(a), client.connect(b)]);
  return client;
}

const textOf = (r: unknown) => (r as { content: { text: string }[] }).content[0]!.text;

const PATIENT = {
  id: "3",
  first_name: "Ana",
  last_name: "Lee",
  email: "ana@example.test",
  date_of_birth: "1990-05-01",
  patient_phone_numbers: [{ number: "0400 000 000", phone_type: "Mobile" }],
  address_1: "1 Main St",
  medicare: "1234",
  notes: "Knee pain since March",
  occupation: "Teacher",
};

test("MCP is read-only, and clinical tools are off, unless the clinic turns them on", async () => {
  const names = async (env: Record<string, string>) => (await (await connect(cliniko([]).c, env)).listTools()).tools.map((t) => t.name);
  const base = await names({});
  assert.equal(base.length, 16);
  assert.ok(!base.some((n) => /book|cancel_appointment|memo|arrived|treatment|alert|delete|archive/.test(n)));
  const writes = await names({ CLINIKO_MCP_ALLOW_WRITES: "true" });
  assert.deepEqual(writes.filter((n) => !base.includes(n)).sort(), ["add_memo", "book_appointment", "cancel_appointment", "mark_arrived"]);
  const clinical = await names({ CLINIKO_MCP_INCLUDE_CLINICAL: "true" });
  assert.deepEqual(clinical.filter((n) => !base.includes(n)).sort(), ["list_medical_alerts", "list_treatment_notes"]);
});

test("MCP hides contact details and clinical notes by default", async () => {
  const { c } = cliniko([{ body: PATIENT }, { body: PATIENT }]);
  const plain = JSON.parse(textOf(await (await connect(c)).callTool({ name: "get_patient", arguments: { patient_id: "3" } })));
  assert.deepEqual(Object.keys(plain).sort(), ["first_name", "id", "last_name", "occupation"]);
  const full = JSON.parse(
    textOf(await (await connect(c, { CLINIKO_MCP_INCLUDE_CONTACT: "true" })).callTool({ name: "get_patient", arguments: { patient_id: "3" } })),
  );
  assert.equal(full.email, "ana@example.test");
  assert.equal(full.notes, undefined);
});

test("MCP will not book a time that Cliniko does not offer", async () => {
  const { c, calls } = cliniko([{ body: { id: "1", time_zone_identifier: "UTC" } }, ...[1, 2, 3].map(() => ({ body: list("available_times", [{ appointment_start: "2099-01-02T09:00:00Z" }]) }))]);
  const client = await connect(c, { CLINIKO_MCP_ALLOW_WRITES: "true" });
  const r = await client.callTool({
    name: "book_appointment",
    arguments: { business_id: "1", practitioner_id: "2", appointment_type_id: "3", patient_id: "4", starts_at: "2099-01-02T10:00:00Z", confirm: true },
  });
  assert.equal(r.isError, true);
  assert.match(textOf(r), /not open/);
  assert.ok(calls.every((x) => x.method === "GET"));
});

test("MCP books an offered time and reports any clash", async () => {
  const { c, calls } = cliniko([
    { body: { id: "1", time_zone_identifier: "UTC" } },
    { body: list("available_times", [{ appointment_start: "2099-01-02T09:00:00Z" }]) },
    { body: { id: "50", starts_at: "2099-01-02T09:00:00Z", patient_name: "Ana Lee" } },
    { body: { conflicts: { exist: false } } },
  ]);
  const client = await connect(c, { CLINIKO_MCP_ALLOW_WRITES: "true" });
  const r = JSON.parse(
    textOf(await client.callTool({
      name: "book_appointment",
      arguments: { business_id: "1", practitioner_id: "2", appointment_type_id: "3", patient_id: "4", starts_at: "2099-01-02T09:00:00.000Z", confirm: true },
    })),
  );
  assert.equal(r.booked.id, "50");
  assert.equal(r.conflicts, false);
  const post = calls.find((x) => x.method === "POST")!;
  assert.deepEqual(post.body, { business_id: "1", practitioner_id: "2", appointment_type_id: "3", patient_id: "4", starts_at: "2099-01-02T09:00:00Z" });
});

test("MCP write tools refuse to run without confirm: true", async () => {
  const { c, calls } = cliniko([]);
  const client = await connect(c, { CLINIKO_MCP_ALLOW_WRITES: "true" });
  const r = await client.callTool({ name: "cancel_appointment", arguments: { appointment_id: "6", reason: "sick" } });
  assert.equal(r.isError, true);
  assert.equal(calls.length, 0);
});

test("the server says it is unofficial and not affiliated with Cliniko", async () => {
  const client = await connect(cliniko([]).c);
  const text = client.getInstructions() ?? "";
  assert.match(text, /\bunofficial\b/i);
  assert.match(text, /\bnot affiliated with (or endorsed by )?Cliniko\b/i);
});
