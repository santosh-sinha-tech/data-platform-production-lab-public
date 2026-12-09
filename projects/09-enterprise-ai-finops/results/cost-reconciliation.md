# Cost reconciliation

Default scenario. Values are exact integer nanodollars. Each dimension is a separate view of the same direct ledger.

| Strategy | Ledger direct | Tenant | Application | Workflow | Model | Budget rollups | Shared | Total |
| --- | ---: | ---: | ---: | ---: | ---: | --- | ---: | ---: |
| premium | 482004700 | 482004700 | 482004700 | 482004700 | 482004700 | match | 10000000 | 492004700 |
| cheapest | 446050680 | 446050680 | 446050680 | 446050680 | 446050680 | match | 10000000 | 456050680 |
| quality-aware | 174018440 | 174018440 | 174018440 | 174018440 | 174018440 | match | 10000000 | 184018440 |

Reconciliation also compares each of four independently accumulated budget rollups with direct spend. Shared cost is allocated by active tenant, using equal or direct-spend weights and integer remainder assignment. With no executed requests it stays unallocated. The mismatch test changes a budget total by one nanodollar and detects the discrepancy.
