# RockOS ODROID development plan

## Goal and completion contract

Build a reproducible, offline EntropyLab appliance for **ODROID-M1S Lite, RK3566, 2GB LPDDR4, 32GB eMMC**. Development may use Ubuntu/eMMC, SSH and LAN. Independent SD boot remains a development/recovery deliverable; production OS storage (SD or eMMC) is an open decision, not a presumed security property. Production must launch the local application, avoid unintended persistent sensitive state, and have networking disabled. The selected display is the Waveshare 7inch HDMI LCD (C), 1024×600, with USB capacitive touch. Vu8S is deferred, not a release requirement. A development build is not an air-gapped or security-certified product.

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

- [x] P10 Inventory installed browsers/compositors, DRM devices, display modes, input devices, kernel modules and available package versions over SSH. Read-only inventory completed before package installation; see docs/vendor-runtime-smoke.md.
- [ ] P11 Select runtime using existing RockOS conventions: first assess Cog/WPE + Cage/Wayland; retain Chromium as comparison if required APIs are missing. Record actual versions, architecture availability, license and security-maintenance implications before committing to a stack.
- [x] P12 Deploy verified HTML to a versioned development directory, with unprivileged browser execution and temporary profile/storage. Manual sudo launcher manages privileged Xorg/session lifecycle; no browser sandbox bypass. Network-enabled development warning and per-launch hash verification implemented. See docs/development-launcher.md.
- [ ] P13 Launch on physical HDMI, capture visual evidence, exercise keyboard/mouse and any required touch device. Check console/errors and WASM initialization. A headless pass does not satisfy HDMI acceptance.
- [ ] P14 Exercise public-vector BIP39/BIP32/address derivation, QR rendering, worker-backed functions, import/export paths and clear/end-session behavior. Define a bounded feature matrix from v1.0.0 documentation; do not claim every feature from one derivation.
- [ ] P15 Measure startup time, idle/peak RAM, CPU and memory pressure with normal workflows on 2GB. Record actual workloads and thresholds before optimization. Confirm no swap-based secret persistence in production design.
- [ ] P16 Run disconnected operation and observe network requests, not just navigator.onLine. Check file:// behavior for workers/WASM/downloads; if loopback serving is necessary, document why and bind only to loopback.
- [ ] P17 Establish the immutable application provenance contract and source-to-artifact attribution for release and edge candidates. Requirements: docs/application-provenance.md. Investigate upstream's actual build/CI assets before promising arbitrary-commit builds.
- [ ] P18 Implement separate RockOS version/provenance surface showing full expected/measured hashes, exact source identity, signature results and key-authentication limits without modifying or injecting into EntropyLab.
- [ ] P19 Verify selected artifact before launch, reject mismatches and preserve unchanged bytes through packaging/installation/execution. Exercise real release and edge candidates, explicit unknown provenance, and independent external verification.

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
- [ ] P54 Implement companion installer with release/experimental-edge selection and normal/advanced verification views. Advanced mode exposes hashes, manifests, signatures, fingerprints, independent trust inputs and reproducible external verification commands; no silent verification bypass.
- [ ] P55 Implement offline update bundles with appliance-side verification, explicit version activation outside wallet sessions, interrupted-install recovery and known-good rollback. Prove unchanged upstream bytes and user-visible provenance end to end on the selected HDMI display.
- [ ] P56 Add a custom RockOS splash and clean browser-loading handoff after boot reliability, runtime selection and hardening are settled. Prefer a static logo and consistent background with no artificial delay; keep diagnostics accessible and failures visible. Linux startup and a separate RockOS loading surface are the baseline scope; replacing the earliest Hardkernel bootloader logo depends on the selected boot stack and recovery gate. Do not modify EntropyLab or promise coverage before HDMI initializes. Verify the complete visual handoff on the final image/display.

## Decisions and open questions

This is the canonical decision register. Agents must update the status, rationale and linked acceptance tasks when resolving a question; do not silently convert a preference into a requirement. Decisions recorded 2026-10-25 reflect the user's approval of the display and separate-media recommendation. Integrator owns this register; hardware-dependent questions require measured evidence before closure.

