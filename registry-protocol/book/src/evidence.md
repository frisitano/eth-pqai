# Functional evidence and fixture measurements

## Latest reviewed candidate sources

{{#include generated/builder-candidate-pins.md}}

The paired checkpoint covers fresh builder onboarding offline. The separate later CL review covers the historical cutoff. These scopes leave builder top-up pairing, the legacy EIP-8282 queue disposition, native integration for the candidate and live validation open.

## Accepted historical and reproduction anchors

{{#include generated/sources.md}}

## Executable contracts in the accepted reproduction baseline

{{#include generated/bytecode.md}}

The documentation build decodes the four bytecode fixtures and checks their sizes and SHA-256 against the EIP fixture reference. It also checks the shared vector digest. The runtime review reports byte-for-byte GEAS v0.3.3 reassembly and matching Hegota trace replay. {{#include generated/runtime-tests.md}}

The runtime suite covers registry dispatch and permissions, grants and revocations, state frames, funding admission and cross-contract rollback. The pinned Prague interpreter supports differential tests. Hegota EELS revision `370d8cba2b165287e5c99c9828ece9e869358d5a` supports the measured message execution at fixture addresses. The runtime owner's replay commands are `just check`, `just evm-check` and `python evm/replay_hegota.py` in the pinned runtime environment.

### Registry measurements

{{#include generated/registry-gas.md}}

### Credential deposit measurements

{{#include generated/deposit-gas.md}}

Opcode counts include nested frames. Warm rows use access lists. The measurements report separate execution and net state gas, with state-gas spill counted once. The transaction calculator supplies intrinsic gas and calldata floor before receipt settlement. Checked system calls have no user transaction intrinsic charge. These selected message traces neither measure signed blocks nor bound production gas budgets.

## Typed functional model

The model owner reports the following validation.

{{#include generated/model.md}}

The Lean theorems cover permitted state changes, writer administration, revoked writes, rollback, inhibited admission, mismatched finalization and top-up effects at the typed transition boundary.

{{#include generated/theorems.md}}

The model assumes the supplied verifier result and agreed encoding and storage representations. Abstract handoff traces check model transitions. The theorem and audit scope excludes raw ABI decoding, concrete GEAS refinement, client conformance and cryptographic security. The declaration audit measures findings in the checked declarations. The documentation build reads the exact theorem definitions and published counts. Re-running Lean, GEAS, Prague and Hegota requires the corresponding source environments.
