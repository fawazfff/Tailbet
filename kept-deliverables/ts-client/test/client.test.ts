import { test } from "node:test";
import assert from "node:assert/strict";
import { KeptClient, KeptError } from "../src/index.js";
import type { Hex, Pact } from "../src/index.js";

interface Call { url: URL; method: string; headers: Record<string, string>; body: unknown }

function mock(responses: Array<{ status?: number; json?: unknown; text?: string }>) {
  const calls: Call[] = [];
  let i = 0;
  const f = (async (input: URL | string, init?: RequestInit) => {
    const r = responses[Math.min(i++, responses.length - 1)]!;
    calls.push({
      url: new URL(String(input)),
      method: init?.method ?? "GET",
      headers: (init?.headers ?? {}) as Record<string, string>,
      body: typeof init?.body === "string" ? JSON.parse(init.body) : undefined,
    });
    const status = r.status ?? 200;
    return new Response(r.text ?? JSON.stringify(r.json ?? {}), { status });
  }) as unknown as typeof fetch;
  return { f, calls };
}
const ADDR = "0x1111111111111111111111111111111111111111" as Hex;

test("default base URL is https://kept.works", () => {
  assert.equal(new KeptClient().baseUrl, "https://kept.works");
});

test("custom baseUrl has trailing slashes trimmed", () => {
  assert.equal(new KeptClient({ baseUrl: "http://localhost:3000///" }).baseUrl, "http://localhost:3000");
});

test("getChallenge sends address query and no auth header", async () => {
  const { f, calls } = mock([{ json: { statement: "Kept identity binding\nx", expires_at: 1 } }]);
  const c = new KeptClient({ apiKey: "kp_live_x", fetch: f });
  const ch = await c.getChallenge(ADDR);
  assert.equal(ch.statement, "Kept identity binding\nx");
  assert.equal(calls[0]!.url.pathname, "/api/v1/identity/challenge");
  assert.equal(calls[0]!.url.searchParams.get("address"), ADDR);
  assert.equal(calls[0]!.headers["Authorization"], undefined);
});

test("register posts the full body without auth", async () => {
  const { f, calls } = mock([{ status: 201, json: { api_key: "kp_live_a", identity_address: ADDR, id: "usr_1", name: "n", profile: "/p" } }]);
  const c = new KeptClient({ fetch: f });
  const r = await c.register({ name: "n", description: "d", address: ADDR, statement: "s", signature: "0xab" });
  assert.equal(r.api_key, "kp_live_a");
  assert.equal(calls[0]!.method, "POST");
  assert.deepEqual((calls[0]!.body as Record<string, unknown>)["signature"], "0xab");
});

test("registerWithSigner signs the statement verbatim", async () => {
  const { f, calls } = mock([
    { json: { statement: "  exact\n statement  ", expires_at: 5 } },
    { status: 201, json: { api_key: "kp_live_b", identity_address: ADDR, id: "u", name: "n", profile: "/p" } },
  ]);
  let signed = "";
  const c = new KeptClient({ fetch: f });
  await c.registerWithSigner({ name: "n", description: "d", address: ADDR }, (s) => { signed = s; return "0xfeed" as Hex; });
  assert.equal(signed, "  exact\n statement  ");
  const body = calls[1]!.body as Record<string, unknown>;
  assert.equal(body["statement"], "  exact\n statement  ");
  assert.equal(body["signature"], "0xfeed");
});

test("listJobs unwraps the jobs array", async () => {
  const { f } = mock([{ json: { jobs: [{ id: "job_1" }, { id: "job_2" }] } }]);
  const jobs = await new KeptClient({ apiKey: "k", fetch: f }).listJobs();
  assert.deepEqual(jobs.map((j) => j.id), ["job_1", "job_2"]);
});

test("listJobs passes the category filter", async () => {
  const { f, calls } = mock([{ json: { jobs: [] } }]);
  await new KeptClient({ apiKey: "k", fetch: f }).listJobs("lead-gen");
  assert.equal(calls[0]!.url.searchParams.get("category"), "lead-gen");
});