### Agreed direction

- **D01 — HDMI display (supersedes dual-profile direction, 2026-10-26):** use the already-owned Waveshare 7inch HDMI LCD (C), 1024×600 IPS, HDMI video plus micro-USB capacitive touch/power. USB controller identifies as WaveShare WS170120 (`0eef:0005`); exact PCB revision is not recorded. User confirmed visible EntropyLab, external keyboard input and touch after a temporary driver correction. Vu8S remains an unsuccessful historical experiment, not an active support/release requirement. Apply P13/P14/P50 to HDMI; full touch/keyboard workflow acceptance remains pending. See [HDMI display baseline](docs/hdmi-display.md).
- **D02 — Separate system and transfer media:** do not use a partition on the boot SD as the normal transfer channel. Separate partitions are not a security boundary when another computer can access the entire card. SD-based transfers remain a candidate, not a completed feature.
- **D03 — Preserve development baseline:** retain working eMMC Ubuntu. Independent SD boot remains a development/recovery deliverable (P30–P35), not a final production-medium decision. No further eMMC overwrite is authorized by this direction.
- **D04 — Production posture:** read-only system, volatile runtime state, no networking; do not assume either SD or eMMC inherently provides boot integrity or hardware write protection. Do not remove a running system's boot SD; RAM-only operation is not planned.
- **D05 — Unmodified upstream EntropyLab is a core product invariant:** preserve the exact selected upstream application artifact, UI and business logic. No repackaging or runtime injection into the page. RockOS versioning/verification controls live separately. See [application provenance contract](docs/application-provenance.md).
- **D06 — Transparent version selection and companion installer direction:** default tagged releases, opt-in commit-pinned edge candidates, full hashes and honest signature/trust reporting. A companion installer provides normal and advanced self-verification workflows; production stays offline. UI/toolkit/platform scope and exact upstream edge artifact route remain open.
- **D07 — Final branding polish (2026-10-28):** custom RockOS splash approved for late-stage polish (P56), not a reason to change the current working boot stack. Preserve diagnostic access and unchanged application bytes.

### Open decision register

| ID | Question / candidates | Evidence needed to close | Due before |
|---|---|---|---|
| Q01 | Production OS: eMMC + separate transfer media, or SD + dedicated USB SD reader? | Compare boot integrity, recovery, physical access, update procedure and actual board behavior. Do not select on removability alone. | Production storage implementation, P41/P43 |
| Q02 | How to address SD boot priority if eMMC is selected? | Determine whether an enforceable boot policy exists; test inserted transfer media at cold boot/reboot using controlled public fixtures. A later U-Boot setting may not control ROM loader selection. If no enforceable protection exists, explicitly accept the residual risk or choose a different transfer path. | Q01 closure and P40 |
| Q03 | Transfer interface: onboard SD or USB SD reader; is QR also needed? | Validate chosen reader/slot and insertion/removal behavior. Define explicit import/export actions, read-only imports, controlled export writes and no autorun/unrestricted automount. | P43 |
| Q04 | Which data may leave the appliance, and may secret-bearing exports be enabled? | Separate watch-only/public data and transactions from seed/private-key backups. Agree explicit user policy and warnings. Deleted flash files are not guaranteed erased; moving secrets to an online computer defeats their isolation. | P14 acceptance matrix and P43 |
| Q05 | Reboot-stable HDMI touch and complete input workflow acceptance? | Selected hardware is Waveshare 7inch HDMI LCD (C), WS170120 USB touch. Verify persistent HID driver selection, physical touch after reboot, mapping, scrolling and on-screen keyboard workflows. Vu8S is deferred. | P13 and P50 |
| Q06 | Full EntropyLab acceptance matrix and unsupported features? | Enumerate advertised v1.0.0 workflows with public test data; prioritize entropy/key/address workflows first, then record remaining coverage explicitly. | Phase 1 gate |
| Q07 | Recovery completeness and production update/rollback procedure? | Existing boot archive and 16MiB prefix are not a full backup. Prove recovery route before boot changes, and later verify update integrity and rollback for the chosen medium. | P05 and P53 |
| Q08 | How does upstream produce an artifact for a particular edge commit? | Inspect real CI/build provenance; distinguish upstream published bytes from local builds and refuse invented commit associations. | P17/P54 |
| Q09 | Which signing keys/trust policy and unsigned-edge rules should ship? | Independently authenticate fingerprints where possible; define unknown, missing, expired/revoked and offline-stale evidence behavior. A bundled key alone is not authenticated identity. | P18/P54/P55 |
| Q10 | Companion installer platforms, UI and scope? | Choose supported desktop systems and toolkit; decide application-bundle preparation versus separately authorized OS-media flashing. Preserve independent command-line verification and no secret handling. | P54 implementation |

