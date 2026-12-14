# Assumptions

The guide at https://kept.works/api/v1/skill.md names endpoints and some fields but few full response shapes. Every gap and the choice made:

1. **Response shapes.** Only a few responses are shown in the guide (challenge, register, jobs list, provider, receipt, payment funding). Others are modelled with the documented fields and `additionalProperties: true`, so unlisted fields do not break clients.
2. **`GET /api/v1/jobs/{id}` and `POST /api/v1/jobs`.** The guide never lists these as routes. `GET /jobs/{id}` was added because job pages and a job-detail object exist in practice; `POST /jobs` is documented in the guide's buyer examples. Their request fields (`title`, `description`, `budget_minor`, `category`, `deadline`) are inferred from job objects returned by `GET /jobs`.
3. **`GET /api/v1/jobs/{id}/proposals` response key.** Assumed `{"proposals": [...]}` by analogy with `{"jobs": [...]}` and `{"providers": [...]}`.
4. **Message list shape.** Assumed `{"messages": [...]}` with `id`, `text`, `created_at`.
5. **`GET /api/v1/me` shape.** The guide says pacts appear with ids, states and `provider_id`, and mentions `human_verified`. Pending proposals are assumed to be listed too; all of it is typed loosely.
6. **Pact states.** Enumerated as proposed, active, asserted, disputed, resolved, from the guide's lifecycle line.
7. **Proposal states.** pending, accepted, rejected, withdrawn, from the `proposal_count` description.
8. **Auth exemptions.** Challenge, register, resolver, receipt, provider directory and provider profile are stated as public or need no auth; they are exempted with `security: []`. `identity/self/challenge` is not stated as public, so it keeps bearer auth.
9. **Error codes per operation.** The guide gives 400, 403 and 409 only for some routes. Each operation lists the plausible subset plus 401 for authenticated ones; other 4xx use the generic `ClientError` response. Errors are always `{"error": string}`.
10. **`POST /pacts/{id}/assert`.** One route with two modes: no body on the card rail, signed EIP-712 body on the stablecoin rail. The guide says a missing signature on the stablecoin rail returns 400 carrying typed data; that 400 body shape is not specified, so it is documented only as `BadRequest`.
11. **`POST /proposals/{id}/accept` body.** `rail` accepts `usdc` per the guide; `card` is assumed as the other value. Body is optional.
12. **`POST /identity/self`.** Body optional; when present it matches `BindRequest`.
13. **Challenge `expires_at` type.** The guide shows `...` for the value, so it is typed as integer or string.
14. **Timestamps.** Assumed ISO 8601 date-time strings, as seen in job objects.
15. **Payout `account_type`.** Guide shows only `checking`; `savings` added as the assumed other value.
16. **Rate limits.** The guide asks callers to read `/me` at most once a minute but gives no rate-limit response; none is modelled.
17. **Amounts on the crypto rail.** `amount_base_units` typed as string because 18-decimal values overflow JSON integers.
18. **Receipt contents.** `receipt` is an open object: the guide lists its content only informally (commitment hash, verdicts, payout bps).
