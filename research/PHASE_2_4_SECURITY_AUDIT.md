# Phase 2.4 — Credential security audit

Status: **audit complete, remediation applied, 2026-12-12.** No secret was printed, copied or committed.

## 1. Finding

The Phase 2.3 setup created a dedicated Linux user `chaosres` (uid 1000) in WSL2
Ubuntu 24.04 and stored its random password in a plaintext file:

- Path: `/root/chaosres-credentials.txt`
- Size: 128 bytes, 4 lines
- Permissions: `0600` (`-rw-------`), owned by `root:root`
- Purpose: one-time record of the random password set for `chaosres` during installation
- Content: a plaintext password for a human login account (labelled "password"/"passwd")
- Scope: local to the WSL2 virtual disk; not on the Windows host filesystem

The file itself was not a defect in the install (it was the documented hand-off
mechanism), but it is a plaintext credential at rest, and the Phase 2.3 report
also printed an instruction (`wsl ... cat /root/chaosres-credentials.txt`) that
would display it. This audit treats that as a real finding and remediates it.

## 2. Exposure assessment

| Question | Answer |
| --- | --- |
| Does the file still exist? | No. It was securely deleted after this audit. |
| Was the secret printed in this chat or in any report? | No. Only masked structure (line lengths) was inspected; values were never shown. |
| Was the secret committed to Git? | No. `git log -S` and `git ls-files` checks found no credential file and no password string in any tracked file or commit. |
| Was the secret in experiment logs? | No. `experiments/` contains only benchmark output; no password, token or key appears. |
| Was the secret exposed outside the local machine? | No. The WSL virtual disk is local; Windows drives are not mounted (`enabled=false` in `/etc/wsl.conf`, `grep -c drvfs /proc/mounts = 0`); interop is disabled; no network was used to transmit it. The Git remote received only source code and benchmark logs. |
| Were there other credential-like files? | No. A scan of `/root` and the repo found no `.env`, `.netrc`, SSH keys or cloud config. |

## 3. Remediation

1. Rotated the `chaosres` password to a new 32-character random alphanumeric value
   using `chpasswd` as root inside WSL. The new value was never printed, stored
   or logged; it exists only in the Linux password database.
2. Securely deleted `/root/chaosres-credentials.txt` with `shred -u -z -n 3`.
   Verified: the path no longer exists and no copy remains under any
   `*credentials*` name.
3. The Phase 2.3 report's retrieval instruction is now obsolete; the
   Phase 2.4 reports do not reproduce it. The Phase 2.3 report is left as a
   historical record, with the credential-handling note superseded by this audit.

Recovery path for the user: if the `chaosres` password is ever needed, reset it
with `wsl -d Ubuntu-24.04 -u root passwd chaosres`. WSL default-user login does
not require the password, and no research workflow depends on it.

## 4. Controls verified

- `/etc/wsl.conf`: automount disabled, interop disabled, Windows PATH not appended.
- `/proc/mounts`: zero `drvfs` entries; `/mnt` is empty.
- Container preflight: no host mounts, no Docker socket, no credentials or
  secret-like environment variables inside the container (10/10 checks pass).
- Git: working tree clean, local `main` equals `origin/main`, no credential file
  tracked.

## 5. Residual risk

- The old password may persist in WSL filesystem free blocks or in host-level
  backups/snapshots. `shred` overwrites the file content but cannot guarantee
  removal from copy-on-write snapshots or SSD over-provisioning. Mitigation:
  rotation (the old value is no longer valid) plus the fact that the account is
  not used by any automated process.
- The Phase 2.3 report still contains the now-obsolete retrieval command as
  historical text. It does not contain the secret value.

## 6. Conclusion

The audit found one plaintext password file, applied rotation and secure
deletion, and found no exposure outside the local machine and no exposure in Git
or experiment logs. The selector work below started only after this remediation.
