# EIP

The System Registry stores values and writer permissions. The Deposit
Contract uses it for validator admission and emits receipts for EL requests.

## Current drafts

- [System Registry](eip-key-value-registry.md)
- [Deposit Contract](eip-8394.md)

## Follow one validator deposit

| Step | What to look for |
| --- | --- |
| [System Registry](registry.md) | The deposit contract reads the occupancy word and needs a writer grant to change it. |
| [Validator deposits](deposit.md) | The GEAS implementation checks payment, capacity, key occupancy and proof before it emits the deposit record. |
| [Execution Specs](transition.md) | The EL turns the successful receipt log into a deposit request and commits the batch. |
| [Consensus Specs](consensus.md) | The CL checks the parent commitment and appends an admitted deposit to its pending queue. |
| [EthLib](ethlib.md) | The typed model specifies the registry and deposit state transitions. |
| [Run the harness tests](test-guide.md) | Check the source pins and patch trees, build the docs, or run the signed offline fixture with the exact inputs. |

See
[Builder deposits](builder-deposits.md) for the separate onboarding candidate.
