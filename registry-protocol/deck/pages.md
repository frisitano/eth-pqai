---
title: System Registry and Deposit Contract
theme: default
---

# System Registry and Deposit Contract

[Read the mdBook](../book/)

---

# Resources

- **Read** · [mdBook](../book/) · [Deck source](https://github.com/frisitano/slides/tree/b0f59f20dc736513fc287b42ce2f805f63688c7f)
- **EIPs** · [System Registry](../book/eip-key-value-registry.html) · [Credential Deposit](../book/eip-8394.html) · [EIP source](https://github.com/frisitano/EIPs/tree/c2bdb92c6bc86c355b5553557dde52c12b9bcfc4)
- **Implementation** · [GEAS runtime](https://github.com/frisitano/system-contracts/tree/7ed7aa3cba709155bf40881e3e4bfe466f2df885) · [Registry assembly](https://github.com/frisitano/sys-asm/tree/4f7bc49656fa55dab4c2ec8ef5dedada2159ebb6) · [EthLib model](https://github.com/frisitano/EthLib/tree/42eded23da2a2e01f988c2219978a48c763ce9ab)
- **Specs** · [Execution](https://github.com/frisitano/execution-specs/tree/15bcdae4875236b1d529abb0bd040747f58ded0e) · [Consensus](https://github.com/frisitano/consensus-specs/tree/89620c75bcc83fcf9c19f790e9220bacf68e215b) · [EL patch](../book/execution-specs-patch.html) · [CL patch](../book/consensus-specs-patch.html)
- **Clients** · [Reth](https://github.com/frisitano/reth/tree/946ca3342b1f6e06869f4d9dc350aa8050024a2d) · [Geth](https://github.com/frisitano/go-ethereum/tree/676d8fe4e8a1e34fd48bdc3e226903e3bd8cfccc) · [Lighthouse](https://github.com/frisitano/lighthouse/tree/2ad0366d5a105035babf7699f8f9d95f6697810f)
- **Replay** · [Offline driver](https://github.com/frisitano/ethereum-package/tree/1f71b6d806712b2eb14acd9a56521c20ef5a1fc2) · [Evidence digests](https://github.com/frisitano/eth-pqai/blob/main/evidence-digests.json) · [Source pins](https://github.com/frisitano/eth-pqai/blob/main/sources.json)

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