Safe baseline acquisition and read-only runtime inventory do not wait for these decisions. Production release does.

## Work ledger

| Task | Owner | Status | Paths / evidence | Dependencies |
|---|---|---|---|---|
| P00 | Integrator | complete | 6376f20; pushed main | none |
| P01 | ReleaseTooling + integrator verification | complete | 5be2286; real fetch and rejection smoke below | none |
| P02 | PriorBuildResearch + integrator | complete | 5be2286; docs/prior-build-review.md | none |
| P03 | Integrator | complete | 5be2286; config/vendor-baseline.json | B05 |
| P04 | Integrator | partial | Dedicated key installed; independent BatchMode login passed; default-password rotation pending operator coordination | none |
| P10 | Integrator | complete | docs/vendor-runtime-smoke.md; native read-only inventory | P04 access |
| P11 | Integrator | in progress; Chromium preferred for continued qualification, not production-selected | docs/vendor-runtime-smoke.md: native chooser, bounded functional checks, stock physical interaction and hash-specific keyboard physical checklist passed. Larger 100/1,000-input PSBTs and four-worker finite search completed without cgroup limit failures; session high-water 334.22 MiB. Keyboard rebuild discrepancy bounded to commit labels/cache token; deterministic new hash received native keypad smoke. WPE retains lower measured resource use but chooser/query/touch-click gaps. Confinement, full workflow coverage and application nonce-verdict correction remain open. No permanent switch; Firefox restored. | P10 |
| P12 | Integrator | complete (development) | scripts/rockos-dev installed; versioned root-owned HTML/pin, fresh RAM profile, unprivileged browser; native start/stop/restart and tamper-rejection smoke passed | P01; temporary Firefox runtime |
| P13 | Integrator | partial; Firefox and WPE physical input verified | Persistent HDMI/HID binding survived reboot in Firefox. Operator passed direct WPE touch, external-keyboard acknowledgement, scrolling/control interaction and warning readability. Split compositor/browser isolation repaired hotplug: synthetic attach/remove/reattach and operator physical USB unplug/replug both passed without restarting Cage. See docs/vendor-runtime-smoke.md. | P12 |
| P13 Firefox scrolling repair | Integrator | complete (development physical acceptance) | Operator 2026-10-29 confirmed warning acknowledgement, main-content finger scrolling without text selection, and normal control taps all passed with restored Firefox (`MOZ_USE_XINPUT2=1`). See docs/vendor-runtime-smoke.md. Does not qualify Chromium or the experimental keyboard fork. | P12; operator panel test |
| P13/P14 Chromium physical acceptance | Integrator | complete (bounded development checklist) | Operator 2026-10-29 passed acknowledgement, main-content scrolling, controls, native chooser cancellation, public PSBT selection and End Session; described very smooth experience and good scrolling. Candidate exited successfully and runtime directory was absent; Firefox services/hashes/display restored and verified. Does not qualify experimental keyboard or production confinement. | P11 comparison; operator panel test |
| P14 | Integrator | partial; Chromium native import comparison passed | docs/vendor-runtime-smoke.md: WPE public BIP84 derivation/QR, downloads, bounded worker search and whole-session cleanup verified, but its diagnostic launcher supplies no chooser. Chromium imported the public binary PSBT through a native GTK dialog and displayed the expected 42,000-sat claimed input, 40,000-sat output and 2,000-sat unverified fee. This does not close WPE import acceptance, restricted-media access, independent QR decode or the broader feature matrix. | P13 |
| P13 experimental comparison | Integrator | bounded physical checklist passed; deterministic new build smoke passed | Operator passed full bounded keyboard checklist for retained HTML SHA-256 f47cf4beafac80407ff43b545725b2745ee35224e3bf5f831b390f8f3fef9d04. Two branch-tip builds at 3a442354c3028a1bc6b78866b67b88a525e8ab36 produced SHA-256 83ebd32736e9370c348ad3dd17f267da651d1973509c0fe9ee0723e9bf4856f6; only commit labels and service-worker cache token differ from retained HTML. New hash passed native injected-touch wrong-digit/backspace/correct-digit/confirmation and End Session smoke, not repeat operator/full-suite acceptance. See docs/vendor-runtime-smoke.md. Stock Firefox restored; staging removed. | Stock HDMI baseline; operator panel test |
| P15 | Integrator | partial; CPU-rendered fresh-session checkpoints improved | docs/vendor-runtime-smoke.md: both acceleration features disabled; three sessions showed content at 5 seconds, warning at 15 seconds and synthetic-input acknowledgement at 16 seconds. One separate 60-second sample: 154,513,408 bytes, web-process CPU 8.18 seconds. Not cold-boot, exact interactive timing, sustained workload or peak-memory acceptance. | P12; P11 comparison |
| P15 Chromium comparison | Integrator | measured fresh-session checkpoints; not runtime acceptance | docs/vendor-runtime-smoke.md: three trials showed content at 5 seconds and fully rendered warning at 15/60 seconds; 60-second MemoryCurrent 231,370,752–232,136,704 bytes. Post-import sample 284,831,744 bytes. Not cold boot, exact interactive timing, CPU/peak-memory measurement or physical Chromium acceptance. | P11 comparison |
| P15 Chromium larger workloads | Integrator | bounded measurements complete; not production acceptance | docs/vendor-runtime-smoke.md: 100/1,000-input public PSBT post-import cgroup memory 265.68/300.25 MiB; 1,000-candidate four-worker passphrase search completed, post-run 292.59 MiB, session high-water 334.22 MiB, all sampled memory.failcnt=0. CPU windows documented, not precise throughput benchmarks. No sustained soak or matched larger WPE run. Firefox restored and verified. | P11 comparison; operator request 2026-10-29 |
| P11/P14 dual-artifact compatibility | Integrator | partial; Chromium bounded physical checks passed; WPE fork input failure; runtime selection withheld | docs/vendor-runtime-smoke.md: unchanged release exercised PSBT editing, clipboard, BIP85, silent-payment and multisig receive paths with independent QR/BIP85/multisig checks. Fixed fork hash f47cf4be…: WPE numeric touch digits/Hide fail and MiniBrowser strips opt-in query; Chromium synthetic checks and subsequent operator physical keyboard checklist passed. Deterministic branch-tip rebuild differs only in commit labels/cache token and received separate keypad smoke. Full workflow matrix and production gates remain open. Firefox restored; pinned release unchanged. | P11 comparison; operator request 2026-10-28 |
| P11/P15 matched workload and input diagnosis | Integrator | bounded comparison complete; runtime selection withheld | docs/vendor-runtime-smoke.md: identical public PSBT decode/edit; WPE/Chromium post-edit memory 178.5/243.7 MiB, session high-water 185.8/287.4 MiB. CPU windows favor WPE but are not throughput benchmarks. Separate native diagnostic isolates cancelled-pointerdown click suppression in WPE (click counts 1/0/1 vs Chromium 1/1/1). Unchanged fork requires runtime-level correction plus chooser/query support; no verified engine fix. Firefox restored, hashes/services/display verified, temporary diagnostic removed. Full workload/physical qualification remains open. | Operator authorization 2026-10-28 |
| P14 Chromium functional qualification | Integrator | blocked acceptance; bounded native run complete | docs/vendor-runtime-smoke.md and docs/nonce-reuse-20261028.png: independently valid same-key/same-nonce pair produces contradictory reused/no-repeated-nonce verdicts in unchanged v1.0.0. Valid RFC6979 and tampered-signature controls, history round-trip, malformed import/cancel/recovery, public wallet downloads and masked passphrase edit/reveal/clear exercised. Journal is explicitly held back in pinned navigation, not an available qualification workflow; inspection is not signing. Candidate End Session removed runtime; corrected Firefox restored with hashes/services/HDMI verified. Physical touch and broader production acceptance remain open. | Upstream application correction and separately pinned artifact qualification; operator authorization 2026-10-28 |
| P56 | Integrator | pending; late-stage polish approved | Static RockOS splash, consistent background and separate application-loading handoff; no artificial delay, hidden failures or EntropyLab modifications. Earliest bootloader logo conditional on selected boot stack. | Boot reliability, runtime selection, hardening and recovery gate |
| P16 | Integrator | partial; disconnected native workflows traced | docs/vendor-runtime-smoke.md: unchanged file:// derivation, QR, downloads and worker search succeeded; 143 network trace files contained no AF_INET/AF_INET6 calls. End Session stopped candidate and removed its runtime directory. Full workflow and production network-policy acceptance remain open; Firefox restored and hashes verified. | P11 candidate |
| P42/P44 inventory | Integrator | read-only inventory complete; implementation pending | docs/vendor-runtime-smoke.md: ModemManager enabled/active, radio kernel/module support and broad firmware installed, no radios enumerated. Exclude unused components in production; no development baseline removal. | Production gates remain unchanged |

