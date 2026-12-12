# Phase 2.2 — Isolated environment assessment

Status: **assessment only, 2026-12-12. Nothing was installed. No Windows setting was changed. No
Defects4J command was run.** Decision B from Phase 2.1 stands, and the experiment stays on hold.

Question: what is the safest zero-cost way to run the three-bug Defects4J development pilot on this
machine, and what exactly would installation cost in permission, risk and disk?

Machine under assessment: Windows 11 Home Single Language, HP Victus 15-fa2xxx, 24,208 MB RAM,
91.9 GB free on `C:`, hypervisor present, no administrator session, no Docker, no WSL, no VM
software.

Sources: only official documentation and the pinned Defects4J `v3.0.1` source. Every link is in §9.

---

## 1. What the environment must provide

The pilot needs all of these at once:

1. A Linux kernel with a full JDK 11, Perl, `cpanminus`, Ant and Subversion.
2. No network at run time, after a one-time download.
3. No read access to `C:\Users\...`, to credentials, or to the rest of the host.
4. A way to delete everything the benchmark touched, without touching the host.
5. CPU and memory limits, so a runaway test cannot freeze the laptop.
6. No administrator rights or reboot at *run* time (installation may need both).
7. Zero cost, with no paid licence.

## 2. Options

### O1 — WSL2 with Ubuntu, no container runtime

- Install: `wsl --install -d Ubuntu-24.04` in an **administrator** PowerShell, then a **reboot**.
- Licence: WSL is part of Windows; Ubuntu is free (Canonical).
- Offline: possible once packages are installed.
- Isolation: a Microsoft-managed lightweight utility VM with a real Linux kernel. Drives are mounted
  into the distribution at `/mnt/c` by default, and Windows executables are on `PATH` by default.
  Both can be turned off in `/etc/wsl.conf` (`[automount] enabled=false`, `[interop] enabled=false`,
  `appendWindowsPath=false`).
- Host files: **visible by default.** Protected only by configuration, which the benchmark code
  could undo if it obtains root inside the distribution (it can: `sudo` is available to the user).
- Limits: no per-process memory cap by default; `.wslconfig` caps the whole VM.
- Verdict: usable, but the boundary is configuration, not enforcement. A test that runs as root in
  the distribution can re-mount `C:`. Weaker than O2.

### O2 — WSL2 + Docker Engine inside the distribution **(recommended)**

- Install: WSL2 as in O1 (admin + reboot). Docker Engine is installed **inside** Ubuntu with `sudo`;
  no second Windows install, no second reboot.
- Licence: Docker Engine is Apache-2.0. No subscription. Docker Desktop is not used.
- Offline: the image is built once with network, then `docker save` + `docker load` gives an offline
  copy. Run containers with `--network none`.
- Isolation: the host hypervisor boundary (WSL VM) plus Linux namespaces, cgroups and seccomp inside
  it. The container sees only what is mounted into it. `--network none` leaves only loopback, which
  Docker documents.
- Host files: not mounted unless we add `-v`. With `--read-only`, `--tmpfs /work` and no bind mount,
  the benchmark cannot write to the host at all.
- Limits: `--memory`, `--cpus`, `--pids-limit`, `--cap-drop=ALL`,
  `--security-opt no-new-privileges`, `--user 1000:1000`.
- D4J compatibility: Ubuntu 24.04 packages `openjdk-11-jdk` (11.0.33 in `universe`), plus `ant`,
  `subversion`, `perl` and `cpanminus`. Docker Engine's own documentation lists Ubuntu 24.04 LTS as
  supported.
- Disk: distribution plus engine plus image. Estimate 5–8 GB before project checkouts; measured
  after install, not before.
- Verdict: best combination of enforceability, effort and cost. Two installation steps, one reboot.

### O3 — Docker Desktop

- Install: administrator, reboot, plus a store/installer download.
- Licence: Docker Subscription Service Agreement. Free for personal use, education, non-commercial
  open source, and small businesses (fewer than 250 employees **and** less than $10M revenue);
  paid for larger organisations. This project would probably qualify for free use, but the terms
  would have to be read and honoured.
- Isolation: same WSL2 backend as O2, through a larger surface: a Windows service, a file-sharing
  layer and a GUI. More components, more to audit.
- Host files: shares are opt-in, but the product is built to expose host folders.
- Verdict: no isolation gain over O2, a licence question, and a bigger attack surface. Rejected.

### O4 — Podman Desktop or Podman machine

- Podman Desktop can install per user without administrator rights, but the Podman engine needs a
  Linux VM: WSL2 or Hyper-V. Its own documentation lists **administrator privileges** to enable WSL
  or Hyper-V and to create the machine, plus a reboot.
