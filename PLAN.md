# RockOS ODROID development plan

## Goal and completion contract

Build a reproducible, offline EntropyLab appliance for **ODROID-M1S Lite, RK3566, 2GB LPDDR4, 32GB eMMC**. Development may use Ubuntu/eMMC, SSH and LAN. Production must cold-boot independently from removable SD, launch the local application, avoid unintended persistent sensitive state, and have networking disabled. A development build is not an air-gapped or security-certified product.

Application baseline: EntropyLab v1.0.0, source commit `c1037ba3a20d0c6db1b3265a7385b2944ce827e6`, released HTML SHA-256 `bdf048ebbf9286a3b18998f28e1cccef1f9f9a0284a880c1864875f903adeb8d`. Use public test vectors only throughout development. Do not enter real wallet secrets through SSH, PiKVM, browser automation or logs.

## Status discipline for multiple agents

- `[ ]` pending, `[x]` complete. Mark blocked tasks explicitly in the work ledger; never check a box for a plausible implementation alone.
- Claim a task ID in the ledger before editing. Name owned paths and dependencies. One integrator owns shared configuration and commits.
- Each completion must record commit, exact verification command/scenario, result, and evidence location. Hardware claims require hardware evidence; compilation is not boot proof.
- Keep commits small and independently understandable. Never commit credentials, private keys, board dumps, downloaded applications, build trees, or sensitive runtime logs.
- Use branch/topic commits for overlapping work. Do not alter another agent's files without agreement. Read AGENTS.md and this plan when resuming.
- No destructive storage action without confirming the exact target and current authorization. Permission to install development Ubuntu does not authorize arbitrary subsequent eMMC overwrites.
- Update this plan as facts change. Preserve failed experiments and their actual symptoms without turning hypotheses into diagnoses.

## Established evidence (historical baseline; not new image acceptance)

- [x] B01 Vendor installer boots without SD, runs Linux 5.10.160, identifies Hardkernel ODROID-M1S and approximately 2GB RAM.
- [x] B02 Vendor installer establishes gigabit Ethernet with RTL8211F at `stmmac-1:00`; vendor RGMII MAC delays TX 0x4f / RX 0x2d. Do not combine these with PHY-internal delays blindly.
- [x] B03 Installer reads the entire PHY-adjusted Armbian image from SD with matching checksum. That image still produces no usable HDMI/network boot; failure stage remains unknown.
- [x] B04 User installed vendor Ubuntu Server on eMMC. SSH and sudo were exercised. Kernel package `5.10.0-odroid-arm64`, build 5.10.198-202504021340~focal, Ubuntu 20.04.6, approximately 1965MiB RAM.
- [x] B05 Working boot files, live DTB, diagnostics and first 16MiB eMMC reference bytes captured locally at `/home/agent/odroid-working-baseline-20261025-014446/`. Archive SHA-256 `6bab14fcba8de9b6317b7d64a98e4a49868026b0b1cb2676703b37596bf86a06`; prefix SHA-256 `c742b899b623fca243322f47bd2d41a00e2b68b26c0a265aa3d72e2417cac447`. Checksums matched remote copies; live DTB header/length validated. This is NOT a full recovery backup.

Working boot facts: 512MiB ext2 /boot, ext4 root, boot.scr loads kernel/initramfs/DTB and invokes booti; root UUID is embedded in script. Firmware command line identifies BL31 v1.44 and U-Boot `1e8c8a6913-04/07/2025`. This does not prove source provenance or that captured raw bytes can be transplanted to SD.

Prior mistakes to avoid: bare `sync` is not a dd operand (use conv=fsync); absence of HDMI and Ethernet does not locate a boot failure; a bootable SD loader can hang without eMMC fallback; historical M1S reports are not Lite validation. UART default is 1500000 baud, 8N1, no flow control; verify connector/voltage, never connect TX to GND.

## Phase 0 — repository, provenance and recovery

- [x] P00 Commit this plan, agent rules, README and ignore rules; push to dedicated repository.
- [x] P01 Implement pinned EntropyLab release fetch/verification; retain release manifests/signatures separately from runtime payload. Smoke real fetch, checksum mismatch rejection and isolated signature verification. Distinguish valid signature from independently authenticated signer identity.
- [x] P02 Inventory prior RockOS-Pi build and licensing; document what to reuse, what failed, and exact upstream source pins. Do not copy a failed profile wholesale.
- [x] P03 Produce a sanitized baseline manifest suitable for Git: hashes, versions, hardware identity, boot partition layout, source links. Keep full logs/dumps outside Git.
- [ ] P04 Establish SSH key access with restricted local permissions, test a second login before removing any old access, then coordinate changing default credentials. Never write passwords into scripts or Git.
- [ ] P05 Establish a recovery route before boot changes: preserve current installation externally or document and test vendor reinstall media; verify UART capture if available. Record exactly what recovery restores.

