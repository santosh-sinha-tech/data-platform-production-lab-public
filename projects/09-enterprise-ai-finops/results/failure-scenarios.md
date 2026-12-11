# Failure scenarios

The coverage combines the local pytest suite, deterministic scenario reports and browser tests. Costs and incidents below originate in the simulator. See [labeled anomaly results](anomalies.md) for detection and cost deltas.

| Scenario | Expected behavior | Observed local result |
| --- | --- | --- |
| Duplicate usage event | Count one stable execution key. | Duplicate in the batch and resubmission both charged once. Duplicate injection added $0 compared with matched clean replay. |
| Concurrent budget reservation | Serialize reservations under one scope lock. | 32 contenders submitted 1¢ reservations against a 10¢ cap. 10 reserved, 22 rejected. |
| Budget exhaustion | Deny budget-controlled execution before creating an attempt. | Zero configured tenant cap yielded zero direct spend and all requests rejected with the tested positive-price plan. |
| Incorrect tenant attribution | Refuse settlement against an unrelated scope. | Mismatched tenant raised an attribution error and added zero attempts. |
| Failed model invocation | Record billed failures, stop at retry bound. | Cheapest strategy recorded three failed attempts for the injected request. |
| Retry storm | Flag high attempt intensity and bound spend. | Retry and fallback rates both alerted at 1.3×. Matched replay cost rose by $0.147273. |
| Fallback cost escalation | Meter more expensive final model and flag fallback intensity. | Economy → economy → premium. Fallback alert and extra retry alert recorded. |
| Unexpected token growth | Meter larger inputs and flag current/baseline gap. | Token and correlated Atlas alerts. Matched replay cost rose by $1.148733. |
| Tool invocation cost escalation | Meter frequency and higher cost. | Tool and Atlas alerts. Matched replay cost rose by $0.647725. |
| Missing pricing configuration | Reject partially specified explicit catalog. | HTTP 422 for an incomplete catalog. Omitted catalog uses built-in defaults. |
| Model pricing update | Keep previous attempt values and use quoted revision for new attempts. | Fixture quote tripled the affected model component and change alert fired. |
| Quality evaluation failure | Record billed attempts and exclude them from passing outcomes. | Positive direct spend, no passing logical outcomes, undefined cost per pass. |
| No quality-passing outcomes | Report undefined cost per passing outcome. | API-level metric was null for rejected workload. UI renders an em dash for null metrics. |
| Metering persistence failure | Roll back attempts and settlement while holding the reservation. | SQLite trigger rejected write. Held amount remained available for idempotent settlement retry and was converted to spend once after trigger removal. |
| Partial workflow failure | Charge completed work and classify terminal failure. | Test recorded tool and failed-request expenditure with a reconciled ledger. |
| Invalid request | Return sanitized validation error. | 422 for wrong fields/types/malformed JSON and 415 for non-JSON payload. |
| Oversized workload request | Reject over 1,000 items or over 4 KiB body. | HTTP 422 and 413 respectively. |
| Cross-tenant access | No direct tenant data access or caller-declared identities. | Tenant route returned 404 and custom tenant selector returned 422. Different replays maintained independent budgets. |
| Stale dashboard response | Keep the most recent submission even when responses arrive out of order. | Browser test delays seed 123 and checks the displayed result stays at seed 124. See review status for the executed run. |
| Cost reconciliation mismatch | Flag a differing attribution/budget sum. | Incrementing a scope balance by one nanodollar turned reconciliation false. |
| Monthly boundary | Apply daily and monthly limits independently. | Fourth November reservation denied after reaching the monthly cap. December reservation admitted. |
