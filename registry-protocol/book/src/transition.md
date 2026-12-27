# Execution requests and Izar

## Receipt transport

![The execution layer derives two batches from successful deposit receipts](generated/request-delivery.svg)

At and after I*, the EL reads receipts from the block being built or imported. It considers anonymous logs from the designated deposit contract. Deposit logs carry tag 0x00 and a 128-byte record. Top-up logs carry tag 0x01 and a 48-byte record. Amounts and sweep thresholds use little-endian uint64. Reject malformed eligible logs and over-cap batches.

Strip the tags, preserve receipt order inside each type, omit empty batches and sort nonempty batches by their assigned EIP-7685 type byte. On import, compare both derived entries byte for byte and verify the execution requests commitment. The draft uses existing typed request transport. Production type bytes and final CL container positions require integration decisions. The CL processes deposits before top-ups and queues a top-up only when the key identifies an existing CL validator.

## CL request types

{{#include generated/cl-request-types.md}}

The new list aliases bound each funding type independently. A request type byte selects the corresponding wire batch. Positions 11 and 12 in the reviewed Izar fixture hold the deposit and top-up lists, respectively. The fixture type bytes, record bounds and widths remain distinct from production parameter decisions.

## Historical combined fixture coverage and activation

The accepted offline EL fixture at `b10db344e0d5f55bcc2386cc1668e53ae0a30938` exercises both contracts in one opt-in Hegota execution path. The paired and native replay evidence uses that fixture lineage. It establishes the cutoff and activation behavior below for its reviewed histories. The separate two-fork and builder witnesses have their own bindings.

![The handoff records forwarded keys before Izar and enables new admission after the migration checks](generated/fork-handoff.svg)

- **H* through the parent of I*.** Grant the system caller registry write access explicitly before coverage. After the checked validator PQ dequeue, decode registrations using the pinned fork classifier, widths and bounds. Normalize the key for occupancy, read it, and write one when the value is zero or one. A pending word is a transition error. Preserve original validator request bytes and order. Consolidations and builder registrations create no occupancy words. Continue pre-cutoff forwarding for both legacy PQ paths.
- **I* transactions.** Stop EIP-6110 receipt extraction and both EIP-8483 validator and builder PQ dequeues. Reject all three retired request types starting with I*. The cutoff leaves legacy accounts untouched, performs zero final drains and issues no legacy inhibitor call. Legacy calls can still retain ETH or queue fees without producing CL effects. The **new** deposit remains inhibited throughout I* transactions.
- **End of I*.** The historical fixture seeded supplied keys and checked writer grants before enabling the deposit for the next block. That observation belongs to the combined fixture. The forward schedule below uses the recorded coverage entries.
- **Subsequent blocks.** Collect receipt requests before the checked counter reset. Verify code, expected output and successful execution for required calls. Failures invalidate the transition. Rollback and reorg handling restore queue state, registry values, grants, commitments and deposit state together.

## Commissioned EL fork separation

The proposed two-fork schedule uses the normal offline EL dispatcher. The coverage and cutoff rules below apply to that fixture history.

| Stage | Commissioned behavior |
| --- | --- |
| H* / Bogota coverage | Deploy only the standalone registry before coverage and explicitly grant SYSTEM write access. H* is the first EIP-8483 dequeue. Starting with that dequeue, mark every forwarded validator and builder PQ key spent (word 1). Derive the registry key in a distinct domain for each role over the same canonical key bytes. Forward the original records unchanged and in order. Reuse the compatible Hegota EIP-8483 verifier. The new deposit account stays absent. |
| Private post-Bogota test fork | Deploy the new deposit inhibited at I*. Stop EIP-6110 extraction and both EIP-8483 dequeues. Reject the three retired request types. Use the entries recorded during coverage. This schedule has no EL reconciliation, surviving-key enumeration or backfill at I*. Enable at end-I* after the fixture parent, coverage and writer-grant checks. Admit funding from I*+1. Verify rollback on failed activation. |

Requests queued before H* are covered when dequeued. Spending records forwarding independently of CL acceptance. Validator consolidations supply no PQ key. Preseeded CL genesis and checkpoint configurations fall outside this clarification. Post-I* builder funding goes through the new GEAS deposit contract. An accepted paid builder top-up without eligible CL credit retains principal without refund. The exact EL admission gate and treatment of queued legacy EIP-8282 principal and its cutoff remain separate. Existing builder exits keep their existing path. Preserve the legacy deposit account and the full, empty and skipped-parent rules below. The accepted fixture inputs are runtime `08b6bd57` and EIP draft `0c55f3ce`. The canonical key encoding is the public seed followed by the Merkle root. Track candidate runtime, deploy and verifier artifacts separately. Historical two-fork dispatcher replay is pinned to `2c3de7aae61ae4abb09867056b2f4b0c567feed8`, manifest SHA-256 `beae7fafef9a30325fc814f561a1a7efaf24882e43541b70ac99e3621aa17245`. Its paired adapter `761ec5d5323ed73f6dd0966ad8cb4cbf93d15c85` has witness-array SHA-256 `8d43b50593e5e4fce63bd11c4f308a079ce565e9a7a3d97c00b38be8f0e09b97`. These earlier replay bindings retain their original fixture assumptions.

## Parent commitments and pending entries

Choose the parent rule by the actual parent bid slot across skipped slots. An empty parent requires empty requests and applies no parent payload. For a full Heze parent, require empty Izar-only fields and validate the original Heze root over its original fields, including `heze.DepositRequests` of `heze.DepositRequest` and both PQ lists. The historical list uses the Heze encoding. The historical CL witness skips both PQ lists and ignores last-parent legacy deposits naming a BLS key. In the reviewed full-parent cutoff candidate, all three retired lists have no application effect regardless of key form. The original complete Heze request root, unrelated effects and already-pending deposits remain preserved. Earlier EL coverage of forwarded validator keys still stands. A full Izar parent uses the Izar request form and root with the three retired types absent. Preserve parent settlement and availability updates.

Existing legacy pending deposits retain their order, amounts, credentials and eligibility under the pinned CL transition. For the clarified private schedule, the EL uses the coverage entries and performs no reconciliation or backfill at I*. An EL preregistration creates only an application commitment in the registry.
