# Credential deposit admission

The deposit owns the inhibitor and two block counters. The registry owns occupancy. The deposit interprets the word at the canonical application key as zero for unused, one for occupied and greater than one for a pending commitment. Occupancy records admission history and survives CL rejection, supersession and exit. The deposit reads the registry through STATICCALL and requires exactly one 32-byte word. It writes through a zero-value CALL and checks that the registry code exists and the successful call returns empty data.

![Separate funding and preregistration paths consult the standalone registry](generated/contract-admission.svg)

{{#include generated/deposit-abi.md}}

| Operation | Required entry | Checks and effect |
| --- | --- | --- |
| Direct deposit | Unused | Check settings, proof of possession, exact positive principal and deposit capacity. Mark occupied, increment the deposit counter and emit a deposit log. |
| Preregistration | Unused | Check settings and proof. Require zero payment and a nonreserved commitment. Store the pending word without consuming either cap or forwarding a request. |
| Finalization | Pending | Resupply and match the original settings. Check payment and shared deposit capacity. Mark occupied and emit the same log as direct deposit. No second proof is required. |
| Explicit top-up | Occupied | Check payment and its own cap. Leave occupancy unchanged, increment the top-up counter and emit a top-up log. |

{{#include generated/key-encoding.md}}

The application key binds the complete 40-byte key. The pending commitment binds chain ID, deposit address and all 120 bytes of signed settings: public key, VRF material, withdrawal credentials and the little-endian sweep threshold. The funding amount is chosen by the funder. Both funding calls require exact wei corresponding to their positive gwei amount. Use the pinned encodings and verifier adapter in the specification and runtime when generating calldata. The registry interface accepts only the resulting words.

A failure reverts payment, logs, counters and nested registry writes. Inhibition blocks all four state-changing user paths. The occupancy lookup remains available and returns a binary 32-byte word: zero for unused and one for either pending or occupied. The two capacity views return zero while inhibited and reserve no slots. Only the system caller can use the nonpayable hooks. Empty calldata resets both counters and preserves the inhibitor. Exact one-byte calldata `0x08` enables admission and resets both counters. The enable hook rejects a second call.

**An accepted top-up may retain the principal without CL credit or a refund.** An occupied key can be unknown to the CL, including when a deposit is still pending. In that case the CL discards the top-up request. The EL admission check uses registry occupancy and the separate cap. Full top-up processing is part of the design. The fixture cap of 32 per funding type is a test parameter.

During replacement, disable the old funding paths before switching the receipt emitter. Revoking the old registry write grant leaves its read-only registry path for top-ups callable. A pending commitment binds the old deposit address, so an address change requires an explicit compatibility or migration path.

{{#include generated/key-encoding-candidate.md}}