Gate: repository pushed, artifact provenance recorded, working eMMC remains usable, recovery limitations explicit.

## Phase 1 — prove application and graphics on vendor Ubuntu

Dependencies: P01, P02; P05 before boot/startup changes.

- [ ] P10 Inventory installed browsers/compositors, DRM devices, display modes, input devices, kernel modules and available package versions over SSH. Read-only first.
- [ ] P11 Select runtime using existing RockOS conventions: first assess Cog/WPE + Cage/Wayland; retain Chromium as comparison if required APIs are missing. Record actual versions, architecture availability, license and security-maintenance implications before committing to a stack.
- [ ] P12 Deploy verified HTML to a versioned development directory, with an unprivileged launcher and temporary profile/storage. Keep host network available for debugging; clearly label development mode. No browser --no-sandbox workaround.
- [ ] P13 Launch on physical HDMI, capture visual evidence, exercise keyboard/mouse and any required touch device. Check console/errors and WASM initialization. A headless pass does not satisfy HDMI acceptance.
- [ ] P14 Exercise public-vector BIP39/BIP32/address derivation, QR rendering, worker-backed functions, import/export paths and clear/end-session behavior. Define a bounded feature matrix from v1.0.0 documentation; do not claim every feature from one derivation.
- [ ] P15 Measure startup time, idle/peak RAM, CPU and memory pressure with normal workflows on 2GB. Record actual workloads and thresholds before optimization. Confirm no swap-based secret persistence in production design.
- [ ] P16 Run disconnected operation and observe network requests, not just navigator.onLine. Check file:// behavior for workers/WASM/downloads; if loopback serving is necessary, document why and bind only to loopback.

Gate: real app runs visibly on exact board with public vectors; dependencies and functional gaps enumerated; no kernel trimming yet.

## Phase 2 — reproducible minimal root filesystem

Dependencies: Phase 1 gate and P02.

- [ ] P20 Pin Buildroot/toolchain and all external sources; create BR2_EXTERNAL layout and explicit development/production profiles using established conventions.
- [ ] P21 Reproduce vendor kernel/DTB from attributable source/config where obtainable. Record firmware blobs and redistribution licenses. If exact reproduction is unavailable, preserve known-good binaries as explicitly hashed development inputs, not an unqualified reproducible release.
- [ ] P22 Package pinned HTML with integrity enforced at build time; include only runtime dependencies, fonts, compositor, browser and essential input/display support.
- [ ] P23 Implement unprivileged kiosk startup, appropriate device permissions, deterministic display selection, RAM-backed writable paths, clear crash behavior and development diagnostics. Avoid hiding startup failures in restart loops.
- [ ] P24 Build a filesystem artifact and boot it in a reversible development arrangement without replacing working eMMC blindly. Test app acceptance matrix again on minimal userspace.
- [ ] P25 Build from clean checkout and empty output directory; record tool versions, source hashes, build command, artifact hashes and licensing/SBOM manifest.

Gate: minimal userspace runs real app on hardware; build recipe reproducible in procedure; binary reproducibility measured separately.

## Phase 3 — independent SD boot

Dependencies: P05, working Phase 2 payload. Serial logging strongly preferred for early failures.

- [ ] P30 Document ROM -> DDR/TPL -> SPL -> U-Boot -> kernel/DTB/initramfs -> rootfs chain and offsets from actual selected sources. Separate boot firmware from Linux kernel.
- [ ] P31 Assemble coherent firmware/kernel/DTB baseline for Lite 2GB; avoid arbitrary vendor/mainline mixtures. Change one layer per experiment and retain rollback image.
- [ ] P32 Generate complete SD image with explicit partition layout, boot script and correct root identifier. Do not copy eMMC UUID into a new rootfs accidentally. Prevent production fallback from booting unrelated eMMC/network systems.
- [ ] P33 Implement guarded SD flashing/readback workflow that displays target identity, rejects mounted/system devices and requires explicit destructive confirmation. No hardcoded /dev/sde.
- [ ] P34 Cold-boot SD with UART log where possible and app HDMI evidence. Verify actual root device and loaded versions; retain boot-stage evidence on failures.
- [ ] P35 Exercise card-out fallback to development eMMC, repeated cold starts, multiple known-good cards and readback integrity. Record cycle counts and hardware/power setup.

