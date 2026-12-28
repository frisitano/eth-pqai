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

The CL patch represents full-parent cutoff source. The [historical fixture
bindings](evidence-digests.json) retain their original revisions. The current
EL and CL source pins do not establish a combined replay result.

## Verify a checkout

From the repository root with Git and Python 3.9 or newer:

```sh
python3 tools/verify.py sources
git submodule update --init --recursive
python3 tools/verify.py sources --worktrees
python3 tools/verify.py patches
```

The source check matches the Git links and submodule configuration to
`sources.json`. The worktree check also verifies commit and tree identities,
including optional Reth source, and rejects tracked modifications. The patch
check fetches only the exact public base commits into temporary repositories,
verifies patch SHA-256, and compares the applied trees with the manifest.
Use `patches execution-specs` or `patches consensus-specs` to verify one patch.

To validate a fixture archive supplied through an authorized channel, pass
its lane and local file. The verifier reads only the archive bytes and
does not extract or execute them.

```sh
python3 tools/verify.py fixture fresh-builder-signed-fixture-archive /path/to/archive
```

Build the public book and slides using the pinned documentation environment:

```sh
nix-shell registry-protocol/shell.nix --run 'bash registry-protocol/build-pages.sh _site /eth-pqai'
```

## Scheduled offline reference replay

The [scheduled replay driver](components/replay-source/examples/registry-deposit/offline/SCHEDULED-REPLAY.md)
comes from the pinned replay-source submodule. Its dependency manifest
identifies the exact EL, CL, and runtime revisions and lock digests.
[replay-pins.json](replay-pins.json) binds the driver, its dependency manifest,
and the recorded output identities. These historical replay sources are
separate from the current EL and CL submodule tips.

Check the source objects in authorized local Git repositories before
provisioning the two separate locked Python environments described in the
driver instructions.

```sh
python3 tools/verify.py replay-sources scheduled-reference \
  --execution-specs "$EELS_GIT" --consensus-specs "$CL_GIT" \
  --system-contracts "$RUNTIME_GIT"
```

Prepare the two environments in a fresh private directory outside the
checkout. Provide the pinned Python and uv from `replay-pins.json` and a
local package cache populated for the two reviewed locks. Preparation runs
offline, generates the CL reference modules, and checks their digests.

```sh
python3 tools/verify.py prepare-replay scheduled-reference \
  --execution-specs "$EELS_GIT" --consensus-specs "$CL_GIT" \
  --system-contracts "$RUNTIME_GIT" \
  --python "$PINNED_PYTHON" --uv "$PINNED_UV" --output "$REPLAY_WORK"
```

Run the checked-in driver with authorized local inputs and a fresh result
directory. The phased input and expected witness must be separate files.

```sh
driver=components/replay-source/examples/registry-deposit/offline/scheduled_native_replay.py
PYTHONPATH="$REPLAY_WORK/cl/tests/core/pyspec" "$REPLAY_WORK/cl/.venv/bin/python" "$driver" \
  --input "$PRIVATE_PHASED_INPUT" --expected-witness "$PRIVATE_EL_WITNESS" \
  --config "$REPLAY_WORK/cl/configs/minimal.yaml" --el-source "$REPLAY_WORK/el" \
  --el-python "$REPLAY_WORK/el/.venv/bin/python" --output "$REPLAY_WORK/result"
python3 tools/verify.py replay-outputs scheduled-reference "$REPLAY_WORK/result"
```

This profile uses the normal reference transitions and checks the observed
outputs against the recorded witnesses. The phased input and expected
witness are supplied separately. It requires no Engine endpoint or optional
execution client.

## Scope

The consensus patch covers the full-parent cutoff source. Running a signed
fixture also requires independently cleared and pinned execution input
records, fixture bytes and dependency environments. The producer source
ref alone supplies no fixture or replay result.

[Evidence digests](evidence-digests.json) identify the separate signed
fixture archives. Access to the archives and replay environments is required
for a fresh run.