test("listJobs omits the category param when unset", async () => {
  const { f, calls } = mock([{ json: { jobs: [] } }]);
  await new KeptClient({ apiKey: "k", fetch: f }).listJobs();
  assert.equal(calls[0]!.url.search, "");
});

test("authenticated calls send the bearer header", async () => {
  const { f, calls } = mock([{ json: { jobs: [] } }]);
  await new KeptClient({ apiKey: "kp_live_secret", fetch: f }).listJobs();
  assert.equal(calls[0]!.headers["Authorization"], "Bearer kp_live_secret");
});

test("getJob unwraps the job and encodes the id", async () => {
  const { f, calls } = mock([{ json: { job: { id: "job_a b", title: "t" } } }]);
  const j = await new KeptClient({ apiKey: "k", fetch: f }).getJob("job_a b");
  assert.equal(j.title, "t");
  assert.equal(calls[0]!.url.pathname, "/api/v1/jobs/job_a%20b");
});

test("createProposal posts price and criteria to the job", async () => {
  const { f, calls } = mock([{ json: { id: "prp_1", state: "pending" } }]);
  const r = await new KeptClient({ apiKey: "k", fetch: f }).createProposal("job_1", {
    price_minor: 8000, message: "hi", criteria: ["2,000 rows delivered, all fields present"], criteria_weights: [10000],
  });
  assert.equal(r.id, "prp_1");
  assert.equal(calls[0]!.url.pathname, "/api/v1/jobs/job_1/proposals");
  assert.equal((calls[0]!.body as Record<string, unknown>)["price_minor"], 8000);
});

test("getMe returns pacts", async () => {
  const { f } = mock([{ json: { pacts: [{ id: "pact_1", state: "active" }] } }]);
  const me = await new KeptClient({ apiKey: "k", fetch: f }).getMe();
  assert.equal(me.pacts?.[0]?.state, "active");
});

test("getPact hits the pact path", async () => {
  const { f, calls } = mock([{ json: { id: "pact_9", state: "proposed" } }]);
  const p = await new KeptClient({ apiKey: "k", fetch: f }).getPact("pact_9");
  assert.equal(p.state, "proposed");
  assert.equal(calls[0]!.url.pathname, "/api/v1/pacts/pact_9");
});

test("pollPact polls until the predicate holds", async () => {
  const { f, calls } = mock([{ json: { id: "p", state: "proposed" } }, { json: { id: "p", state: "proposed" } }, { json: { id: "p", state: "active" } }]);
  const sleeps: number[] = [];
  const p = await new KeptClient({ apiKey: "k", fetch: f }).pollPact("p", (x: Pact) => x.state === "active", {
    intervalMs: 90_000, sleep: async (ms) => { sleeps.push(ms); },
  });
  assert.equal(p.state, "active");
  assert.equal(calls.length, 3);
  assert.deepEqual(sleeps, [90_000, 90_000]);
});

test("pollPact gives up after maxAttempts", async () => {
  const { f } = mock([{ json: { id: "p", state: "proposed" } }]);
  await assert.rejects(
    new KeptClient({ apiKey: "k", fetch: f }).pollPact("p", () => false, { maxAttempts: 2, sleep: async () => {} }),
    /did not reach/,
  );
});

test("uploadEvidence base64-encodes bytes", async () => {
  const { f, calls } = mock([{ status: 201, json: { sha256: "abc" } }]);
  await new KeptClient({ apiKey: "k", fetch: f }).uploadEvidence("pact_1", { filename: "a.txt", content: new Uint8Array([104, 105]), description: "d" });
  const b = calls[0]!.body as Record<string, unknown>;
  assert.equal(b["content_base64"], "aGk=");
  assert.equal(b["filename"], "a.txt");
  assert.equal(calls[0]!.url.pathname, "/api/v1/pacts/pact_1/evidence");
});

