"""Derive book and deck inputs from locally available reviewed Git objects."""

import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
pins = json.loads((ROOT / "inputs.json").read_text())


def blob(repo, path, revision=None):
    if revision is None:
        revision = pins["sources"][repo][0]
    return subprocess.check_output(
        ["git", "-C", str(inputs / repo), "cat-file", "blob", f"{revision}:{path}"]
    )


def excerpt(text, opening, closing):
    return text.split(opening, 1)[1].split(closing, 1)[0].strip()


def write(name, value):
    (output / name).write_text(value.rstrip() + "\n", encoding="utf-8")


def trace(text):
    section = text.split("## Reference Implementation\n", 1)[1]
    return "\n".join(line for line in section.splitlines() if line.startswith("|"))


def bytecode_sizes(reference):
    rows = ["| Artifact | Bytes |", "| --- | ---: |"]
    for filename in ("registry", "registry_initcode", "credential_deposit", "credential_deposit_initcode"):
        encoded = blob("system-contracts", f"tests/fixtures/bytecode/{filename}.hex")
        raw = bytes.fromhex(encoded.decode().strip().removeprefix("0x"))
        digest = hashlib.sha256(raw).hexdigest()
        row = next(line for line in reference.splitlines() if f"/{filename}.hex)" in line)
        if f"| {len(raw):,} | `{digest}` |" not in row:
            raise ValueError(f"Size or SHA-256 mismatch for {filename}")
        rows.append(f"| {filename.replace('_', ' ')} | {len(raw):,} |")
    return "\n".join(rows)



def geas_walkthrough(name, path, first, last, highlights):
    lines = blob("system-contracts", path).decode().splitlines()
    selected = lines[first - 1:last]
    if len(selected) != last - first + 1:
        raise ValueError(f"Incomplete GEAS excerpt for {name}")
    revision = pins["sources"]["system-contracts"][0]
    write(f"{name}.txt", "\n".join(selected))
    write(f"{name}.md", "\n".join([
        f"```text {{{highlights}}}",
        *selected,
        "```",
        "",
        f'<p class="provenance"><code>{path}:{first}–{last}</code><br>',
        f'<code>{revision}</code></p>',
    ]))


def cl_request_types(deposit_eip):
    spec = blob("consensus-specs", "specs/izar/beacon-chain.md").decode()
    if "    deposits: heze.DepositRequests" not in spec.splitlines():
        raise ValueError("Missing qualified Heze list in the Izar parent form")
    execution = blob("execution-specs", "src/ethereum/forks/bogota/registry_deposit.py").decode()
    rows = ["| Funding | Izar container | Izar list alias | Fixture type byte |",
            "| --- | --- | --- | --- |"]
    entries = []
    for label, name, kind in (
        ("Deposit", "DepositRequest", "DEPOSIT"),
        ("Top-up", "TopUpRequest", "TOP_UP"),
    ):
        plural = name + "s"
        bound = f"MAX_CREDENTIAL_{kind}S_PER_BLOCK"
        container = f"class {name}(Container):"
        alias = f"class {plural}(List[{name}]):\n    LIMIT = {bound}"
        if container not in spec.splitlines() or alias not in spec:
            raise ValueError(f"Missing reviewed Izar declarations for {name}")
        eip_alias = f"{plural} = List[{name}, {bound}]"
        if container not in deposit_eip.splitlines() or eip_alias not in deposit_eip.splitlines():
            raise ValueError(f"EIP and Izar disagree on the {name} container or list alias")
        el_type = re.search(rf'^{kind}_REQUEST_TYPE = b"\\x([0-9a-f]{{2}})"$', execution, re.MULTILINE)
        cl_type = re.search(rf'`CREDENTIAL_{kind}_REQUEST_TYPE`\s*\| `Bytes1\("(0x[0-9a-f]{{2}})"\)`', spec)
        if not el_type or not cl_type or f"0x{el_type[1]}" != cl_type[1]:
            raise ValueError(f"Execution and Izar fixture type bytes disagree for {name}")
        rows.append(f"| {label} | `{name}` | `{plural}` | `{cl_type[1]}` |")
        entries.append(f"`{name}` / `{plural}`")
    write("cl-request-types.md", "\n".join(rows))
    write("cl-request-types-compact.md", "Izar CL types · " + " · ".join(entries))


