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