## Evidence log

2026-10-25: Plan initialized from observed board sessions and preserved baseline. Historical B01-B05 evidence exists outside Git; it does not certify any new image.

2026-10-25, 5be2286: `python3 scripts/fetch_entropylab.py --gpg required` fetched the real v1.0.0 release, matched the pinned HTML digest and manifest, and verified all four signatures using an isolated GnuPG home. Keys were not independently authenticated; source commit was not rebuilt/verified.

2026-10-25, 5be2286: CLI smoke against temporary local fixtures passed for valid release; altered HTML, mismatching manifest, duplicate manifest entry, invalid signature and missing KEYS each failed nonzero and preserved previously published HTML. Temporary fixtures removed. `sha256sum` of both preserved baseline artifacts matched the historical digests recorded above.

2026-10-25: `git push -u origin main` succeeded for 6376f20 and 5be2286. Key-only SSH to the known development board reached authentication but was rejected. No board packages, startup files, credentials, storage or boot configuration changed. Next hardware task is secure SSH access followed by read-only runtime inventory (P04/P10); no UI smoke has occurred in this repository yet.

2026-10-25, native runtime milestone: dedicated SSH key access and initial read-only inventory succeeded. Installed development Firefox/Xorg/Openbox packages without replacing the kernel or enabling kiosk startup. Verified release ran on the board, public BIP84 addresses matched, and QR rendered. Live X surface evidence is retained under ignored artifacts/board-smoke-20261025/. Independent PiKVM/video and physical input verification remain pending. After End Session exposed Firefox's first-run Privacy Notice tab, stopped all transient browser/display services and removed their RAM session directory. Packages and dedicated access key remain. Full evidence, security limits and reproduction procedure: [vendor runtime smoke](docs/vendor-runtime-smoke.md). P04 and P11–P16 are not fully accepted.

