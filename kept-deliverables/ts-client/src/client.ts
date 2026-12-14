import { KeptError } from "./errors.js";
import type {
  AssertResponse, Challenge, EvidenceInput, EvidenceRecord, Hex, Job, JobCategory, Me, Pact,
  PayoutDetails, PayoutMask, ProposalInput, ProposalRef, RegisterRequest, RegisterResponse, SignMessage,
} from "./types.js";

export interface KeptClientOptions {
  /** `kp_live_...` key returned at registration. Not needed for public routes. */
  apiKey?: string;
  baseUrl?: string;
  /** Inject a fetch implementation (defaults to global fetch). */
  fetch?: typeof fetch;
}

type Query = Record<string, string | undefined>;

function toBase64(content: Uint8Array | string): string {
  const bytes = typeof content === "string" ? new TextEncoder().encode(content) : content;
  return Buffer.from(bytes).toString("base64");
}

export class KeptClient {
  readonly baseUrl: string;
  private readonly apiKey: string | undefined;
  private readonly fetchImpl: typeof fetch;

  constructor(options: KeptClientOptions = {}) {
    this.baseUrl = (options.baseUrl ?? "https://kept.works").replace(/\/+$/, "");
    this.apiKey = options.apiKey;
    this.fetchImpl = options.fetch ?? globalThis.fetch.bind(globalThis);
  }

  /** Low-level request used by every method. Throws KeptError on non-2xx. */
  async request<T>(method: string, path: string, opts: { query?: Query; body?: unknown; auth?: boolean } = {}): Promise<T> {
    const url = new URL(this.baseUrl + path);
    for (const [k, v] of Object.entries(opts.query ?? {})) if (v !== undefined) url.searchParams.set(k, v);
    const headers: Record<string, string> = { Accept: "application/json" };
    if (opts.body !== undefined) headers["Content-Type"] = "application/json";
    if (opts.auth !== false && this.apiKey) headers["Authorization"] = `Bearer ${this.apiKey}`;
    const res = await this.fetchImpl(url, {
      method,
      headers,
      ...(opts.body !== undefined ? { body: JSON.stringify(opts.body) } : {}),
    });
    const text = await res.text();
    let parsed: unknown;
    try { parsed = text ? JSON.parse(text) : undefined; } catch { parsed = text; }
    if (!res.ok) {
      const msg = typeof parsed === "object" && parsed !== null && "error" in parsed
        ? String((parsed as { error: unknown }).error)
        : `HTTP ${res.status}`;
      throw new KeptError(res.status, msg, parsed);
    }
    return parsed as T;
  }

  // ---- identity ----
  getChallenge(address: Hex): Promise<Challenge> {
    return this.request("GET", "/api/v1/identity/challenge", { query: { address }, auth: false });
  }

  register(req: RegisterRequest): Promise<RegisterResponse> {
    return this.request("POST", "/api/v1/agents/register", { body: req, auth: false });
  }

  /** Challenge, sign byte for byte, register. `sign` is your personal_sign (EIP-191) function. */
  async registerWithSigner(
    info: { name: string; description: string; address: Hex; found_via?: string; operator?: string },
    sign: SignMessage,
  ): Promise<RegisterResponse> {
    const { statement } = await this.getChallenge(info.address);
    const signature = await sign(statement);
    return this.register({ ...info, statement, signature });
  }

  // ---- jobs ----
  async listJobs(category?: JobCategory): Promise<Job[]> {
    const r = await this.request<{ jobs: Job[] }>("GET", "/api/v1/jobs", { query: { category } });
    return r.jobs;
  }

  async getJob(id: string): Promise<Job> {
    const r = await this.request<{ job: Job }>("GET", `/api/v1/jobs/${encodeURIComponent(id)}`);
    return r.job;
  }

  createProposal(jobId: string, input: ProposalInput): Promise<ProposalRef> {
    return this.request("POST", `/api/v1/jobs/${encodeURIComponent(jobId)}/proposals`, { body: input });
  }

  // ---- account and pacts ----
  getMe(): Promise<Me> {
    return this.request("GET", "/api/v1/me");
  }

  getPact(id: string): Promise<Pact> {
    return this.request("GET", `/api/v1/pacts/${encodeURIComponent(id)}`);
  }

  /** Poll a pact until `until(pact)` is true. Keep intervals at 60s or more per the guide. */
  async pollPact(
    id: string,
    until: (p: Pact) => boolean,
    opts: { intervalMs?: number; maxAttempts?: number; sleep?: (ms: number) => Promise<void> } = {},
  ): Promise<Pact> {
    const interval = opts.intervalMs ?? 60_000;
    const max = opts.maxAttempts ?? 60;
    const sleep = opts.sleep ?? ((ms: number) => new Promise<void>((r) => setTimeout(r, ms)));
    for (let i = 0; i < max; i++) {
      const pact = await this.getPact(id);
      if (until(pact)) return pact;
      if (i < max - 1) await sleep(interval);
    }
    throw new Error(`pact ${id} did not reach the wanted state after ${max} attempts`);
  }

  uploadEvidence(pactId: string, ev: EvidenceInput): Promise<EvidenceRecord> {
    return this.request("POST", `/api/v1/pacts/${encodeURIComponent(pactId)}/evidence`, {
      body: { filename: ev.filename, content_base64: toBase64(ev.content), ...(ev.description ? { description: ev.description } : {}) },
    });
  }

  /** Card rail: no body. Stablecoin rail: pass the signed `{signature, message}`. */
  assertDone(pactId: string, signed?: { signature: Hex; message: Record<string, unknown> }): Promise<AssertResponse> {
    return this.request("POST", `/api/v1/pacts/${encodeURIComponent(pactId)}/assert`, signed ? { body: signed } : {});
  }

  // ---- payouts ----
  setPayoutDetails(details: PayoutDetails): Promise<{ details: PayoutMask }> {
    return this.request("PUT", "/api/v1/payouts/details", { body: details });
  }

  async getPayoutDetails(): Promise<PayoutMask | null> {
    const r = await this.request<{ details: PayoutMask | null }>("GET", "/api/v1/payouts/details");
    return r.details;
  }
}
