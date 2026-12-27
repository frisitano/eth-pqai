# Client and devnet validation

The current book documents reviewed runtime fixtures, proposal rules and a typed model. Offline reference and linked-client replay, activated Engine RPC and a live multi-client devnet establish different evidence.

## Existing client paths

Use the established verifier, normal fork-aware decoding and import validation, the typed Engine request array, and the existing CL pending-deposit queues. Keep protocol changes in the relevant fork and add only the adapters needed to carry or bind actual execution results. An offline adapter can feed normal entry points and validate their outcomes. Normal linked-client replay is the gate for applying reference-producer results to a client.

{{#include generated/reth-validation.md}}

{{#include generated/paired-validation.md}}

## Bounded native replay

The accepted offline milestone covers the five signed corpora below. Two native Lighthouse runs and independent replays matched the reported commitments. Removing optional expected maps left the reports unchanged. Validly re-signed changes to cap carriage failed native parent-request verification. Bad signatures, mismatched execution records and incorrect manifest digests also failed.

{{#include generated/native-corpora.md}}

{{#include generated/native-reth-import.md}}

The aligned-cap native state root matched the reference state with 35 pending deposits and 34 known-key top-ups. These counts come from inspection of the reference queues. The native report exports the matching root.

{{#include generated/native-provenance.md}}

The earlier five-corpus Lighthouse binary fails closed at Izar epoch processing or on nonempty Izar attestation and slashing lists. Later exact revisions qualified the bounded cases below. The earlier binary and its Linux checkpoint retain their original attribution.

## Offline continuation and recovery

{{#include generated/offline-milestones.md}}

In the queue profile, a clean exit and restart on the same pinned manifest restores the applied FULL head and drops the transient queued vote. Signed redelivery switches the head. The continuous control processes that vote before redelivery. In the payload profile, the resumed client validates the new signed cap child and binds its reveal to an independently verified execution record. Readback covers four block/state pairs and four complete envelopes. The wrong manifest, wrong execution record and FULL vote before reveal reject. Earlier regressions reproduced their accepted bytes.

{{#include generated/offline-recovery-provenance.md}}

Crash or power-loss recovery, general live service restart, Engine RPC, live gossip and block production, Linux/OCI validation for these revisions and live multi-client interoperability remain open. The replay results apply to the pinned offline fixtures.

## Remaining validation

| Boundary | Evidence required |
| --- | --- |
| Fork deployment and migration | Pinned production addresses, code, prestate, request types, caps and system-gas budgets. A bounded consensus-authenticated migration tied to the actual parent and pending history. |
| Execution client | Reviewed code and fixture runs for checked call order, rollback, typed requests, all three retired types and post-cutoff legacy call behavior. |
| Consensus client | Reviewed code and signed-block fixtures for full and empty parents across skipped slots, original and new commitments, pending processing and paid top-ups without credit for unknown keys. |
| Multi-client devnet | Exact specification and client commits, build instructions, image digests, Kurtosis configuration, Assertoor scenarios and run results from a verified EL/CL pair and then a second implementation. |

Include admission, preregistration and finalization, cap exhaustion, authority revocation, invalid requests, migration, the first enabled block and reorgs in the scenarios. Test a paid top-up with no CL match alongside one with a known validator. A zero top-up cap cannot exercise either behavior.

Hegota devnet1 and Orb devnet1 are candidate baselines. Each needs a verified compatibility matrix and exact pins before it supports a devnet claim. The documentation build can run offline from local Git objects and locked dependencies already in the package store. The package build is separate from the catalogue Pages workflow. Production choices, publication, merge, deployment and activation require separate approval.
