# Validator deposits

The Deposit Contract uses the System Registry to track validator admission and
pending commitments. The [Deposit Contract EIP](eip-8394.md#contract-calls)
specifies direct deposits, preregistration, finalization and top-ups.

{{#include generated/current-deposit-abi.md}}

Follow the [GEAS runtime](contract-sources/deposit-runtime.md),
[GEAS constructor](contract-sources/deposit-constructor.md) or
[Python reference](contract-sources/deposit-python.md). Continue with
[execution receipt extraction](transition.md#receipt-transport) or the
separate [builder deposit path](builder-deposits.md).
