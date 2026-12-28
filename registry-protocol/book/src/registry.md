# System Registry

The System Registry holds key-value state and writer permissions. Reads are
permissionless. Enabled writers can update any value key, and the system
caller administers writer permissions and starts with a writer grant.

See [persistent validator and builder entries](eip-key-value-registry.md#persistent-validator-and-builder-entries)
for the role-specific spent markers recorded from H* (Bogota).

{{#include generated/current-registry-abi.md}}

Read the [System Registry EIP](eip-key-value-registry.md#specification) for
storage, access and deployment rules. Inspect the
[GEAS runtime](contract-sources/registry-runtime.md),
[GEAS constructor](contract-sources/registry-constructor.md) and
[Python reference](contract-sources/registry-python.md) for the implementation.