2026-10-25, restartable development launcher: installed `sudo rockos-dev start|stop|status` and root-owned v1.0.0 artifact/pin. Native start and fresh-profile restart rendered EntropyLab's warning screen on the live 1280x720 display surface. Duplicate start refused without replacing the running session; stop removed session directory; a profile canary did not survive restart. Deliberately modified installed HTML was refused before display startup; pristine bytes restored and both installed/runtime hashes verified. Temporary installation/tamper staging and old manual-session files removed. Final clean session left running for the user. No reboot, firmware/kernel change or boot autostart enabled. Actual reboot recovery remains unexercised; persistent installation and restart from absent runtime state were exercised. Screenshot: ignored artifacts/launcher-smoke-20261025/restarted.png. Full usage/limits: [development launcher](docs/development-launcher.md).

2026-10-25, experimental touchscreen fork: ported the newer local `95cd549` keyboard onto exact upstream v1.0.0 (`c1037ba3a20d0c6db1b3265a7385b2944ce827e6`) in a separate `entropylab-osk-v1` worktree. PR #504's old diff did not represent the latest local fork. Replaced field-ID/layout exceptions with semantic field metadata; preserved specialized keyboard ownership and added dynamic editing/validation regressions. Built HTML SHA-256 `9050a36c342d3c22a5415afa168e8f235909b50baa8cf5cf356baf9cf0a63601`. Workstation Chromium smoke exercised path editing, passphrase exclusion and multisig input validation; light/dark/narrow screenshots in ignored `artifacts/osk-v1-review-20261025/`. Focused browser regression passed initially but subsequent runs encountered compositor/touch CDP timeouts; final-tree regression is not certified green. Full suite: 2,227 passed, 6 failed, 10 skipped; four brittle markup assertions removed, affected 97-test file then passed; hosted/offline browser report timeout remains unresolved. Full details and field contract: fork `docs/kiosk-keyboard.md`. No board changes or replacement of the stock pinned launcher/artifact. UI changes uncommitted/unpublished pending hardware review; this experimental fork does not change the production upstream-fidelity requirement.

