# Fetch and verify EntropyLab

Run on the development computer, **not the ODROID**. Python 3 uses only its
standard library; signature verification additionally requires `gpg` on `PATH`.
The script downloads files but never runs the HTML, JavaScript, or WASM, launches
a browser, installs anything, or writes to the board.

## Current release trust blocker — 2026-11-10

[Upstream revoked MrHodlX's key](https://github.com/OogaBoogaX/entropylab/blob/rock/SECURITY.md#release-signing-keys)
`64434EE48A96C38E78B7875F4E7E416EE17D237C`, announced2026-10-30 after
signer-computer compromise, and explicitly says its v1.0.0 signature is
untrusted. Retained historical KEYS predates the revocation update: four
historical good signatures do not establish current acceptance.
The HTML still matches its pinned digest; this audit found no evidence of
artifact tampering. The other three signatures remain cryptographically
verifiable, but independent acceptable-key authentication is still open.

A host-only smoke invoking the actual `verify_signatures` function with
the retained manifest/signatures and public revocation confirmed rejection.
GnuPG's exit status alone is insufficient: it can return0 alongside
`REVKEYSIG`/`KEYREVOKED`; this verifier rejects the invalid status.
Keep that fail-closed behavior. The commands below document the existing
four-signer contract, not a presently accepted revocation-aware policy.
Do not use `--gpg skip` or an old local key fixture to bypass this blocker.
Changing the signer/trust policy requires an explicit decision supported by
independent authentication; application bytes and pins remain unchanged.

**Operator decision, 2026-11-10 (PLAN.md D14):** retain the current policy and
await acceptable upstream replacement signing evidence. This release remains
rejected for production; public-data development may continue. No required
signer is removed, and the independently reproduced application or verified
CI attestation is not substituted for acceptable signer authentication.

The 2026-11-11 external notice package is independently verified and
reproducible, but still carries unresolved upstream attribution/license
obligations. See [application provenance](application-provenance.md).
Notice packaging does not resolve the revoked-key blocker or authorize
production distribution; maintainer/vendor request drafts remain unsent.


```sh
python3 scripts/fetch_entropylab.py --gpg required
```

`config/entropylab-release.json` pins the upstream
[v1.0.0 release](https://github.com/OogaBoogaX/entropylab/releases/tag/v1.0.0),
source commit `c1037ba3a20d0c6db1b3265a7385b2944ce827e6`, and HTML SHA-256
`bdf048ebbf9286a3b18998f28e1cccef1f9f9a0284a880c1864875f903adeb8d`.
The upstream release API and published checksum manifest report this digest.
The source commit is recorded as provenance, **not independently checked by
this downloader**; this is not a source rebuild, tag-signature check, GitHub
attestation check, or code audit.

The exact release assets `entropylab.html`, `SHA256SUMS.txt`, `SHA256SUMS.asc`,
and `KEYS` are downloaded into a temporary staging directory. The script checks
both the repository-pinned digest and the manifest's entry for the HTML.
`--gpg required` imports the release keys into a fresh, private temporary GnuPG
home, disables user configuration and automatic key retrieval, verifies the
stacked detached manifest signatures, and requires the complete configured set
of four published primary fingerprints. Invalid, expired, revoked, missing, or
unexpected signers fail verification. No personal keyring is modified.

Success prints a JSON report including signing-key and primary-key fingerprints.
**The bundled keys and configured fingerprints come from the same upstream
release, not an independent authentication channel.** Valid signatures establish
consistency with those keys, not the real-world identity or trustworthiness of
the signers. Independently authenticate fingerprints before relying on signer
identity; never treat a successful download as proof that wallet software is safe.

After all requested checks succeed, the four assets are published under the
ignored `artifacts/entropylab/v1.0.0/` directory. The HTML is replaced last using
an atomic same-filesystem rename: an existing HTML remains intact on verification
failure and no partially downloaded HTML becomes the published application.
Sidecars are individually replaced, not a transaction covering the whole directory.
Failures exit nonzero and remove staging files. Keep the destination in a trusted,
local directory; this does not defend against other processes modifying files
on your development machine.

Signature checking must be selected explicitly. For digest-only inspection:

```sh
python3 scripts/fetch_entropylab.py --gpg skip
```

This still downloads all four assets and requires both digest checks, but the
JSON explicitly reports `gpg_verification: "explicitly_skipped"` with no verified
signers. Missing GnuPG or failed signatures never silently downgrade a
`--gpg required` invocation. Both modes report
`keys_independently_authenticated: false`.

## Local smoke commands

These are commands for the integrator to run; they are not evidence of a run.
First fetch with the required-signature command above. Then reuse those exact
bytes as local fixtures, without any network or browser:

```sh
python3 scripts/fetch_entropylab.py --gpg required \
  --base-url "file://$PWD/artifacts/entropylab/v1.0.0" \
  --output-dir artifacts/smoke/entropylab
python3 scripts/fetch_entropylab.py --gpg skip \
  --base-url "file://$PWD/artifacts/entropylab/v1.0.0" \
  --output-dir artifacts/smoke/digest-only
```

`--base-url` can also use `http://127.0.0.1:PORT` for a local fixture server;
non-loopback HTTP is rejected. The override changes only the asset location,
never the configured digest or required signer set. `--output-dir` must remain
inside the repository's ignored `artifacts/` tree. A fixture with altered HTML,
a mismatching/duplicate manifest entry, or a bad signature must fail; confirm
that a previously published HTML is unchanged after each failure. Do not use
real entropy, seed phrases, private keys, wallet backups, or raw board dumps as
fixtures, and do not commit downloaded artifacts.