- Licence: Apache-2.0. Isolation: same class as O2 (a Linux VM with containers).
- Verdict: same permission cost as O2, one more layer to trust, and no benefit for this pilot.
  Rejected for now; it is the fallback if Docker Engine cannot be installed.

### O5 — Windows Sandbox

- Microsoft states that Windows Sandbox is **not supported on Windows Home**. It also cannot run
  more than one instance at a time.
- Verdict: unavailable on this machine. Excluded.

### O6 — Full virtual machine (VirtualBox, VMware, Hyper-V)

- All require an administrator install of kernel drivers and a reboot. Hyper-V is not available on
  Windows Home. Isolation is strong, but the setup cost and the driver surface are larger than O2.
- Verdict: unnecessary. O2 already runs inside a VM.

### O7 — QEMU user-mode emulation, no administrator

- A portable QEMU binary can run a Linux image without administrator rights and without a driver.
- But without hardware acceleration it emulates the CPU. Builds and test runs would be far slower
  and the timings would be meaningless for a cost-aware study.
- Verdict: technically possible, scientifically useless. Excluded, and the slowness is expected
  rather than measured.

### O8 — Cloud or remote host

- Violates the zero-budget rule and the no-network rule. Excluded without further analysis.

## 3. Comparison

Legend: **Y** yes, **N** no, **P** partial or conditional, **?** unverified.

| | O1 WSL2 | **O2 WSL2 + Engine** | O3 Desktop | O4 Podman | O5 Sandbox | O6 VM |
| --- | --- | --- | --- | --- | --- | --- |
| Administrator needed | Y | Y (once) | Y | Y | — | Y |
| Reboot needed | Y | Y (once) | Y | Y | — | Y |
| Licence | Windows + Ubuntu | Windows + Apache-2.0 | Subscription terms | Apache-2.0 | Windows | varies |
| Works offline after setup | Y | Y | Y | Y | P | Y |
| Host files hidden by default | N | Y | P | Y | Y | Y |
| Per-run network cut | P | Y (`--network none`) | Y | Y | P | Y |
| Memory/CPU limits | P (whole VM) | Y | Y | Y | Y | Y |
| JDK 11 + Perl + Ant + SVN | Y | Y | Y | Y | — | Y |
| Disposable per experiment | N | Y | Y | Y | Y | P |
| Zero budget | Y | Y | Y (small org) | Y | — | Y |
| Available on Windows 11 Home | Y | Y | Y | Y | **N** | P |

## 4. Recommendation

**O2: WSL2 with Ubuntu 24.04, plus Docker Engine installed inside it, plus containers run with
`--network none`, `--read-only`, `--tmpfs`, `--cap-drop=ALL`, `no-new-privileges` and a non-root
user.**

Reasons:

1. One administrator action and one reboot, not two.
2. The network cut is enforced by the container runtime, not by configuration the test code can
   undo.
3. The host filesystem is absent unless explicitly mounted, so a mistake in the harness cannot
   expose `C:\Users`.
4. Every experiment can be thrown away, and the whole environment can be removed with one command.
5. No subscription and no paid component. Docker Engine, Ubuntu and WSL cost nothing.
6. It is the smallest number of layers that still gives a real kernel boundary plus per-run limits.

The residual risk is stated in §8. It is not zero, and this document does not claim it is.

---

## 5. Installation plan (not executed; needs explicit approval)

Permissions: one elevated PowerShell session, one reboot, and `sudo` inside the new distribution.
No Windows security setting (Defender, firewall, BitLocker) is changed.

### Step 0 — Before any change, record the current state

```powershell
wsl --status
wsl --list --verbose
Get-Volume C | Select-Object SizeRemaining
```

Expected: WSL reports that no distribution is installed; §2 of the pilot document already recorded
this on 2026-12-12.

### Step 1 — Install WSL2 and Ubuntu (administrator, reboot)

Start PowerShell with **Run as administrator**. The UAC prompt appears. Then:

```powershell
wsl --install -d Ubuntu-24.04
```

Expected prompts and output, per Microsoft's documentation:

- "Installing: Virtual Machine Platform" and "Installing: Windows Subsystem for Linux".
- Download progress, then a message that the changes take effect after a restart.
- A restart prompt. **Reboot is required.**

This enables the two Windows optional features (Virtual Machine Platform and Windows Subsystem for
Linux). It does not change firewall, Defender or account settings.

Time: 5–15 minutes plus the reboot. Disk: ~1.5 GB for the distribution (estimate).

### Step 2 — First launch (no administrator)

Open "Ubuntu 24.04" from the Start menu. Expected:

- "Installing, this may take a few minutes…"
- "Enter new UNIX username:" — choose a name that is not your Windows user name.
- "New password:" twice. This is a **Linux** password. It is not a Microsoft account and is not
  sent anywhere.

