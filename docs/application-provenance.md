# EntropyLab fidelity and version transparency

Status: core product requirement recorded from user direction, 2026-10-25. The release fetcher exists; the user-facing provenance screen and edge/update workflows below are not implemented yet.

## Non-negotiable boundary

RockOS is a platform for the actual upstream EntropyLab application, not a forked wallet UI or reimplementation of its business logic. Ship and execute the selected upstream application artifact byte-for-byte unchanged, including embedded JavaScript, WASM, assets and license notices. Do not split/rebundle the application, patch its UI, inject scripts/styles, override its functions or replace its cryptographic logic. If a runtime cannot support it, fix/select the runtime or seek an upstream change; do not silently modify the application.

Version selection, provenance display, update acquisition, integrity checks, browser lifecycle and operating-system policy belong outside EntropyLab. A separate RockOS launcher/status screen may surround the application lifecycle without modifying the page. Compatibility restrictions must be disclosed, not presented as unchanged application behavior.

## User-visible provenance

Before launching, and on demand through a separate RockOS surface, show:

- Channel: release or experimental edge; installed identity, not a marketing version alone.
- Upstream repository and exact artifact source URL.
- Release tag where applicable, full source commit, and whether the relationship between commit and artifact has actually been verified. Unknown/unverified is a valid explicit state; metadata alone is not proof.
- Expected artifact SHA-256, measured installed SHA-256, match/mismatch and when that measurement occurred. Display the full hash with a practical way to compare/copy it without exporting secrets.
- Manifest signature results, full signer fingerprints, and independent key-authentication status separately. Unsigned or unchecked must never be labelled signature-verified.
- Build provenance where applicable: upstream CI run/artifact identity or exact source/build recipe and inputs. Distinguish an upstream published binary from a locally built artifact.
- RockOS image/build identity and browser/runtime version separately from EntropyLab identity.

A hash match proves consistency with the expected bytes, not software safety or publisher identity. A checksum computed after downloading without a trusted expected value is a fingerprint, not authentication. A compromised OS can lie about displayed hashes; the screen is not a hardware root of trust. Retain an independently usable manifest so an external computer can verify the media/artifact.

## Release channel

Default to an explicitly selected tagged upstream release. Acquire the unchanged HTML and available upstream manifests/signatures, verify against recorded pins and explicit trust policy, and retain provenance with the installed version. Never resolve `latest` silently during image builds or launch.

