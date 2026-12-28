---
theme: default
title: Standalone registry and credential deposits
colorSchema: light
routerMode: hash
favicon: /book/favicon.svg
fonts:
  provider: none
---

# Standalone registry<br>and credential deposits

<p class="lead">Follow registry calls, deposit admission and the Izar enable hook through the reviewed GEAS runtime.</p>

<p class="cover-note">The walkthroughs illustrate control flow from pinned code. They do not execute the EVM. Use the step controls or right arrow. <a href="/book/index.html">Read the companion book</a>.</p>

---

# Two contracts, two owners

<div class="flow" aria-label="Contract ownership">
  <section><strong>Credential deposit</strong><p>Owns admission, two funding counters and the inhibitor.</p></section>
  <section v-click="1"><strong>Checked external calls</strong><p>Read the registry. Write only from an enabled address.</p></section>
  <section v-click="2"><strong>Standalone registry</strong><p>Owns persistent words and writer bits. Only the system caller administers grants.</p></section>
</div>

<div v-click="3" class="callout">Every enabled writer can update every value key. The system caller also needs an explicit grant to write.</div>

---

# A registry read returns one word

<div class="walkthrough">

<div class="code-column">

<!-- include: registry-read.md -->

</div>

<div class="explanation">

**`getValue(bytes32)`**

<ol>
  <li data-step="0"><strong>Calldata</strong> · Require exactly 36 bytes. Any caller can read.</li>
  <li v-click="1" data-step="1"><strong>Storage</strong> · Use the key and root 0 to load its stored word. An unset slot reads zero.</li>
  <li v-click="2" data-step="2"><strong>Return</strong> · Return the word as exactly 32 bytes. The call leaves storage unchanged.</li>
</ol>

<WalkthroughControls />

</div>

</div>

---

# Grant and revoke a registry writer

<div class="walkthrough compact-code">

<div class="code-column">

<!-- include: registry-authority.md -->

</div>

<div class="explanation">

**`setAuthority(address,bool)`**

<ol>
  <li data-step="0"><strong>Caller</strong> · Require 68 bytes and SYSTEM_ADDRESS. Other callers revert.</li>
  <li v-click="1" data-step="1"><strong>Calldata</strong> · Check the address padding and require a boolean word of zero or one.</li>
  <li v-click="2" data-step="2"><strong>Storage</strong> · Store one to grant or zero to revoke at root 1. Success returns empty data. A revoked writer fails the next value-write check.</li>
</ol>

<WalkthroughControls />

</div>

</div>

---

# A registry write checks the caller

<div class="walkthrough">

<div class="code-column">

<!-- include: registry-write.md -->

</div>

<div class="explanation">

**`setValue(bytes32,bytes32)`**

<ol>
  <li data-step="0"><strong>Calldata</strong> · Require exactly 68 bytes.</li>
  <li v-click="1" data-step="1"><strong>Authority</strong> · Use the immediate caller and root 1 to load its authority bit. Require one.</li>
  <li v-click="2" data-step="2"><strong>Storage</strong> · Use the supplied key and root 0 to store the value. Success returns empty data.</li>
</ol>

<WalkthroughControls />

</div>

</div>

---

# The deposit interprets registry words

<div class="state-grid">
  <section><strong>0 · Unused</strong><p>Direct deposit marks occupied. Preregistration stores a commitment.</p></section>
  <section v-click="1"><strong>&gt;1 · Pending</strong><p>Matching settings finalise without a second proof. Finalisation shares the direct deposit cap.</p></section>
  <section v-click="2"><strong>1 · Occupied</strong><p>An explicit paid top-up uses its own cap and leaves the word unchanged.</p></section>
</div>

<div v-click="3" class="callout">Preregistration consumes neither funding cap. All four user paths are blocked while inhibited.</div>

---

# Direct deposit admits an unused key

<div class="walkthrough">

<div class="code-column">

<!-- include: deposit-direct.md -->

</div>

<div class="explanation">

**`deposit` · selector `0x00`**

<ol>
  <li data-step="0"><strong>Calldata</strong> · Check length, inhibition, exact principal and shared deposit capacity.</li>
  <li v-click="1" data-step="1"><strong>Storage</strong> · Read occupancy. Revert if the registry word is nonzero.</li>
  <li v-click="2" data-step="2"><strong>Funding</strong> · Compute the bound digest and verify the proof. Funding writes one, increments the deposit counter and logs a deposit.</li>
</ol>

<WalkthroughControls />

</div>

</div>

---