Then, inside Ubuntu:

```bash
sudo apt update && sudo apt -y upgrade
```

### Step 3 — Toolchain inside the distribution

```bash
sudo apt -y install git subversion perl cpanminus ant openjdk-11-jdk ca-certificates curl
java -version     # must print 11.x
```

`openjdk-11-jdk` is packaged for Ubuntu 24.04 (`universe`, version 11.0.33 at the time of
writing). Defects4J `v3.0.1` requires Java 11, Git ≥ 1.9, Subversion ≥ 1.8, Perl ≥ 5.0.12 and
`cpanm`.

### Step 4 — Docker Engine from Docker's apt repository

Follow Docker's official Ubuntu instructions exactly (they are short and versioned):

```bash
sudo apt -y install ca-certificates curl
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc
sudo tee /etc/apt/sources.list.d/docker.sources <<EOF
Types: deb
URIs: https://download.docker.com/linux/ubuntu
Suites: $(. /etc/os-release && echo "${UBUNTU_CODENAME:-$VERSION_CODENAME}")
Components: stable
Architectures: $(dpkg --print-architecture)
Signed-By: /etc/apt/keyrings/docker.asc
EOF
sudo apt update
sudo apt -y install docker-ce docker-ce-cli containerd.io
sudo systemctl enable --now docker
```

Expected prompts: the `sudo` password; `apt` asks to confirm disk use ("Do you want to continue?
[Y/n]").

Note: adding your user to the `docker` group is **not** done. It is root-equivalent inside the VM,
and `sudo docker` is enough.

### Step 5 — Enable systemd and harden WSL

```bash
sudo tee /etc/wsl.conf <<EOF
[boot]
systemd=true
[automount]
enabled=false
[interop]
enabled=false
appendWindowsPath=false
[user]
default=<your-linux-user>
EOF
```

Then, from PowerShell: `wsl --shutdown` and reopen Ubuntu.

Effect: `C:` is no longer mounted at `/mnt/c`, Windows executables are not on `PATH`, and Windows
processes cannot be launched from Linux. This is the difference between O1 and a boundary that holds.

Warning: after this step, moving files between Windows and Ubuntu needs `docker cp`, a build
context, or a pipe (`Get-Content x | wsl tee /path`), not `/mnt/c`.

Memory cap, in `C:\Users\<you>\.wslconfig`:

```ini
[wsl2]
memory=8GB
processors=4
swap=2GB
```

### Step 6 — Build the image once, with network

The image contains Debian or Ubuntu, JDK 11, Ant, SVN, Perl, `cpanminus`, Defects4J at `v3.0.1`,
the four project checkouts and the Perl modules from `cpanfile`. Network is allowed **only here**.

```bash
sudo docker build -t chaosmind/d4j:3.0.1 /path/to/harness
sudo docker save chaosmind/d4j:3.0.1 | gzip > /var/tmp/d4j-3.0.1.tar.gz
```

Time: 10–30 minutes. Disk: estimate 3–5 GB for the image and build cache.

### Step 7 — Cut the network, then run the pilot

After the image exists, add `networkingMode=none` to `.wslconfig` and `wsl --shutdown`. Then:

```bash
sudo docker run --rm \
  --network none \
  --read-only --tmpfs /work:rw,size=4g \
  --memory=4g --cpus=2 --pids-limit=512 \
  --cap-drop=ALL --security-opt no-new-privileges \
  --user 1000:1000 \
  chaosmind/d4j:3.0.1 /work/run-pilot.sh
```

Verification, without running benchmark code:

```bash
sudo docker run --rm --network none alpine ip addr      # only loopback
sudo docker run --rm --read-only --tmpfs /t:rw,size=64m alpine sh -c 'touch /t/x && ls /t'
```

Expected disk after steps 5–7: 6–10 GB. Budget cap for the whole setup stays 20 GB.
Expected wall-clock for the pilot: unmeasured until it runs.

## 6. Hardening checklist

- [ ] `[automount] enabled=false`, `[interop] enabled=false`, `appendWindowsPath=false`
- [ ] `memory=8GB`, `processors=4`, `swap=2GB` in `.wslconfig`
- [ ] `networkingMode=none` before the pilot run
- [ ] Containers: `--network none`, `--read-only`, `--tmpfs`, `--cap-drop=ALL`,
      `no-new-privileges`, `--user 1000:1000`, `--memory`, `--cpus`, `--pids-limit`
- [ ] No bind mounts of `C:`, no `docker.sock` inside a container, no `--privileged`
- [ ] No user added to the `docker` group
- [ ] Image digest recorded in the manifest
- [ ] No credentials in the image, in `.wslconfig`, or in the harness

## 7. Rollback

Order matters: remove the distribution first, then the Windows features.

```powershell
# 1. Stop everything.
wsl --shutdown

# 2. Delete the distribution and all data in it (images, checkouts, caches).
wsl --unregister Ubuntu-24.04

# 3. Check that it is gone.
wsl --list --verbose

# 4. Remove the WSL settings file.
Remove-Item "$env:USERPROFILE\.wslconfig" -ErrorAction SilentlyContinue

# 5. Optional, administrator: remove the WSL application itself (Store package).
wsl --uninstall

# 6. Administrator: disable the optional features, then reboot.
Disable-WindowsOptionalFeature -Online -FeatureName Microsoft-Windows-Subsystem-Linux -NoRestart
Disable-WindowsOptionalFeature -Online -FeatureName VirtualMachinePlatform -NoRestart
Restart-Computer
```

Before step 6, check whether another product uses the Virtual Machine Platform (the feature list
shows Docker, Windows Subsystem for Android, or a VM product). Disabling it would break them.

Docker Engine inside the distribution is removed by step 2. Docker's own uninstall steps (purge the
packages, delete `/var/lib/docker` and `/var/lib/containerd`) are listed in its documentation and
are covered by `--unregister`.