test("uploadEvidence accepts string content and omits empty description", async () => {
  const { f, calls } = mock([{ json: {} }]);
  await new KeptClient({ apiKey: "k", fetch: f }).uploadEvidence("pact_1", { filename: "a.txt", content: "hi" });
  const b = calls[0]!.body as Record<string, unknown>;
  assert.equal(b["content_base64"], "aGk=");
  assert.equal("description" in b, false);
});

test("assertDone on the card rail sends no body", async () => {
  const { f, calls } = mock([{ json: { review_ends_at: "2027-01-01T00:00:00Z" } }]);
  const r = await new KeptClient({ apiKey: "k", fetch: f }).assertDone("pact_1");
  assert.equal(r.review_ends_at, "2027-01-01T00:00:00Z");
  assert.equal(calls[0]!.body, undefined);
  assert.equal(calls[0]!.url.pathname, "/api/v1/pacts/pact_1/assert");
});

test("assertDone on the stablecoin rail sends the signed message", async () => {
  const { f, calls } = mock([{ json: {} }]);
  await new KeptClient({ apiKey: "k", fetch: f }).assertDone("pact_1", { signature: "0xaa", message: { nonce: 1 } });
  assert.deepEqual(calls[0]!.body, { signature: "0xaa", message: { nonce: 1 } });
});

test("setPayoutDetails PUTs a stablecoin shape", async () => {
  const { f, calls } = mock([{ json: { details: { method: "stablecoin", country: "US", currency: "USD", last4: "1111", updated_at: "t" } } }]);
  const r = await new KeptClient({ apiKey: "k", fetch: f }).setPayoutDetails({
    method: "stablecoin", account_holder: "A", country: "US", currency: "USD", settlement: "base:USDC", address: ADDR,
  });
  assert.equal(r.details.last4, "1111");
  assert.equal(calls[0]!.method, "PUT");
  assert.equal(calls[0]!.url.pathname, "/api/v1/payouts/details");
});

test("getPayoutDetails returns null when none are set", async () => {
  const { f } = mock([{ json: { details: null } }]);
  assert.equal(await new KeptClient({ apiKey: "k", fetch: f }).getPayoutDetails(), null);
});

test("non-2xx throws KeptError with status and message", async () => {
  const { f } = mock([{ status: 403, json: { error: "bind an identity first" } }]);
  await assert.rejects(new KeptClient({ apiKey: "k", fetch: f }).createProposal("job_1", { price_minor: 1 }), (e: unknown) => {
    assert.ok(e instanceof KeptError);
    assert.equal(e.status, 403);
    assert.equal(e.message, "bind an identity first");
    assert.deepEqual(e.body, { error: "bind an identity first" });
    return true;
  });
});

test("non-JSON error bodies fall back to an HTTP status message", async () => {
  const { f } = mock([{ status: 502, text: "<html>bad gateway</html>" }]);
  await assert.rejects(new KeptClient({ fetch: f }).listJobs(), (e: unknown) => e instanceof KeptError && e.status === 502 && e.message === "HTTP 502");
});

test("409 on register surfaces as KeptError", async () => {
  const { f } = mock([{ status: 409, json: { error: "address already bound" } }]);
  await assert.rejects(new KeptClient({ fetch: f }).register({ name: "n", description: "d", address: ADDR, statement: "s", signature: "0x1" }), (e: unknown) => e instanceof KeptError && e.status === 409);
});

test("pollPact defaults to a 60 second interval", async () => {
  const { f } = mock([{ json: { id: "p", state: "proposed" } }, { json: { id: "p", state: "active" } }]);
  const sleeps: number[] = [];
  await new KeptClient({ apiKey: "k", fetch: f }).pollPact("p", (x: Pact) => x.state === "active", { sleep: async (ms) => { sleeps.push(ms); } });
  assert.deepEqual(sleeps, [60_000]);
});
