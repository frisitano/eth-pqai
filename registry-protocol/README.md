# Standalone registry and credential deposits

This package contains a detailed mdBook and a Slidev presentation. Both draw from the same generated excerpts, fixture tables and diagrams. Its build runs separately from the Marp catalogue and its Pages workflow.

## GitHub Pages

The public [mdBook](https://frisitano.github.io/eth-pqai/book/) and
[Slidev deck](https://frisitano.github.io/eth-pqai/slides/) build from
the published source pins in the repository source map.

```sh
nix-shell registry-protocol/shell.nix --run 'bash registry-protocol/build-pages.sh /path/to/output /eth-pqai'
```

## Build the historical walkthrough deck

1. Put Git repositories named `eips`, `system-contracts`, `ethlib`, `execution-specs` and `consensus-specs` under one input directory. Make the exact objects in [inputs.json](inputs.json) available in those repositories. The build reads blobs from those revisions using Git. It does not need checked-out branches or a remote connection to the source repositories. Obtain the objects from reviewed local copies if the commits are awaiting publication.
2. From the slides repository root, run the pinned shell and build. The output directory must be new.

   ```sh
   nix-shell registry-protocol/shell.nix --run \
     'bash registry-protocol/build.sh /path/to/inputs /path/to/output'
   ```

3. Serve the package at the root of a local HTTP server.

   ```sh
   python3 -m http.server 8000 --bind 127.0.0.1 --directory /path/to/output/site
   ```

   Open `http://127.0.0.1:8000/book/` for the book or `http://127.0.0.1:8000/slides/` for Slidev.

4. With the server running, verify chapter links, every desktop and portrait click state, and lazy module loading and recovery using a local Chromium executable.

   ```sh
   node /path/to/output/deck-src/check.mjs http://127.0.0.1:8000 /path/to/chromium
   ```

The Nix shell pins the build tools. pnpm installs the dependency graph from the committed lockfile. A cold install requires access to package caches or registries. The generator derives ABI and gas tables from the reviewed EIP blobs. It checks the displayed Izar CL container and list names against the reviewed consensus spec and checks the EIP container names against that spec. It checks the runtime bytecode sizes and digests, the shared vector digest, and the theorem count against the source objects. The remaining runtime and model counts in `inputs.json` come from the respective validation handoffs. Any update to those counts needs reviewed replay evidence at the new source revisions.

The walkthrough shows contiguous GEAS lines from the pinned registry and
deposit runtime. Each excerpt carries the source path, line range and commit.
On a narrow portrait screen the code and state explanation stack vertically.
Use Back, Forward and Reset on the code slides to inspect the illustrative states. These walkthroughs show exact source lines and describe control flow without running the EVM.

For archive review, extract the full ZIP into a new directory and serve its
root. Keep the extracted directory stable while the preview is open because the
entry page references content-hashed modules. If a lazy dependency fails once,
the deck reloads the same route once in the current tab. A persistent failure remains visible.
