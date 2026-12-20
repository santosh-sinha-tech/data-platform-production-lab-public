# Expected and observed
Each row describes the expected response confirmed locally.

|Fault|Observed|Check|
|---|---|---|
|Aggregate masking and critical finance losses|Only aware policy blocked A|test_matrix|
|Excess cost and excess latency|Two blocking gates in B|test_matrix|
|Canary degradation|C restored baseline|test_matrix|
|Insufficient segment samples|E withheld approval|test_matrix|
|Malformed JSON and unsupported citation|F showed both failures and blocked|test_matrix|
|Missing row, changed content, wrong dataset or evaluator version|Insufficient evidence in each run|test_evidence|
|Critical transfer|Blocked|test_evidence|
|Duplicate release and illegal promotion|Rejected|test_history|
|Repeated rollback|Single event|test_history|
|Read-only persistence|SQLite error aborted run|test_history|
|Concurrent promotion requests|Both forbidden at HTTP boundary|test_boundary|
|Oversized body|413|test_boundary|
|Late D response after C|C replay remained active|smoke.py|

Concurrent HTTP rejection does not test distributed writer coordination.
