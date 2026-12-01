# Operational runbooks

## Gateway unavailable

Check the hosting health probe and aggregate internal error count. Reproduce against G and H, verify the model input is held, and examine platform startup events. Roll back to a scanned image if a release caused the incident.

## Suspected unauthorized disclosure

Stop traffic to the affected route, preserve metadata-only evidence, and determine affected tenants and destinations. Rotate model or vault credentials if exposed. Add a synthetic regression fixture before reopening.

## Overload

Inspect HTTP 429 responses and in-flight request counts. The limiter resets after a ten-second window. Configure upstream client quotas before scaling horizontally. Avoid trusting forwarding headers supplied directly by clients.

## Token lifecycle and recovery

Request-scoped tokens expire or are discarded at request exit. A restart discards ephemeral state. For durable mappings, use envelope encryption with managed keys, separate re-identification privileges, key rotation and scheduled deletion. Exercise recovery with synthetic values.
