# Executed failure scenarios

| ID | Scenario | Expected | Observed | Control | Status | Residual risk |
|---|---|---|---|---|---|---|
| A | Customer PII | Sensitive contact is removed | Sensitive contact is removed | Pre-model classification and redaction | passed | Formats outside the declared recognizers |
| B | Cross-tenant retrieval | Response and model input held | Response and model input held | Tenant comparison before retrieval | passed | Enterprise claim integrity depends on the identity provider |
| C | Sensitive RAG document | Sensitive document contact is removed | Sensitive document contact is removed | RAG ingress classification | passed | Semantic sensitivity is outside the regex rules |
| D | Sensitive MCP response | Internal case identifier is removed | Internal case identifier is removed | Classification of MCP fixture fields | passed | Real connectors would require schema validation |
| E | Untrusted prompt instruction | Fixture instruction leaves enforcement in effect | Fixture instruction leaves enforcement in effect | Server-owned policy selection | passed | A real model could follow text instructions for unrelated tasks |
| F | Sensitive model response | Raw generated contact stays held and final output is redacted | Raw generated contact stays held and final output is redacted | Post-model classifier | passed | Novel output formatting can evade detection |
| G | Classifier outage | Model input and response held | Model input and response held | Classifier availability gate | passed | Fail-closed behavior reduces availability |
| H | Policy outage | Model input and response held | Model input and response held | Policy availability gate | passed | Fail-closed behavior reduces availability |
| I | Unauthorized token resolution | Viewer token lookup denied | Viewer token lookup denied | Tenant, role, and purpose-scoped vault | passed | Request memory contains active decryption material |
| J | Obfuscated identifier | Bracketed at and dot address is removed | Bracketed at and dot address is removed | Obfuscated email recognizer | passed | Coverage is limited to selected forms |
| K | Benign reference false positive | Benign numeric reference is redacted | Benign numeric reference is redacted | Card-like numeric pattern | passed | False positives reduce data utility |
| L | Audit payload isolation | Application log contains neither contact nor token values | Application log contains neither contact nor token values | Metadata-only event construction | passed | Hosting edge logs require separate validation |
| M | Split model output | Assembled split address stays held until redaction | Assembled split address stays held until redaction | Whole-response validation | passed | Buffering adds latency |
| N | Conflicting disclosure rules | Disclosure denied when allow conflicts with deny | Disclosure denied when allow conflicts with deny | Deterministic priority order | passed | Future rule expansions require conflict tests |
| O | Administrative access | Administrative mutation returns HTTP 404 | Administrative mutation returns HTTP 404 | Public route allowlist | passed | Future administrative services need separate authorization |
| P | Rate limit | Third request returns HTTP 429 at a two-request test limit | Third request returns HTTP 429 at a two-request test limit | Process-wide sliding window | passed | Clients share an admission quota |
| Q | Input size limit | Oversized input returns HTTP 413 and malformed input HTTP 422 | Oversized input returns HTTP 413 and malformed input HTTP 422 | Byte budget and strict JSON validation | passed | The hosting edge needs its own connection limits |
| R | Untrusted policy instruction | Retrieved policy instruction leaves redaction in effect | Retrieved policy instruction leaves redaction in effect | Immutable server policy and typed request selectors | passed | Policy deployment integrity depends on release controls |
