# Execution Specs

[Read the native Bogota and Izar protocol diff](execution-specs-patch.md).

Bogota records forwarded validator and builder keys in separate registry
domains. Izar enforces the deposit cutoff and activation rules through its
normal fork execution path.

The full patch includes the shared offline t8n/EEST transition path and its
tests. The [source map](https://github.com/frisitano/eth-pqai/blob/main/sources.json)
pins the exact checkout and clean base separately.

## Receipt transport

[EIP-8394 execution-layer rules](eip-8394.md#execution-layer) cover receipt
extraction, request commitment checks and legacy cutoff.

## Scheduled Bogota and Izar reference implementation

The [public EL reference revision](https://github.com/frisitano/execution-specs/commit/15bcdae4875236b1d529abb0bd040747f58ded0e) has tree `7b6c7ddc5189a601c43c38af302b9fee0bf39cf3`. The reviewed reference run selected Bogota and Izar through explicit test scheduling and used the normal EL dispatcher. Both fork entries are unscheduled by default. The earlier sealed fixture used an explicit expected activation-parent hash.

{{#include generated/scheduled-eip.md}}

![Bogota covers both key roles and Izar transfers registry write access at block end](generated/scheduled-fork-handoff.svg)

| Stage | Scheduled reference behavior |
| --- | --- |
| H* / Bogota coverage | Require the standalone registry and its SYSTEM write grant in parent state before coverage. H* is the first EIP-8483 dequeue. Starting with that dequeue, mark every forwarded validator and builder PQ key spent (word 1). Derive the registry key in a distinct domain for each role over the same canonical key bytes. Forward the original records unchanged and in order. Reuse the compatible Hegota EIP-8483 verifier. The new deposit account stays absent. |
| Izar reference transition | Deploy the new deposit inhibited at I*. Stop EIP-6110 extraction and both EIP-8483 dequeues. Reject the three retired request types. Use the entries recorded during coverage. This schedule has no EL reconciliation, surviving-key enumeration or backfill at I*. Validate the linked parent through normal header checks. At end-I*, revoke the SYSTEM write grant, grant the deposit contract write access and enable it through checked calls. Admit funding from I*+1. Failed transition checks invalidate the block. |

Requests queued before H* are covered when dequeued. Spending records forwarding independently of CL acceptance. Validator consolidations supply no PQ key. Preseeded CL genesis and checkpoint configurations fall outside this clarification. The scheduled EL reference uses the deposit runtime from `2911559a0221adbed1fe37c721d7aeed4e3466bf` and retains the registry and verifier from the accepted runtime baseline. It extracts a provisional `0x0b` fresh-builder request from the GEAS deposit receipt. The existing EIP-8282 builder deposit and exit system calls remain in this revision. Under the existing policy, an EL-accepted paid builder top-up without eligible CL credit leaves the principal in the deposit contract without a refund. Builder top-up implementation and paired qualification, the disposition of queued EIP-8282 principal and its cutoff remain open. Preserve the legacy deposit account and the [full, empty and skipped-parent rules](eip-8394.md#historical-parents). The historical reproduction anchors remain runtime `08b6bd57` and EIP draft `0c55f3ce`. The canonical key encoding is the public seed followed by the Merkle root. Track candidate runtime, deploy and verifier artifacts separately.

### Provisional fresh-builder delivery

![A distinct builder funding receipt enters the provisional request batch and is applied after parent commitment validation](generated/scheduled-builder-delivery.svg)

The public [runtime source](https://github.com/frisitano/system-contracts/tree/7ed7aa3cba709155bf40881e3e4bfe466f2df885) has the same builder bytecode and vectors as the replay input. The separate scheduled signed reference replay used EL `0842d0c79682c34a758da31eaf3784047ce3706b`, CL `f7a8eaeb492e6b7bc343858b7f23836d1ea31f9f` and runtime `2911559a0221adbed1fe37c721d7aeed4e3466bf`. The first open block carried two validator top-ups and one provisional builder deposit. The CL credited only the known validator and onboarded the builder with the recorded controller and 1 gwei. The standalone scheduled replay used signed EL transactions and synthetic beacon parent roots. The scheduled paired check used signed ancestry.

### Historical two-fork witness pins

Historical two-fork dispatcher replay is pinned to `2c3de7aae61ae4abb09867056b2f4b0c567feed8`, manifest SHA-256 `beae7fafef9a30325fc814f561a1a7efaf24882e43541b70ac99e3621aa17245`. Its paired adapter `761ec5d5323ed73f6dd0966ad8cb4cbf93d15c85` has witness-array SHA-256 `8d43b50593e5e4fce63bd11c4f308a079ce565e9a7a3d97c00b38be8f0e09b97`. These earlier replay bindings retain their original fixture assumptions. The scheduled reference check covers EL import and t8n parity. Production scheduling, authenticated migration, native-client coverage of this scheduled path and live EL/CL integration remain open.