# Preregistration stores the commitment

<div class="walkthrough compact-code">

<div class="code-column">

<!-- include: deposit-preregister.md -->

</div>

<div class="explanation">

**`preregister` · selector `0x06`**

<ol>
  <li data-step="0"><strong>Calldata</strong> · Check length, inhibition and zero payment.</li>
  <li v-click="1" data-step="1"><strong>Lookup</strong> · Require an unused key and a digest greater than one.</li>
  <li v-click="2" data-step="2"><strong>Storage</strong> · Verify the proof and write the digest. Success returns no bytes and emits no funding log.</li>
</ol>

<WalkthroughControls />

</div>

</div>

---

# Finalisation matches the commitment

<div class="walkthrough compact-code">

<div class="code-column">

<!-- include: deposit-finalize.md -->

</div>

<div class="explanation">

**`finalize` · selector `0x07`**

<ol>
  <li data-step="0"><strong>Calldata</strong> · Check length, inhibition, payment and shared deposit capacity. Read the registry.</li>
  <li v-click="1" data-step="1"><strong>Match</strong> · Recompute the digest from resupplied settings. Revert on a reserved or mismatched word.</li>
  <li v-click="2" data-step="2"><strong>Funding</strong> · Write one, increment the shared deposit counter and emit the same log as direct deposit.</li>
</ol>

<WalkthroughControls />

</div>

</div>

---

# Top-up reads occupied state

<div class="walkthrough">

<div class="code-column">

<!-- include: deposit-top-up.md -->

</div>

<div class="explanation">

**`top_up` · selector `0x01`**

<ol>
  <li data-step="0"><strong>Calldata</strong> · Check length, inhibition, payment and top-up capacity.</li>
  <li v-click="1" data-step="1"><strong>Storage</strong> · Read the registry and require an occupied word of one.</li>
  <li v-click="2" data-step="2"><strong>Request</strong> · Increment the top-up counter and emit a tag-1 log. The registry word stays unchanged.</li>
</ol>

<WalkthroughControls />

</div>

</div>

---

# One receipt path, two batches

<!-- include: cl-request-types-compact.md -->

<div class="flow">
  <section><strong>Deposit logs</strong><p>Read anonymous logs from the designated emitter. Tags 0 and 1 select deposit and top-up.</p></section>
  <section v-click="1"><strong>EL commitment</strong><p>Drop tags. Keep receipt order within each batch. Omit empty batches and sort by assigned request type.</p></section>
  <section v-click="2"><strong>CL processing</strong><p>Queue deposits first. Queue a top-up only when its key identifies an existing validator.</p></section>
</div>

<div v-click="3" class="callout">If the CL has no match, it discards the top-up. The deposit contract keeps the principal. The top-up produces no CL credit or refund.</div>

---

# Coverage, cutoff, then admission

The reviewed combined EL fixture exercises both contracts in one opt-in Hegota path.

<div class="flow">
  <section><strong>Through the parent of I*</strong><p>Record forwarded validator PQ keys through checked registry calls. Forward original bytes in order.</p></section>
  <section v-click="1"><strong>I* transactions</strong><p>Stop EIP-6110 extraction and both EIP-8483 dequeues. Reject all three retired types. Keep the new deposit inhibited.</p></section>
  <section v-click="2"><strong>End of I*</strong><p>The combined fixture checked supplied migration keys, coverage and grants before enabling the deposit for the next block.</p></section>
</div>

<div v-click="3" class="callout">The cutoff leaves legacy accounts untouched and performs no legacy drain or inhibitor call.</div>

---

# Scheduled Bogota and Izar

<div class="state-grid two">
  <section><strong>Bogota coverage</strong><p>H* is the first EIP-8483 dequeue. With only the registry deployed, SYSTEM marks forwarded validator and builder PQ keys spent in distinct role domains and forwards original bytes.</p></section>
  <section><strong>Scheduled Izar reference transition</strong><p>Install the new deposit inhibited at I*. Retire the three request types. Use the recorded entries with no EL reconciliation or backfill. Use normal parent-link validation. At end-I*, revoke the SYSTEM writer, grant the deposit writer and enable through checked calls.</p></section>
</div>

<p class="callout">Reviewed EL <code>15bcdae4</code> uses explicit test scheduling. Funding opens at I*+1. The book lists separate historical witness pins. Production and live client integration remain open.</p>

---

# Enable clears the new inhibitor

<div class="walkthrough">

<div class="code-column">

<!-- include: deposit-enable.md -->

</div>

