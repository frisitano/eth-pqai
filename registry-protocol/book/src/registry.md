# Standalone registry

The registry holds two maps at one address. One maps arbitrary 32-byte keys to arbitrary 32-byte values. The other maps writer addresses to authority bits. Install and verify the registry before the coverage window. The fixture constructor starts with empty storage. A production fork must specify address, code, initial state and grants.

{{#include generated/registry-abi.md}}

Require exact calldata length and zero value. Reject empty input, unknown selectors, noncanonical address padding and boolean words other than zero or one. Reads are permissionless. Both setters execute a storage write on repeated calls and therefore fail in static context. The registry emits zero logs. Interface and permission failures revert with empty data.

The immediate caller needs an enabled authority bit to call `setValue`. Each enabled address can replace or clear every value. Only `SYSTEM_ADDRESS` can call `setAuthority`. It needs an explicit grant to write values and can revoke that grant while retaining authority administration. Grant and revoke are state-idempotent.

An unset or cleared entry reads zero. A zero key and a maximum bytes32 key are valid. The runtime derives slots from the application key followed by the root word 0, or the zero-extended address followed by root word 1. The functional map assumes distinct derived slots for relevant entries. Deposit-specific meanings for the value words live in the consumer.

The reviewed GEAS dispatch excerpt shows the value guard and the three selector branches.

```text
{{#include generated/registry-dispatch.txt}}
```

Use checked system calls to bootstrap and transfer grants. The fork verifies expected target code, call success and exact return shape. When replacing a consumer, preserve the registry account and stored values. A same-address code replacement retains the existing grant unless the fork changes it explicitly.
