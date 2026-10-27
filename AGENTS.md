# Agent contract

Read PLAN.md before work; claim stable task IDs in its ledger and record evidence before checking tasks off. Parent /home/agent/doggyballs/AGENTS.md defines GitHub identity when present.

- Target ODROID-M1S Lite 2GB with Waveshare 7inch HDMI LCD (C), 1024×600 HDMI video and USB touch (WS170120, 0eef:0005). Vu8S is deferred, not a required display profile. Preserve functioning eMMC Ubuntu development baseline. Independent SD boot remains a development/recovery deliverable; production OS medium is unresolved. Keep system and transfer media separate; consult PLAN.md's decision register before storage/display changes.
- User-authorized changes only. Never overwrite storage, reboot a shared board, change network access, or rotate credentials without coordination and a rollback path.
- Standing authorization: continue through the agreed PLAN.md without asking for renewed approval at task, phase or commit checkpoints. This includes reversible development experiments with rollback, verification, documentation and regular focused commits/pushes using the doggyballs alias. A progress report is not a reason to stop.
- Ask only when an unresolved material decision, inaccessible prerequisite or physical operator action actually blocks the next work. Continue independent unblocked tasks meanwhile. Preserve the storage, recovery, access and credential safeguards above; standing authorization does not authorize arbitrary eMMC overwrites or upstream PR submission/merge.
- Use public vectors only. No real seeds, keys, wallet backups, passwords or private SSH keys in files, logs, screenshots, commits or tool arguments.
- Keep firmware/kernel, userspace, and browser changes independently testable. Never diagnose boot stage from absence of HDMI/Ethernet alone.
- Reuse prior RockOS-Pi conventions after reading them; do not import its entire build tree or unproven hardware claims.
- Build/download output belongs under ignored artifacts/ or build/. Do not commit captured board images or network-identifying diagnostics.
- Every behavioral change requires smoke evidence on the affected path. UI requires actual visible board/browser evidence; headless-only evidence must be labelled.
- One integration owner for shared configuration. Agents report owned paths and verification commands; commits are focused, and PLAN.md remains current.
- Development builds must be labelled network-enabled and unsuitable for real secrets. Production has no SSH/debug credentials and must satisfy offline/persistence gates.
- Signature validity is not independent signer authentication. Preserve exact release pins and verification limitations.
- Preserve EntropyLab's selected upstream artifact byte-for-byte: no UI/logic forks, rebundling, script/style injection or replacement crypto. Version/provenance/installer controls are separate RockOS surfaces; read docs/application-provenance.md. Edge means a resolved immutable commit/artifact with explicit evidence, never silent moving-branch updates.