Existing v1.0.0 evidence: pinned artifact digest and upstream manifest match; four signatures historically verified with release-provided keys. **2026-11-10 audit: that historical result is not current trust acceptance.** [Upstream's signing-key advisory](https://github.com/OogaBoogaX/entropylab/blob/rock/SECURITY.md#release-signing-keys) announces the 2026-10-30 revocation of MrHodlX primary key `64434EE48A96C38E78B7875F4E7E416EE17D237C` following signer-computer compromise and explicitly distrusts its v1.0.0 signature. With the public revocation imported, GnuPG reports three good signatures plus `REVKEYSIG`/`KEYREVOKED`; the existing required-signature verifier rejects this set. The HTML still matches its pin; no artifact tampering was established. Under operator decision D14, retain the current policy and reject this release for production while awaiting acceptable upstream replacement signing evidence. Public-data development may continue; no silent signer-set reduction or digest-only workaround is authorized. Independent acceptable-key authentication remains required; the separate source rebuild below does not resolve signer trust.

The component audit retained upstream tag/commit metadata and three Sigstore bundles. Subsequent cryptographic verification with pinned GitHub CLI2.103.3 passed for the exact HTML digest, source commit `c1037ba3a20d0c6db1b3265a7385b2944ce827e6`, expected `.github/workflows/ci-cd.yml@refs/heads/rock` certificate identity, GitHub Actions OIDC issuer and GitHub-hosted runner. The verifier validated a Rekor timestamp of2026-10-10T15:49:15Z. Altered-artifact, wrong-identity, wrong-source and wrong-issuer checks all rejected. The other two bundles verify for different source commits and are not accepted as pinned-source evidence. This establishes a cryptographically authenticated workflow provenance claim, not independent rebuild reproducibility, code safety or resolution of PGP revocation. Retained-bundle verification alone cannot establish present ownership of repository names. Evidence: `artifacts/provenance-audit-20261110/attestation-verification/verification-summary.json`, full verifier results and hashed trust-root metadata.

An independent offline build of pinned commit `c1037ba3a20d0c6db1b3265a7385b2944ce827e6` reproduced all three WASM binaries and their generated JavaScript modules byte-for-byte, then reproduced the complete 6,910,148-byte release HTML with SHA-256 `bdf048ebbf9286a3b18998f28e1cccef1f9f9a0284a880c1864875f903adeb8d`. Inputs include all 63 checksum-pinned Rust crates, ten platform-applicable npm archives, Rust 1.95.0, signed-snapshot Ubuntu clang 18.1.3, Node 22.23.2 and npm 11.17.0. The original upstream build scripts ran without source changes or npm lifecycle scripts; the original application and accepted images were not changed. This establishes source-to-artifact reproducibility for this application, not compiler bootstrap reproducibility, reproduction of the canonical OCI filesystem, application safety or signer trust. Evidence: `artifacts/provenance-audit-20261110/application-full-source-rebuild.json`, `application-html-rebuild.json`, `wasm-toolchain-preflight.json` and `application-dependency-audit.json`.

External notice evidence now accounts for the six shipped npm packages, four additional development/build npm packages and all 63 Rust crates, with build-only tools distinguished. The retained bundle includes exact notices, copyright-bearing source and supplemental CC0 text; 907 retained file entries passed size/SHA-256 verification. It is audit evidence, not yet a production-installed notice bundle or legal clearance. Remaining limits: `hex_lit 0.1.1` declares MITNFA but its exact archive lacks the author-specific full notice and the recorded upstream source was unavailable; no missing copyright year was invented. The LifeHash 1.0.0 reference is pinned in upstream fuzz inputs, not proven to be the original adaptation base. The custom root license conflicts with package metadata naming Unlicense. Unchanged standalone HTML does not itself acquire these external notices. Evidence: `application-notice-coverage.json`, `application-notice-integrity.json` and `application-notice-evidence/THIRD-PARTY-NOTICES.txt` under the same audit directory.

Component and PGP evidence: `artifacts/provenance-audit-20261110/application-source-audit.json` and `application-verifier-revocation-smoke.json`.

### External notice package follow-through — 2026-11-11

The offline generator produced two byte-identical archives, independently
verified against an exact input lock: 928 input files, 930 archive members,
SHA-256 `7200b559eb4de535428353905445f38f437f0b825fb207c3e132a35a5d7cf931`.
Evidence and deliverable:
`artifacts/provenance-followthrough-20261111/notices/entropylab-notices-a.tar`,
its checksum sidecar, `input-lock.json`, generator/verifier and
`verification.json`. Changing a notice byte and recomputing the outer checksum
still failed the independent member-hash verification. No HTML bytes changed;
this external audit/release-preparation archive is not installed in an image.

Pinned history supplies two earlier root MIT notices, retained conservatively:
initial commit `e5db27080c9e9ed829333a641b05b84eacdae2ab` credits Wicked;
`e0fd7ed1d4933e2e226ce4e68814388960bc8769` credits Mr. Hodl and Wicked.
`f2ef64e1f7b9bbbdd409862b98233c6482931a9f` introduces the custom license.
Those earlier grants do not establish permissions for all later contributions.
The historical `hex_lit` fork and exact crate still supply no author-specific
full MITNFA notice. LifeHash introduction/attribution commits identify the
adaptation and MIT/BSD-2-Clause-Patent attribution, but not its initial base
revision; the later fuzz-reference pin does not close that gap.

`UNRESOLVED-OBLIGATIONS.json` records these limits. The maintainer request draft
is **unsent**. Exact missing notices, contributor/relicensing scope and the
LifeHash base still require upstream clarification; legal clearance and
production approval remain false. Future application packaging should install
the separate notices under `/usr/share/doc/rockos-entropylab/<full-commit>/`
and bind their digest in the runtime manifest, without modifying EntropyLab.
The management payload does not carry the application and is not a substitute
installation location. D14's signer-policy hold remains unchanged.


## Edge candidate workflow

Edge is opt-in and visibly experimental, not equivalent to a release. "Most recent commit" means resolving the selected upstream branch at acquisition time, recording its full commit ID, then producing a fixed candidate with an exact artifact hash. Installed versions must not track a moving branch or auto-update during a wallet session.

First investigate upstream's actual artifact/build pipeline. If upstream publishes a complete HTML artifact attributable to the selected commit, prefer those unchanged bytes and retain available CI provenance. Do not assume a checked-in HTML file was rebuilt for the surrounding commit. If building is necessary, use the unmodified upstream source and documented build process, pin required inputs, and label the result **locally built from upstream commit**, not an upstream-signed release or a byte-identical release reproduction unless demonstrated. If provenance cannot establish what commit generated the artifact, reject the claimed association or explicitly leave it unverified; do not fabricate it from a footer/version string.

The exact artifact source, build route, trust policy and UI are open implementation decisions. No unsupported promise that every upstream commit has a downloadable single-file build.

## Offline acquisition and installation

Keep the production offline policy. Recommended initial architecture: a connected companion/development computer acquires and verifies a release/edge candidate, exports an update bundle, and the appliance imports and verifies it through the separately agreed transfer path. The appliance must not go online automatically to fetch edge code. A future explicitly network-enabled maintenance mode would require a separate user-approved threat-model decision.

Update bundles contain the unchanged application plus separate manifests and provenance evidence. Installation must recheck artifact bytes, enforce the selected authenticity policy, show old/new identities and trust differences, require explicit selection, and activate only outside an active wallet session. Retain a known-good version and recover safely from interrupted installation; detect intentional downgrades rather than confusing them with upgrades.

Recheck the selected installed artifact before launch. On mismatch, refuse to launch that artifact and show the failure; do not silently regenerate an expected checksum, download a substitute or choose another version. Protect the verified artifact from normal writes between verification and execution. This is integrity hygiene, not protection against a compromised privileged OS.

## Companion installer and advanced verification

See [docs/installer-cli.md](installer-cli.md) for the concrete V1 companion installation CLI (`rockos-install`) specification. In V1, `rockos-install` handles release/edge selection, normal and advanced SHA-256/PGP verification, and guarded flashing to SD cards or eMMC media; in-appliance offline delta updates (`P55`) are deferred to Post-V1.

Core requirements preserved by `rockos-install`:

- **Normal flow:** select a tagged release or opt-in commit-pinned experimental edge, show application and RockOS identities separately, run required hash/signature checks automatically, and perform guarded SD/eMMC installation with full readback.
- **Advanced mode** exposes the evidence and lets users repeat checks themselves:

- Show full expected and computed SHA-256 values, the source of the expected value, the exact file checked and verification time; accept an independently obtained expected hash for comparison.
- Inspect/export original manifests, detached signatures, public keys and full fingerprints. Run verification against a user-selected isolated keyring; never silently import publisher keys into the user's personal trust store.
- Distinguish cryptographically valid signatures, independently authenticated keys, missing signatures, unknown keys, expired/revoked keys and verification not performed. A key supplied inside the same bundle is not automatically a trust anchor.
- Offer copyable commands and exportable evidence so users can verify with independent tools outside the installer. State that local revocation information may be stale offline.
- Preserve a machine-readable verification report without private data. The screen must derive status from real checks, not bundled success claims.

Advanced mode adds visibility and control over explicit trust inputs; it is not a bypass for digest mismatches or silently weakened authenticity policy. Choosing an unsigned edge candidate must be explicitly distinguished from installing a verified signed release. The appliance independently rechecks imported bytes and required provenance rather than trusting the companion's report. Neither installer nor appliance should ever request a seed or private key.

Acceptance also requires actual normal/advanced UI workflows, independent command-line comparison of the same files, rejection of tampered bundles and a clear unsupported/unknown state where upstream provides insufficient evidence.

## Acceptance work

Tracked in PLAN.md as P17–P19 and P54–P55. Before closing them:

1. Verify an upstream release through the actual user-facing screen and independently compare installed bytes to its source artifact.
2. Resolve and install one real edge candidate, display exact provenance and its weaker/absent signature guarantees, and reproduce acquisition from the recorded identity.
3. Exercise wrong digest, missing/invalid signatures under the selected policy, source/artifact attribution gaps and stale/moving branch references. No misleading success states.
4. Exercise interrupted installation, explicit downgrade and rollback without replacing an active session's application.
5. Demonstrate that application bytes remain unchanged through packaging, installation and launch; no runtime page injection. Run the existing public-vector behavior checks afterward.
6. Verify all provenance/update controls on both supported display profiles and retain external verification instructions.
