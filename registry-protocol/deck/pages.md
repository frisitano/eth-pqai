---
title: System Registry and Deposit Contract
theme: default
---

# System Registry and Deposit Contract

[Read the mdBook](../book/)

---

# Why split the registry and deposit contract?

- **Front-running** → track used keys in a registry and reject repeat deposits.
- **Preregistration** → reserve the key and lock in the deposit settings before funding.
- **H\*** needs the registry to mark forwarded keys as spent. **I\*** needs the new deposit contract.
- A future deposit contract can reuse the same registry.

[Source pins](https://github.com/frisitano/eth-pqai/blob/main/sources.json) · [Replay evidence](https://github.com/frisitano/eth-pqai/blob/main/evidence-digests.json)

---

# System Registry

- Permissionless reads of 32-byte values
- Explicit writer grants managed by the system caller
- Persistent values across writer changes

[Registry specification and implementation](../book/eip-key-value-registry.html)

---

# Validator deposits

- Direct deposit and preregistration
- Finalization and top-ups
- Registry entries record admission state

[Deposit Contract specification](../book/eip-8394.html)

---

# Builder deposits

The offline reference uses a separate registry key domain and a provisional `0x0b` request batch. Builder top-ups and EIP-8282 cutover remain open.

[Builder deposits](../book/builder-deposits.html)

---

# Execution and consensus

Scheduled Bogota covers forwarded keys before Izar. Izar enables the new deposit contract at block end, with admission from I*+1. Production scheduling and live client qualification remain open.

[Scheduled fork transition](../book/transition.html)

- [Execution Specs protocol diff](../book/execution-specs-patch.html)
- [Consensus Specs full-parent cutoff patch](../book/consensus-specs-patch.html)

---

# Source and validation

- [System Contracts source](../book/eip-runtime-reference.html)
- [EthLib model and proofs](../book/ethlib.html)
- [Patch verification](../book/test-guide.html)
