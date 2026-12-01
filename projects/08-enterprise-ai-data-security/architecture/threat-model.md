# Threat model and residual risks

| Boundary | Control | Residual risk |
|---|---|---|
| Visitor to app | Finite selectors, strict JSON, 512-byte body budget, global admission limit, same-origin CSP | Shared quota, upstream traffic and slow requests require edge controls |
| Agent to source | Tenant comparison before response or model input | Fixture identities are freely selectable. Deploy only synthetic fixtures |
| Prompt, MCP or RAG to agent | Content treated as data; policy is defined in server code | Semantic disclosure and unknown encodings can evade patterns |
| Agent to model | Field-aware classification and protection | Missed identifiers and sensitive business context may pass |
| Model to user | Complete buffered output checked prior to release | Buffering adds latency; unknown forms remain a detection gap |
| Token mapping | Ephemeral SQLite, authenticated encryption, role/purpose/tenant lookup | Memory compromise gives access to active keys and values |
| Audit channel | Enumerated stages and decisions, counts and timings | External reverse proxies and platform logs require separate review |
| Administrative surface | Policy mutation and resolution routes absent | Future admin services require separate identity and authorization design |

The dashboard deliberately exposes original synthetic input and selected simulator diagnostics. Keep production diagnostic views behind separate authorization. Pattern confidence values are rule weights. Numeric patterns can match catalog codes. Spaced delimiters, unsupported phone formats, multilingual names and inferred attributes can be missed. Whole-output validation covers the locally simulated chunks. A production streaming adapter would need an incremental byte cap, cancellation and a timeout before buffering external output.
