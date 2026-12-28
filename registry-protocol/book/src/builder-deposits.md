# Builder deposits

The [offline builder deposit fixture](eip-8394.md#offline-pq-builder-deposit-fixture)
extends the Deposit Contract with a separate admission path for a new builder.
It uses a builder-specific registry key domain and a separate per-block cap.
The contract emits a builder receipt record. The candidate EL and CL specs
carry it in a separate request batch.

The fresh-builder replay used runtime revision
`2911559a0221adbed1fe37c721d7aeed4e3466bf`. Its evidence covers new builder
onboarding. See [Run the harness tests](test-guide.md#4-replay-the-signed-fresh-builder-fixture)
for the replay steps. Builder top-ups and the EIP-8282 cutover are separate
from the fresh-builder replay.
