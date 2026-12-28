# eth-pqai repository guide

Use `sources.json` for the exact published inputs and `evidence-digests.json`
for historical fixture bindings. A component branch name helps locate source.
The parent Git link and manifest commit and tree identify the selected revision.

- Verify source updates with `python3 tools/verify.py sources` and check
  initialized worktrees with `python3 tools/verify.py sources --worktrees`.
- When changing an EL or CL patch, verify the exact base and result with
  `python3 tools/verify.py patches`. Keep one cumulative patch per component.
- Use the scheduled replay driver and its dependency manifest through the
  pinned replay-source submodule. Use the documented offline preparation
  command to verify the source objects, locks and generated modules.
- Build the book and deck with the documented pinned Pages command. Keep
  exact replay bindings separate from the current component checkout.
- Keep signed fixture archives, credentials, private databases, binaries
  and raw run logs outside this repository. The public harness may reference
  their identities and accept authorized local inputs explicitly.
- Attribute offline reference replay, client artifacts and live validation
  to their exact source and evidence. The source verifier does not run clients,
  start services or qualify production settings.