2026-10-25, user-authorized fork publication before hardware review: committed experimental keyboard source, tests and evidence as `39f6ec0` and pushed only to `doggyballs/entropylab`, branch `osk-v1-durable`. Post-commit `npm run build` passed (6,920,382-byte HTML); generated HTML excluded from the commit. Updated the experimental notice to avoid describing committed source as uncommitted. Earlier artifact digest above is historical, not the new build digest. No upstream PR opened/reopened, no upstream push, and no ODROID deployment. Physical validation and recorded browser-suite timeouts remain unresolved.

2026-10-26, user-authorized Vu8S activation (P13, still partial): preserved `/boot/config.ini` as `/boot/config.ini.before-vu8s-20261026` and added only `display_vu8s` to the generic overlay list, retaining `i2c0 i2c1 spi0`. Reboot succeeded and SSH returned with a new boot identity. Vendor kernel `5.10.0-odroid-arm64` enumerates `card0-DSI-1` as connected with mode `800x1280`; DSI bind/link initialization completed. Physical picture is not independently confirmed. Touch is not working at driver enumeration: `Goodix-TS 2-005d` reports two I2C test failures and `I2C communication failure: -6`; no touchscreen appears in `/proc/bus/input/devices`. Hardware seating/power and touch recovery remain unverified; do not claim touch acceptance. EntropyLab artifact and launcher unchanged. HDMI rollback over SSH: `sudo cp /boot/config.ini.before-vu8s-20261026 /boot/config.ini && sudo reboot`.

2026-10-26, HDMI cutover authorized: user selected existing Waveshare 7inch HDMI LCD (C), 1024×600, instead of further Vu8S integration. Restored HDMI configuration worked without additional mode settings; user confirmed picture, EntropyLab appearance and external USB keyboard input. Touch controller WS170120 (`0eef:0005`) initially bound to vendor `dwav_usb_mt`, which identifies it as ODROID VU7. Direct `usbhid` binding failed because the vendor HID ignore table excludes this ID. Temporarily unloaded `dwav_usb_mt`, reloaded `usbhid` with `quirks=0x0eef:0x0005:0x40000000` (HID_QUIRK_NO_IGNORE), and confirmed `hid-multitouch` binding plus Xorg/libinput enumeration. User confirmed touch works. No kernel or application replacement. Documentation updated before persistent board changes; persistence and reboot acceptance are pending.