Gate: complete SD image independently cold-boots to EntropyLab on this board, with reproducible build and proven rollback. Successful eMMC boot alone does not pass.

## Phase 4 — production policy and kernel minimization

Dependencies: Phase 3 gate. Resolve user decisions below before restricting intended I/O.

- [ ] P40 Define threat model: malicious media, physical access, browser compromise, entropy handling, persistence, PiKVM/SSH exposure and RAM-remanence limits. No claims of guaranteed secret erasure.
- [ ] P41 Enforce read-only system and RAM-backed browser state, caches, logs and temporary files; disable swap, core dumps and unintended crash/telemetry persistence. Explicit user exports are separately controlled.
- [ ] P42 Remove production SSH, debug shells, credentials, Ethernet/radio support as appropriate; verify outbound attempts fail and no listener remains. Keep dev profile unmistakably distinct.
- [ ] P43 Implement intended USB/input/export policy without breaking keyboards, touch or approved offline transfers. Disable unneeded automount and services.
- [ ] P44 Minimize kernel against working config in small groups: keep needed storage, DRM/display, input, filesystem, sandbox/seccomp/namespaces and WASM/browser prerequisites. Boot and rerun acceptance after each group; measure size/RAM improvements.
- [ ] P45 Validate power-loss/reboot behavior and absence of unintended disk residue using public canaries. Browser cleanup is not proof all RAM copies are erased.
- [ ] P46 Validate watchdog/reset before enabling; earlier M1S reports describe reset hangs. Do not assume watchdog safety.

Gate: production policy enforced and measured, app matrix passes, no dev backdoors, no unsupported security promises.

## Phase 5 — release and maintenance

- [ ] P50 Record cold boot, display/input, app vector, resource, offline, read-only, residue and power-loss evidence for exact release image hash.
- [ ] P51 Publish image, checksums, signed provenance, pinned source manifest, build instructions, licenses and recovery instructions. Keep production flashing instructions distinct from development commands.
- [ ] P52 Document supported board/display/card combinations and known limitations. Test on additional hardware before broad compatibility claims.
- [ ] P53 Define offline update/rollback process and browser/kernel/EntropyLab security review cadence; rebuilding old vendor kernel is not a long-term maintenance policy.

## Open decisions (do not block safe baseline work)

1. Production display: HDMI/PiKVM only initially; confirm whether Vu8S/DSI/touch support from prior project remains required.
2. Production data transfer: confirm QR-only versus explicitly enabled USB import/export; physical networking remains disabled by default.
3. Scope of application acceptance: baseline all advertised stations with public data, prioritize core entropy/key/address workflow first; enumerate unsupported features explicitly.
4. Default development recovery: preserve eMMC Ubuntu; no destructive changes without a target-specific checkpoint.

## Work ledger

| Task | Owner | Status | Paths / evidence | Dependencies |
|---|---|---|---|---|
| P00 | Integrator | complete | 6376f20; pushed main | none |
| P01 | ReleaseTooling + integrator verification | complete | 5be2286; real fetch and rejection smoke below | none |
| P02 | PriorBuildResearch + integrator | complete | 5be2286; docs/prior-build-review.md | none |
| P03 | Integrator | complete | 5be2286; config/vendor-baseline.json | B05 |
| P04 | Integrator | pending | Key-only SSH rejected; coordinate secure access setup | none |

## Evidence log

2026-10-25: Plan initialized from observed board sessions and preserved baseline. Historical B01-B05 evidence exists outside Git; it does not certify any new image.

2026-10-25, 5be2286: `python3 scripts/fetch_entropylab.py --gpg required` fetched the real v1.0.0 release, matched the pinned HTML digest and manifest, and verified all four signatures using an isolated GnuPG home. Keys were not independently authenticated; source commit was not rebuilt/verified.

2026-10-25, 5be2286: CLI smoke against temporary local fixtures passed for valid release; altered HTML, mismatching manifest, duplicate manifest entry, invalid signature and missing KEYS each failed nonzero and preserved previously published HTML. Temporary fixtures removed. `sha256sum` of both preserved baseline artifacts matched the historical digests recorded above.

2026-10-25: `git push -u origin main` succeeded for 6376f20 and 5be2286. Key-only SSH to the known development board reached authentication but was rejected. No board packages, startup files, credentials, storage or boot configuration changed. Next hardware task is secure SSH access followed by read-only runtime inventory (P04/P10); no UI smoke has occurred in this repository yet.
