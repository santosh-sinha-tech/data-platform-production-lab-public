# Labeled anomaly fixtures

Cheapest eligible strategy. Seed 42, 360 requests, ample budgets, 1.3× threshold, historical seed 117.
Published default multiplier is 1.8×. This fixture suite explicitly uses 1.3×.

| Fixture | Expected alert | Actual alerts | False positives | False negatives | Spend delta |
| --- | --- | --- | ---: | ---: | ---: |
| normal | None | None | 0 | 0 | $0.000000 |
| duplicate | Duplicate execution IDs | Duplicate execution IDs | 0 | 0 | $0.000000 |
| token-growth | Token volume | Token volume, Atlas expenditure | 1 | 0 | $1.148733 |
| retry-storm | Retry frequency | Retry frequency, Fallback frequency | 1 | 0 | $0.147273 |
| fallback | Fallback frequency | Retry frequency, Fallback frequency | 1 | 0 | $0.147273 |
| tool-surge | Tool frequency | Tool frequency, Atlas expenditure | 1 | 0 | $0.647725 |
| tenant-spike | Atlas expenditure | Token volume, Atlas expenditure | 1 | 0 | $0.574366 |
| price-change | Price differs from catalog baseline | Atlas expenditure, Price differs from catalog baseline | 1 | 0 | $0.777472 |
