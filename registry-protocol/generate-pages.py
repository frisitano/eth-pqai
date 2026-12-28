"""Generate the public reading view from exact, published Git objects."""

import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys

root, repos, book = map(Path, sys.argv[1:])
sources = json.loads((root / "sources.json").read_text())
out = book / "src/generated"
out.mkdir()
for name in ("eips", "runtime", "typed-model", "registry-eip", "registry-assembly"):
    pin = sources[name]
    repo = repos / name
    subprocess.run(["git", "init", "-q", repo], check=True)
    subprocess.run(["git", "-C", repo, "fetch", "-q", "--depth=1", "--no-tags",
                    pin["origin"], pin["commit"]], check=True)
    for revision, expected in (("FETCH_HEAD", pin["commit"]), ("FETCH_HEAD^{tree}", pin["tree"])):
        actual = subprocess.check_output(["git", "-C", repo, "rev-parse", revision], text=True).strip()
        if actual != expected:
            raise ValueError(f"Unexpected {name} {revision}")


def blob(name, path):
    return subprocess.check_output(["git", "-C", repos / name, "show",
                                    f"{sources[name]['commit']}:{path}"])


def write(name, content):
    (out / name).write_text(content.rstrip() + "\n", encoding="utf-8")


def fenced(text, language):
    fence = "`" * max(3, 1 + max(map(len, re.findall(r"`+", text)), default=0))
    return f"{fence}{language}\n{text.rstrip()}\n{fence}"


def local_eip_image(match, component):
    target, separator, fragment = match[2].partition("#")
    if not target.startswith("../assets/"):
        return match[0]
    asset = PurePosixPath(target.removeprefix("../"))
    if ".." in asset.parts:
        raise ValueError(f"Invalid relative EIP image path: {target}")
    local = PurePosixPath("eip-images", component) / asset.relative_to("assets")
    destination = out / local
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(blob(component, asset.as_posix()))
    return f"{match[1]}(generated/{local.as_posix()}{separator}{fragment})"


def eip_links(match):
    target = match[1]
    path, separator, anchor = target.partition("#")
    if path == "./eip-key-value-registry.md":
        return f"](eip-key-value-registry.md{separator}{anchor})"
    if re.fullmatch(r"\./eip-\d+\.md", path):
        if path == "./eip-8394.md":
            return f"](eip-8394.md{separator}{anchor})"
        return f"](https://eips.ethereum.org/EIPS/{Path(path).stem}{separator}{anchor})"
    if path.startswith("../"):
        revision = sources["eips"]["commit"]
        return f"](https://github.com/frisitano/EIPs/blob/{revision}/{path[3:]}{separator}{anchor})"
    return match[0]


inputs = json.loads((root / "registry-protocol/inputs.json").read_text())
scheduled = inputs["scheduled_reference"]
revision = sources["eips"]["commit"]
if scheduled["diagram_source"] != revision:
    raise ValueError("Scheduled reference diagram pin does not match EIPs")
for diagram in ("fork-handoff", "builder-delivery"):
    data = blob("eips", f"assets/eip-8394/{diagram}.svg")
    if hashlib.sha256(data).hexdigest() != scheduled["diagrams"][diagram]:
        raise ValueError(f"Scheduled reference diagram digest mismatch: {diagram}")
    (out / f"scheduled-{diagram}.svg").write_bytes(data)
write("scheduled-eip.md", f"Read [the published EIP and diagrams]"
      f"(https://github.com/frisitano/EIPs/blob/{revision}/EIPS/eip-8394.md).")


for draft, key, header in (
    ("eip-key-value-registry", "registry", "| Signature | Selector |"),
    ("eip-8394", "deposit", "| Tag | Operation |"),
):
    component = "registry-eip" if key == "registry" else "eips"
    source_path = "EIPS/eip-draft_system_registry.md" if key == "registry" else f"EIPS/{draft}.md"
    _, metadata, body = blob(component, source_path).decode().split("---\n", 2)
    body = re.sub(r"(!\[[^\]\n]*\])\(([^)\s]+)\)",
                  lambda match: local_eip_image(match, component), body)
    body = re.sub(r"\]\(([^)\s]+)\)", eip_links, body)
    revision = sources[component]["commit"]
    author = next((line.removeprefix("author: ") for line in metadata.splitlines()
                   if line.startswith("author: ")), "")
    write(f"{draft}-body.md", f"`{component}@{revision}:{source_path}`\n\n"
          f"{author}\n\n{body.strip()}")
    rows = body.splitlines()
    start = next(i for i, line in enumerate(rows) if line.startswith(header))
    end = next(i for i in range(start + 1, len(rows)) if not rows[i].startswith("|"))
    write(f"current-{key}-abi.md", "\n".join(rows[start:end]))

files = {
    "contract-registry-runtime": ("registry-assembly", "src/pq_registry/main.eas"),
    "contract-registry-constructor": ("registry-assembly", "src/pq_registry/ctor.eas"),
    "contract-deposit-runtime": ("runtime", "evm/deposit/main.eas"),
    "contract-deposit-constructor": ("runtime", "evm/deposit/ctor.eas"),
    "contract-registry-python": ("runtime", "src/system_contracts/drafts/registry/registry.py"),
    "contract-deposit-python": ("runtime", "src/system_contracts/drafts/validators/deposit.py"),
    "ethlib-registry": ("typed-model", "EthLib/Execution/RegistryDeposit/Registry.lean"),
    "ethlib-deposit": ("typed-model", "EthLib/Execution/RegistryDeposit/Deposit.lean"),
    "ethlib-handoff": ("typed-model", "EthLib/Execution/RegistryDeposit/Handoff.lean"),
    "ethlib-properties": ("typed-model", "EthLib/Execution/Proofs/RegistryDeposit/Properties.lean"),
}
for name, (component, path) in files.items():
    revision = sources[component]["commit"]
    language = {".py": "python", ".lean": "lean"}.get(Path(path).suffix, "text")
    write(f"{name}.md", f"`{component}@{revision}:{path}`\n\n" +
          fenced(blob(component, path).decode(), language))

for component in ("execution-specs", "consensus-specs"):
    pin = sources[component]
    patch = (root / pin["patch"]).read_bytes()
    if hashlib.sha256(patch).hexdigest() != pin["sha256"]:
        raise ValueError(f"Patch digest mismatch: {component}")
    name = f"{component}.patch"
    (out / name).write_bytes(patch)
    display = ((book / "src/el-protocol-view.diff").read_text()
               if component == "execution-specs" else patch.decode())
    note = ("The reading diff shows native Bogota and Izar fork logic. The full checkout patch "
            "also carries Izar scaffolding, t8n/EEST tooling and tests."
            if component == "execution-specs" else "The patch covers the full-parent cutoff source.")
    write(f"{component}-patches.md", f"{note}\n\n[Download patch](generated/{name})\n\n"
          + fenced(display, "diff"))
