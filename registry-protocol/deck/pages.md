---
title: System Registry and Deposit Contract
theme: default
---

# System Registry and Deposit Contract

[Read the mdBook](../book/)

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

The fresh-builder candidate uses a separate registry key domain and a distinct request batch.

[Builder deposits](../book/builder-deposits.html)

---

# Execution and consensus

- [Execution Specs protocol diff](../book/execution-specs-patch.html)
- [Consensus Specs full-parent cutoff patch](../book/consensus-specs-patch.html)

---

# Source and validation

- [System Contracts source](../book/eip-runtime-reference.html)
- [EthLib model and proofs](../book/ethlib.html)
- [Patch verification](../book/test-guide.html)
