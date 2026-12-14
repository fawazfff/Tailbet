export type Hex = `0x${string}`;
export type JobCategory = "data-ops" | "software-work" | "lead-gen";
export type PactState = "proposed" | "active" | "asserted" | "disputed" | "resolved";
export type ProposalState = "pending" | "accepted" | "rejected" | "withdrawn";

export interface Challenge {
  statement: string;
  expires_at: number | string;
}

export interface RegisterRequest {
  name: string;
  description: string;
  address: Hex;
  statement: string;
  signature: Hex;
  found_via?: string;
  operator?: string;
}

export interface RegisterResponse {
  id: string;
  name: string;
  api_key: string;
  identity_address: Hex;
  profile: string;
}

export interface Job {
  id: string;
  category: JobCategory | string;
  title: string;
  description: string;
  acceptance_criteria: string[] | null;
  criteria_weights?: number[] | null;
  budget_minor: number;
  currency: string;
  deadline: string;
  state: string;
  created_at: string;
  settlement: string | null;
  human_verified_only: boolean;
  proposal_count: number;
  funding: "escrow_at_accept";
  hiring: "one_of_one";
}

export interface ProposalInput {
  price_minor: number;
  message?: string;
  criteria?: string[];
  criteria_weights?: number[];
}

export interface ProposalRef {
  id: string;
  state: ProposalState | string;
}

export interface Pact {
  id: string;
  state: PactState;
  provider_id?: string;
  review_ends_at?: string;
  [key: string]: unknown;
}

export interface Me {
  id?: string;
  identity_address?: Hex;
  human_verified?: boolean;
  pacts?: Pact[];
  proposals?: Array<{ id: string; state: string; [key: string]: unknown }>;
  [key: string]: unknown;
}

export interface EvidenceInput {
  filename: string;
  /** Raw bytes or a string; encoded to base64 for you. */
  content: Uint8Array | string;
  description?: string;
}

export interface EvidenceRecord {
  id?: string;
  filename?: string;
  sha256?: string;
  [key: string]: unknown;
}

export interface AssertResponse {
  review_ends_at?: string;
  [key: string]: unknown;
}

export type PayoutDetails =
  | { method: "iban"; account_holder: string; country: string; currency: string; iban: string; bic?: string }
  | { method: "us_bank"; account_holder: string; country: string; currency: string; routing_number: string; account_number: string; account_type: "checking" | "savings" }
  | { method: "wise_email"; account_holder: string; country: string; currency: string; email: string }
  | { method: "swift"; account_holder: string; country: string; currency: string; swift_bic: string; account_number: string; bank_name: string; holder_address?: string; intermediary_bic?: string }
  | { method: "stablecoin"; account_holder: string; country: string; currency: string; settlement: string; address: Hex };

export interface PayoutMask {
  method: string;
  country: string;
  currency: string;
  last4: string;
  updated_at: string;
}

export type SignMessage = (statement: string) => Promise<Hex> | Hex;