Not recoverable: anything stored only inside Ubuntu. That is the point.

## 8. What this environment does NOT guarantee

1. **Not a certified sandbox.** There is no gVisor, Kata or Firecracker. Containers share the WSL
   kernel. A kernel bug can turn a container into root inside the WSL VM.
2. **The VM boundary is the real boundary, and it is not a proof.** Escaping it would need a
   hypervisor bug. The risk is small and not zero.
3. **No defence against side-channel attacks** (Spectre-class). Those are mitigated by the host and
   the CPU, not by this setup.
4. **No confidentiality from Windows.** The WSL disk is a file on `C:`. Windows, its antivirus and
   any administrator can read it.
5. **No protection from a forgotten flag.** Without `--network none` the container has full egress.
   Without `--read-only` and no bind mount, it can write where it is mounted. The safety comes from
   the harness command, not from the platform.
6. **No protection from resource exhaustion.** A container can fill its own writable layer or the
   WSL disk until `C:` is full. `--storage-opt size=` and disk monitoring are needed.
7. **The image build is not sandboxed from the network.** Build steps run with network access.
8. **The Docker daemon is root.** Anyone who can use it can control the VM. That is why the harness
   uses `sudo` and does not add the user to the `docker` group.
9. **The WSL kernel is patched by Windows Update, not pinned.** The same image can behave
   differently after an update. The kernel version must be recorded in every manifest.
10. **Timings are not clean-room timings.** WSL, antivirus and the host's power state add noise.
    The pilot must repeat runs and report variance.
11. **No guarantee about the benchmark's own honesty.** A malicious test could try to exploit the
   runtime. This setup reduces the damage; it does not audit the code.

If any of these is unacceptable for the pilot, the answer is a full VM with a dedicated kernel, or
no execution at all. Neither is required to answer the research question, and both are more
expensive.

## 9. Official sources

- WSL install (administrator, restart, supported versions): <https://learn.microsoft.com/en-us/windows/wsl/install>
- WSL configuration (`wsl.conf`, `.wslconfig`, memory, networking modes): <https://learn.microsoft.com/en-us/windows/wsl/wsl-config>
- WSL versions and architecture: <https://learn.microsoft.com/en-us/windows/wsl/compare-versions>
- WSL commands (`--shutdown`, `--unregister`, `--uninstall`): <https://learn.microsoft.com/en-us/windows/wsl/basic-commands>
- Windows Sandbox availability by edition: <https://learn.microsoft.com/en-us/windows/security/application-security/application-isolation/windows-sandbox/>
- Docker Engine on Ubuntu (24.04 supported, install and uninstall): <https://docs.docker.com/engine/install/ubuntu/>
- Docker `--network none`: <https://docs.docker.com/engine/network/drivers/none/>
- Docker Desktop licence: <https://docs.docker.com/subscription/desktop-license/>
- Podman on Windows (needs WSL2 or Hyper-V, administrator): <https://podman-desktop.io/docs/installation/windows-install>
- OpenJDK 11 in Ubuntu 24.04: <https://packages.ubuntu.com/noble/openjdk-11-jdk>
- Defects4J `v3.0.1` requirements: <https://github.com/rjust/defects4j/blob/v3.0.1/README.md>

## 10. Decision

**A — safe installation plan ready for explicit approval.**

The plan needs, in total: one administrator PowerShell command, one reboot, one Linux username and
password chosen locally, about 6–10 GB of disk, and no money. It changes no Windows security
setting. It can be removed completely, and every trace of benchmark data goes with the distribution.

The experiment remains on hold until that approval is given. Nothing in this document authorises
installation, and nothing was installed.