<div class="explanation">

**`0x08` · checked system call**

<ol>
  <li data-step="0"><strong>Caller</strong> · Require the system caller and an active inhibitor. The EL schedules the hook after its checks.</li>
  <li v-click="1" data-step="1"><strong>Inhibitor</strong> · Clear the inhibitor at end-I*. There are no more user transactions in this block.</li>
  <li v-click="2" data-step="2"><strong>Counters</strong> · Fall through to reset both funding counters. An ordinary reset preserves the inhibitor.</li>
</ol>

<WalkthroughControls />

</div>

</div>

---

# Preserve the parent commitment

<div class="state-grid">
  <section><strong>Empty parent</strong><p>Require empty requests. Apply no parent payload.</p></section>
  <section v-click="1"><strong>Full Heze parent</strong><p>Verify the original root with <code>heze.DepositRequests</code> and both PQ lists. Require empty Izar-only fields.</p></section>
  <section v-click="2"><strong>Full Izar parent</strong><p>Verify the Izar form and root with the three retired types absent.</p></section>
</div>

<div v-click="3" class="callout">Choose by actual parent bid slot across skips. Historical replay skips both PQ lists and last-parent BLS deposits. The full-parent cutoff candidate skips all three retired lists by type after verifying the original root.</div>

<!--
For a full Heze parent, verify the original commitment before skipping both PQ lists and ignoring last-parent legacy requests naming a BLS key. Preserve settlement and availability updates.
-->

---

# Review the measured fixture paths

<!-- include: bytecode.md -->

<!-- include: runtime-tests.md -->

<p class="callout">The reviewed GEAS reassembly and pinned Hegota message traces exercise contract fixtures. Signed-block execution and patched clients require separate evidence.</p>

---

# Compare selected execution paths

<div class="metric-table">

<!-- include: selected-gas.md -->

</div>

<p class="callout">Opcode counts include nested frames. Warm rows use an access list. These measurements precede receipt settlement.</p>

---

# Theorems cover typed transitions

<!-- include: model.md -->

<div class="state-grid two">
  <section><strong>Checked properties</strong><p>Writer authority, state frames, rollback, inhibited admission, finalisation mismatch and top-up effects.</p></section>
  <section><strong>Model boundary</strong><p>Supplied verifier and encoding/storage assumptions. ABI decoding, GEAS refinement, client conformance and cryptographic security fall outside the theorem scope.</p></section>
</div>

---

# Five corpora passed native offline replay

<!-- include: native-corpora.md -->

<!-- include: native-reth-import.md -->

This earlier Lighthouse binary fails closed at Izar epoch processing and on nonempty attestation or slashing lists.

---

# Offline Lighthouse recovery

<div class="state-grid">
  <section><strong>Epochs and siblings</strong><p>Later pinned builds replayed epoch operations, switched EMPTY and FULL siblings and restored applied fork choice.</p></section>
  <section><strong>Clean process resume</strong><p>The applied FULL head returns. A transient vote must be delivered again. The continuous control already has the queued vote.</p></section>
  <section><strong>Fresh FULL admission</strong><p>After resume, the signed cap child binds to a verified EL record. Four block/state pairs and four envelopes read back.</p></section>
</div>

<p class="callout">The one-key clarification leaves the accepted corpus intact. The standalone-verifier runtime remains a separate candidate.</p>

---

# Reviewed offline builder candidate

<!-- include: builder-candidate-slide.md -->

- Fresh builder onboarding uses the new GEAS deposit contract. The offline checkpoint reproduced 33 signed CL steps and four linked EL envelopes.
- Accepted historical GEAS `08b6bd57` and EL `b10db344` remain reproduction anchors.
- Paired builder top-ups and legacy EIP-8282 queue and cutoff policy remain open.

---

# What remains before activation

<div class="state-grid">
  <section><strong>Deploy and migrate</strong><p>Pin code, prestate, caps and request types. Authenticate coverage and migration.</p></section>
  <section><strong>Replay on clients</strong><p>Use existing fork dispatch, verifier, request transport and queues. Extend coverage beyond the reviewed offline fixtures. Engine RPC and live restart remain open.</p></section>
  <section><strong>Verify across clients</strong><p>Reproduce multi-client devnet runs with pinned images and Assertoor scenarios.</p></section>
</div>

<!-- include: paired-validation-compact.md -->
<!-- include: reth-validation-compact.md -->

<p class="cover-note"><a href="/book/index.html">Open the companion book for sources and validation limits</a>.</p>
