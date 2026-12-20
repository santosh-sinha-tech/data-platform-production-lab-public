# Paired runs
Source is engine.run for each profile at seed 42. Both policies share all gates except segment sample, quality and drop.

|Run|Profile|Pairs|111 passes|New passes|Lost|Gained|Aggregate|Segment aware|
|---|---|---|---|---|---|---|---|---|
|A|211|500|450|472|10|32|PASS|BLOCK|
|B|311|500|450|490|0|40|BLOCK|BLOCK|
|C|121|500|450|490|0|40|PASS|PASS|
|D|222|500|450|490|0|40|PASS|PASS|
|E|222|75|75|75|0|0|INSUFFICIENT_EVIDENCE|INSUFFICIENT_EVIDENCE|
|F|112|500|450|464|10|24|BLOCK|BLOCK|

Only A changed verdict. Finance dropped from 90 to 80 passes in 100. B increased unit cost from 2 to 3 and simulated latency from 100 to 155 ms. E sampled a favorable portion of the deterministic sequence. F failed JSON validity and citation support.