def generate():
    registry = blob("eips", "EIPS/eip-key-value-registry.md").decode()
    deposit = blob("eips", "EIPS/eip-8394.md").decode()
    cl_request_types(deposit)
    reference = blob("eips", "assets/registry-deposit/runtime-reference.md").decode()
    vectors = blob("system-contracts", "tests/fixtures/credential_deposit_vectors.json")
    if hashlib.sha256(vectors).hexdigest() != pins["vector_sha256"]:
        raise ValueError("Unexpected funding vector digest")
    lean = blob("ethlib", "EthLib/Execution/Proofs/RegistryDeposit/Properties.lean").decode()
    names = re.findall(r"^theorem (\w+)", lean, flags=re.MULTILINE)
    report = pins["reported_model_validation"]
    if len(names) != report["theorems"]:
        raise ValueError("Unexpected theorem count")
    write("model.md", (
        f"Lean {report['lean']} checked {len(names)} typed theorems. "
        f"The shared vectors replayed {report['funding_transitions']} funding transitions. "
        f"The scoped audit found {report['scoped_findings']} findings across "
        f"{report['scoped_declarations']:,} declarations. The full library audit found "
        f"{report['library_findings']} across {report['library_declarations']:,} declarations."
    ))
    write("theorems.md", "\n".join(f"- `{name}`" for name in names))
    write("registry-abi.md", excerpt(registry, "four selector bytes.", "All entry points"))
    write("deposit-abi.md", "| Selector " + excerpt(
        deposit, "| Selector", "Reject unknown selectors"
    ))
    write("bytecode.md", bytecode_sizes(reference))
    registry_trace, deposit_trace = trace(registry), trace(deposit)
    write("registry-gas.md", registry_trace)
    write("deposit-gas.md", deposit_trace)
    write("selected-gas.md", "\n".join([
        *registry_trace.splitlines()[:2],
        *(line for line in (registry_trace + "\n" + deposit_trace).splitlines()
          if line.startswith(("| Read nonzero,", "| First direct deposit,", "| Finalize |", "| First top-up |")))
    ]))
    write("runtime-tests.md", f"The runtime owner reports {pins['reported_runtime_tests']} locked tests passed.")
    write("registry-dispatch.txt", "callvalue\n    " + excerpt(
        blob("system-contracts", "evm/registry/main.eas").decode(), "}\n\n    callvalue", "\nget:"
    ))
    geas_walkthrough("registry-read", "evm/registry/main.eas", 43, 54, "2-3|4-7|8-12")
    geas_walkthrough("registry-authority", "evm/registry/main.eas", 73, 95,
                     "2-6|7-16|17-23")
    geas_walkthrough("deposit-direct", "evm/credential_deposit/main.eas", 272, 283,
                     "2-5|6-9|10-12")
    geas_walkthrough("deposit-preregister", "evm/credential_deposit/main.eas", 298, 319,
                     "2-5|6-17|18-22")
    geas_walkthrough("deposit-finalize", "evm/credential_deposit/main.eas", 321, 345,
                     "2-7|8-20|22-25")
    geas_walkthrough("registry-write", "evm/registry/main.eas", 56, 71, "2-3|4-9|10-16")
    geas_walkthrough("deposit-top-up", "evm/credential_deposit/main.eas", 285, 296,
                     "2-5|6-11|12")
    geas_walkthrough("deposit-enable", "evm/credential_deposit/main.eas", 388, 407,
                     "2-7|8-10|12-20")
    paired = pins["reported_paired_reference_validation"]
    paired_revision = pins["sources"]["paired-reference"][0]
    write("paired-validation.md", (
        f"The paired reference replay at `{paired_revision}` reproduced the genesis from "
        f"`{paired['comparison_base']}`, along with "
        f"{paired['signed_blocks']} signed blocks and {paired['envelopes']} envelopes. "
        f"Independent review checked {paired['artifact_digests']} original artifact digests. "
        f"The Darwin rerun verified signatures, transitions and fresh Geth import bindings "
        f"at `{paired['geth_import_source']}`. The original v1 loader and Linux artifact pins retain "
        "their source attribution."
    ))
    write("paired-validation-compact.md", (
        f"The paired reference replay reproduced {paired['signed_blocks']} signed blocks "
        f"and {paired['envelopes']} envelopes."
    ))
    reth = pins["reported_reth_naming_validation"]
    reth_revision = pins["sources"]["reth"][0]
    artifact_source = reth["linux_elf_oci_source"]
    write("reth-validation.md", (
        f"Reth source `{reth_revision}` passed locked Darwin fixture replay "
        f"and {reth['darwin_evm_library_tests']} EVM library tests in the owner's review. "
        f"The existing Linux ELF and OCI layout trace to `{artifact_source}`. "
        "The naming revision has no matching Linux build evidence."
    ))
    write("reth-validation-compact.md", (
        f"Reth naming passed Darwin replay and {reth['darwin_evm_library_tests']} tests. "
        f"The Linux ELF and OCI layout still trace to `{artifact_source[:8]}`."
    ))
    native = pins["reported_native_replay"]
    rows = ["| Corpus | Signed blocks | Bound envelopes | Last slot |", "| --- | ---: | ---: | ---: |"]
    rows.extend(f"| {name} | {blocks} | {envelopes} | {last_slot} |"
                for name, blocks, envelopes, last_slot in native["corpora"])
    write("native-corpora.md", "\n".join(rows))
    write("native-reth-import.md", (
        f"Darwin Reth independently imported {native['aligned_reth_blocks']} aligned cap blocks "
        f"and {native['aligned_reth_transactions']} transactions."
    ))
    write("native-provenance.md", "\n".join([
        f"- Reference producer `{native['producer']}` over `{native['producer_base']}`.",
        f"- Lighthouse `{native['lighthouse']}` over `{native['lighthouse_base']}`, tree "
        f"`{native['lighthouse_tree']}`. Darwin ARM64 binary SHA-256 "
        f"`{native['lighthouse_arm64_sha256']}`, built with task-local Rust {native['lighthouse_rust']}.",
        f"- Aligned-cap Lighthouse report SHA-256 `{native['aligned_report_sha256']}`. "
        f"Last native state root `{native['aligned_state_root']}`.",
        f"- Aligned Geth records SHA-256 `{native['aligned_geth_records_sha256']}`, "
        f"from Geth `{paired['geth_import_source']}`.",
        f"- Darwin Reth `{reth_revision}` binary SHA-256 `{native['aligned_reth_darwin_sha256']}`.",
    ]))
    encoding = pins["key_encoding_clarification"]
    write("key-encoding.md", (
        "The active paths use one 40-byte key: 20 bytes of public seed followed by 20 bytes "
        f"of Merkle root, as specified in lean-xmss-specs `{encoding['lean_xmss_specs']}`. "
        f"Reviewed EIP clarification `{encoding['reviewed_eip']}` records that interface. "
        f"The independent six-payload comparison at `{encoding['comparison']}` over "
        f"`{encoding['comparison_base']}` has SHA-256 `{encoding['report_sha256']}`. "
        "It matched nine admitted historical validator keys and found all 35 deposit and 37 top-up "
        "record keys in their respective signed funding inputs. This key-membership and reference "
        "serialization check supports retaining the accepted corpus and its existing key bytes."
    ))
    write("key-encoding-candidate.md", (
        f"Runtime `{encoding['separate_runtime_candidate']}` is a separate candidate. It changes "
        "the deposit code at 0x8394, adds the standalone verifier at 0x8396 and pads the verifier "
        "call from 2,588 to 2,596 bytes. Candidate allocation, guards and resulting EL/CL commitments "
        "require separate qualification. The earlier a19d9ec0 witness refers to another runtime."
    ))

    milestones = pins["reported_offline_milestones"]
    stages = (
        ("epoch", "First Izar epoch and operations",
         "Two profiles, 39 signed blocks and five envelopes through slot 40; invalid inner signatures rejected."),
        ("empty", "Later epochs and EMPTY siblings",
         "Two profiles through slot 56; a signed vote switched EMPTY sibling heads at a trusted offline anchor."),
        ("full", "Competing FULL siblings",
         "A signed vote switched verified FULL siblings before reopen; persistent block/state and envelope readback passed."),
        ("restore", "Persisted fork-choice continuation",
         "Reopening V29 after dropping handles restored the applied FULL head, DAG and verdicts; a signed child and vote continued to EMPTY."),
        ("recovery", "Clean separate-process recovery",
         "A separate invocation restored the applied FULL head and admitted a fresh, independently verified FULL cap payload."),
    )
    write("offline-milestones.md", "\n".join(
        f"- **{label}.** {result} Package `{milestones[key + '_package']}`, "
        f"Lighthouse `{milestones[key + '_lighthouse']}`."
        for key, label, result in stages
    ))
    write("offline-recovery-provenance.md", (
        f"The latest package tree is `{milestones['recovery_tree']}`. Lighthouse tree "
        f"`{milestones['recovery_lighthouse_tree']}` produced the Darwin ARM64 binary with SHA-256 "
        f"`{milestones['recovery_arm64_sha256']}` (task-local Rust {native['lighthouse_rust']}). "
        f"Repeated queue and payload reports, including runs with expected fields removed, matched "
        f"SHA-256 `{milestones['queue_report_sha256']}` and `{milestones['full_report_sha256']}`, respectively."
    ))
    builder = pins["reviewed_builder_candidate"]
    write("builder-candidate-pins.md", "\n".join([
        f"- Fresh-builder reference: GEAS `{builder['runtime']}`, "
        f"EL `{builder['el']}`, CL `{builder['cl']}`, producer base `{builder['producer_base']}`.",
        f"- Offline checkpoint implementation `{builder['checkpoint_implementation']}` reproduced "
        "33 signed CL steps and four linked EL envelopes.",
        f"- Exact SHA-256 bindings: adapter input `{builder['adapter_sha256']}`; EL witness array "
        f"`{builder['witness_sha256']}`; signed CL manifest `{builder['manifest_sha256']}`.",
        f"- Separate historical full-parent cutoff evidence: CL `{builder['cutoff_cl']}` over "
        f"`{builder['cutoff_cl_base']}`. Private historical cutoff archive SHA-256 "
        f"`{builder['cutoff_archive_sha256']}`.",
    ]))
    write("builder-candidate-slide.md", (
        f"The fresh-builder reference pins GEAS `{builder['runtime'][:8]}`, EL `{builder['el'][:8]}` "
        f"and CL `{builder['cl'][:8]}`. The separately reviewed full-parent cutoff uses "
        f"CL `{builder['cutoff_cl'][:8]}`."
    ))
    write("sources.md", "\n".join(
        f"- **{name}** · `{head}` over `{base}`"
        for name, (head, base) in pins["sources"].items()
    ) + f"\n- Shared funding vectors · SHA-256 `{pins['vector_sha256']}`")
    for diagram in ("contract-admission", "fork-handoff", "request-delivery"):
        (output / f"{diagram}.svg").write_bytes(blob("eips", f"assets/eip-8394/{diagram}.svg"))

    scheduled = pins["scheduled_reference"]
    for diagram, digest in scheduled["diagrams"].items():
        path = f"assets/eip-8394/{diagram}.svg"
        data = blob("eips", path, scheduled["diagram_source"])
        if hashlib.sha256(data).hexdigest() != digest or data != blob(
            "eips", path, scheduled["reviewed_eip"]
        ):
            raise ValueError(f"Scheduled reference diagram mismatch: {diagram}")
        (output / f"scheduled-{diagram}.svg").write_bytes(data)

    write("scheduled-eip.md", (
        f"Reviewed EIP text `{scheduled['reviewed_eip']}`. "
        f"The diagrams below use the identical SVG bytes from the sanitized "
        f"EIP source `{scheduled['diagram_source']}`."
    ))



if __name__ == "__main__":
    inputs, output = map(Path, sys.argv[1:])
    output.mkdir(parents=True, exist_ok=True)
    generate()
