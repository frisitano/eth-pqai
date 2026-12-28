# eth-pqai

This source set includes one patch each for the execution and consensus specs,
published mdBook and Slidev source, and exact references to the public component
sources. See [sources.json](sources.json) for the origin refs, commit IDs and trees.

## Component checkout

```sh
git submodule update --init --recursive
git submodule status --recursive
```

The parent pins the EIPs, runtime, typed model, documentation source, offline
producer, execution specs and consensus specs to exact commits. Plain submodule update checks
out those commits. Use `eth-pqai/main` to find candidate updates for review.
Both spec submodules already contain their respective applied patch trees.

The cumulative EL and CL patches are independent verification inputs.
Apply each patch only in a disposable checkout at its recorded clean base.
The pinned EL and CL submodules are ready for source inspection as checked out.

## Documentation inputs

The [book source](registry-protocol/book/src/SUMMARY.md) and
[Slidev source](registry-protocol/deck/slides.md) come from the publication
listed in the source map. The [public Pages build](registry-protocol/build-pages.sh) reads pinned public
Git objects. The historical walkthrough generator requires the separate
historical Git objects listed in [inputs.json](registry-protocol/inputs.json)
and the locked renderer dependencies. The public source refs identify the
published components; historical fixture revisions still require their own
access.

## Execution Specs

The EL pin carries native Bogota and Izar fork behavior and the t8n/EEST
source changes. The exact [source binding](sources.json) records the public
derivative, reviewed original, patch digest and clean upstream base.

To verify the EL patch, fetch the named source branch with two commits of
history, verify its exact tip and parent, then check out the clean base in a
disposable repository. Verify the base tree and patch SHA-256 before applying
with `git apply --index`. Compare `git write-tree` with the recorded result.

The CL patch represents full-parent cutoff source. The [historical fixture
bindings](evidence-digests.json) retain their original revisions. The current
EL and CL source pins do not establish a combined replay result.

## Verify the consensus-specs patch

From this directory, use Git and SHA-256 tooling. The commands use a
disposable checkout and verify the branch tip, its base, and the result of
applying the patch.

```sh
set -eu
root=$(pwd)
work=$(mktemp -d)
git clone --no-tags --depth 2 --single-branch --branch eth-pqai/main \
  https://github.com/frisitano/consensus-specs.git "$work/consensus-specs"
cd "$work/consensus-specs"
test "$(git rev-parse HEAD)" = 89620c75bcc83fcf9c19f790e9220bacf68e215b
test "$(git rev-parse HEAD^)" = b0ed6f5e2ab2394043b97d2c45f70fc1d4f79dc5
git checkout --detach b0ed6f5e2ab2394043b97d2c45f70fc1d4f79dc5
test "$(git rev-parse HEAD^{tree})" = ba4ec595de547e4175a635f6fa7cbe5a31f3af3f
patch="$root/patches/consensus-specs/consensus-specs-izar.patch"
printf '%s  %s\n' c8e8702152f3a4884b015b2a73c05f784ee81c67f17a241602ad78eadceb4de9 "$patch" \
  | shasum -a 256 -c -
git apply --index --check "$patch"
git apply --index "$patch"
test "$(git write-tree)" = 5a6d7045c562672646f3ac0f65548c14a69c509b
```

## Scope

The consensus patch covers the full-parent cutoff source. Running a signed
fixture also requires independently cleared and pinned execution input
records, fixture bytes and dependency environments. The producer source
ref alone supplies no fixture or replay result.

[Evidence digests](evidence-digests.json) identify the separate signed
fixture archives. Access to the archives and replay environments is required
for a fresh run.