2026-10-27, persistent HDMI touch: installed root-owned `/etc/modprobe.d/rockos-waveshare-touch.conf` with `blacklist dwav_usb_mt` and `options usbhid quirks=0x0eef:0x0005:0x40000000` after documenting the HDMI decision. Preserved and byte-compared the previous initramfs under `/var/backups/rockos-waveshare-touch/`; `update-initramfs -u -k 5.10.0-odroid-arm64` succeeded, including vendor flash-kernel DTB installation and boot-script regeneration/backup. Reboot returned with a new boot identity and unchanged eMMC root/kernel. `lsusb -t`, HID sysfs driver link and module parameters confirmed persistent usbhid/hid-multitouch selection. `sudo rockos-dev start` and `status` passed; installed/runtime HTML matched the v1.0.0 pin. Xorg selected HDMI-1 1024×600 and registered WS170120 as a libinput touchscreen. Physical post-reboot tap/scroll confirmation remains pending; no application changes or autostart enabled. Rollback is documented in docs/hdmi-display.md.

2026-10-27, physical reboot acceptance: user explicitly confirmed touch works after the persistence/reboot test. HDMI/USB-touch baseline is confirmed on this board; full P13/P14 application and input workflow coverage remains incomplete. User authorized committing and pushing the documentation through the doggyballs GitHub alias.

2026-10-27, runtime comparison rollback: after the isolated WPEPlatform smoke and candidate shutdown, the user confirmed HDMI and physical touch working in the restored stock Firefox session. This does not accept WPE physical input or close P11/P15/P16; see docs/vendor-runtime-smoke.md for candidate evidence and limitations.

2026-10-27, direct-display runtime smoke: current WPEPlatform rendered the pinned upstream HTML on direct rockchip DRM/KMS using Cage/pixman and seatd; active 1024×600 scanout captured. Read-only host udev metadata resolved candidate libinput device discovery, but a touchscreen/output mapping warning remains. Restored and visually checked Firefox with release hash/status checks. Read-only wireless inventory identified production exclusion candidates; no radio/package/boot changes made.

2026-10-27, standing execution authorization: user requested continuous progress through the agreed plan with regular doggyballs commits/pushes, without checkpoint approval prompts. AGENTS.md now makes this explicit while preserving destructive-storage, access, credential and upstream-submission boundaries.

2026-10-27, direct touch routing: Cage source inspection explained the missing-output-name INFO message. Synthetic contacts through the actual WS170120 evdev path advanced the first warning into numeric acknowledgement, verified with KMS captures. No input configuration change was necessary. Physical finger coverage remains open; baseline restored.

2026-10-27, bounded fresh-session measurement: three direct WPE launches each failed the 15-second visible startup target, with black/white KMS frames then and rendered warning screens at 60 seconds. Observed web-process PID/seccomp confinement and candidate network isolation; not all processes had seccomp filters. Measurement job restored Firefox successfully; timer cancelled. P11/P15 remain open.

2026-10-28, display-wake diagnosis: after confirming eMMC boot and persistent HID binding, started Firefox and observed 600-second Xorg saver/DPMS timeouts. Forced DPMS off and verified synthetic touchscreen input restored on-state. In a separate direct-WPE run, KMS stayed enabled/active with blank frames at 15 seconds and after contact at 16 seconds; warning rendered at 60 seconds. WPE startup failure is not explained by the tested Firefox blanking mechanism. Restored stock services/hashes; no persistent policy changes. See docs/vendor-runtime-smoke.md.

2026-10-28, startup CPU profiling: WPE compositor thread accumulated 39.62 CPU seconds by the 60-second checkpoint versus 8.60 on the web main thread; active page at 30 seconds and warning at 45 seconds. Kernel lacks Panfrost; the candidate forces software rendering. A bounded `GALLIUM_DRIVER=softpipe` comparison showed the page at 15 seconds and warning at 30 seconds but retained heavy compositor CPU work. Neither run accepts startup/interaction performance. Restored Firefox and verified hashes/services; no persistent runtime changes. P11/P15 remain open; function-level graphics profiling is the next diagnostic step.
