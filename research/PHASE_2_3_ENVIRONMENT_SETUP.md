# Phase 2.3 — Environment setup, validation and three-bug pilot

Status: **environment built and verified, 2026-12-12.** WSL2, Ubuntu 24.04 and Docker Engine are
installed. A pinned Defects4J `v3.0.1` container image exists and passed every security check. The
five-method validation gate **passed**. A three-bug development pilot **ran** and is measured below.

What did **not** happen: no evaluation bug (Math, Chart) was touched, no 1,200-episode experiment
ran, no selector was built, no hypothesis changed, and no money was spent.

Logs for every claim: `experiments/phase2/phase2_3/`.

Related: [PHASE_2_2_ISOLATION_ASSESSMENT.md](PHASE_2_2_ISOLATION_ASSESSMENT.md) (the approved plan),
[PHASE_2_1_PROTOCOL_AUDIT.md](PHASE_2_1_PROTOCOL_AUDIT.md) (the gate definition),
[PHASE_2_EXPERIMENT_PROTOCOL.md](PHASE_2_EXPERIMENT_PROTOCOL.md) (the protocol, unchanged).

---

## 0. Summary table

| Question | Answer |
| --- | --- |
| Was anything already installed? | No WSL, no Linux distribution, no Docker, no VM software, no Java. Nothing was reused. |
| What was installed? | WSL 3.0.5.0, Ubuntu 24.04.5, Docker Engine 29.10.2, and one pinned image (`chaosmind/d4j:3.0.1`). |
| Which Windows settings changed? | Two Windows features were turned on, the WSL program and Ubuntu were installed, and one file `C:\Users\<you>\.wslconfig` was created. No firewall, Defender, account or policy change. |
| Did the isolation checks pass? | **Yes, 10 of 10**, on the final image, and again on a destroyed-and-recreated container. |
| Does it work offline? | **Yes.** The container has only loopback, no default route, DNS fails and a TCP connection is blocked. |
| Is the pilot harness ready? | **Yes.** The class-level target agrees with the official method-level command on 5 of 5 methods. |
| Were pilot tests executed? | **Yes.** 3 development bugs, 3 test classes each (one was invalid), 3 repeats per bug, plus the fixed-revision check. |
| Resource measurements? | Image 2.07 GB, peak container memory 781 MB, peak `/work` 203 MB, class run 0.48–1.25 s. |
| Was anything committed? | See §14. |

## 1. The machine before the change (step 1)

Measured on 2026-12-12, read-only, before any install:

| Item | Value |
| --- | --- |
| Windows | 11 Home Single Language, 10.0.26300, build 26300, 64-bit |
| Model | HP Victus by HP Gaming Laptop 15-fa2xxx, Intel Core i5-14450HX |
| CPU / RAM | 16 logical processors / 24,208 MB |
| Disk | `C:` 382.7 GB used, 92.7 GB free |
| Hypervisor | Present; service `vmcompute` running |
| Administrator session | No (account name redacted, not in Administrators) |
| WSL | **Not installed** (`wsl --status`, `wsl --version`, `wsl --list --verbose` all say so) |
| Linux distributions | **None** |
| Docker | **None**: not on `PATH`, no service, no `C:\Program Files\Docker`, no `C:\ProgramData\Docker` |
| VirtualBox / VMware | **None** |
| Java on the host | **None** |
| Python | 3.12.10 |
| Pending reboot | No |

Two observations that matter and were **not** changed by this phase:

1. **Windows Defender reports `AntivirusEnabled = False` and `RealTimeProtectionEnabled = False`.**
   Phase 2.1 recorded third-party security software (Avast, McAfee) on this machine; that is the
   likely cause. No security setting was read, changed or disabled in this phase.
2. `Win32_Processor.VirtualizationFirmwareEnabled` reports `False`, yet a hypervisor is present and
   running. The flag is unreliable when a hypervisor already owns the CPU. WSL2 works, which is the
   only fact that matters here.

## 2. What was installed (step 2)

One administrator action, one UAC prompt, **no reboot**.

```
wsl --install -d Ubuntu-24.04 --no-launch --web-download
```

Result (exit 0):

| Component | Version |
| --- | --- |
| WSL | 3.0.5.0 (kernel 6.18.58.1-1, WSLg 1.0.79, Direct3D 1.611.1) |
| Distribution | Ubuntu 24.04.5 LTS (WSL version 2) |
| Default distribution | `Ubuntu-24.04` |

`--no-launch` was used so that the install does not stop at an interactive prompt. `--web-download`
forces the Microsoft download path instead of the Store.

**The expected reboot was not needed.** Both reboot-pending registry flags were false before and
after the install, and Ubuntu booted immediately:

```
wsl -d Ubuntu-24.04 -u root -- /bin/sh -c 'head -3 /etc/os-release; uname -r'
PRETTY_NAME="Ubuntu 24.04.5 LTS"
6.18.58.1-microsoft-standard-WSL2
```

No reboot was requested from the owner, because none was required. No automatic restart was
performed at any point.

## 3. Windows changes (complete list)

| Change | Where | Effect |
| --- | --- | --- |
| Enabled `Microsoft-Windows-Subsystem-Linux` | Windows optional features | Linux processes on Windows |
| Enabled `VirtualMachinePlatform` | Windows optional features | The lightweight VM that WSL2 uses |
| Installed the WSL program (3.0.5.0) | Windows application | `wsl.exe` |
| Installed the `Ubuntu-24.04` distribution | `%LOCALAPPDATA%\Packages\...` (WSL disk) | The research environment |
| Created `.wslconfig` | `C:\Users\<user>\.wslconfig` | Memory, CPU and swap caps for the VM |

`C:\Users\<user>\.wslconfig` as it now reads:

```ini
[wsl2]
memory=8GB
processors=4
swap=2GB
guiApplications=false
```

Nothing else was changed. No firewall rule, no Defender setting, no BitLocker, no group policy, no
account, no environment variable, no PATH entry, no browser or Office setting. No file outside
`C:\Users\<user>\.wslconfig` was created on the Windows side.

## 4. Ubuntu configuration (step 3)

A dedicated Linux account, not a Windows account and not a Microsoft account:

| Item | Value |
| --- | --- |
| User | `chaosres` (uid 1000, gid 1000) |
| Groups | `chaosres`, `sudo` — **not** `docker` |
| Password | 24 random characters, written once to `/root/chaosres-credentials.txt` (mode 600, readable by root only) and never printed, logged or committed |
| Default user | set in `/etc/wsl.conf` |

To read the password (needed only for `sudo`), run in PowerShell:

```
wsl -d Ubuntu-24.04 -u root cat /root/chaosres-credentials.txt
```

Then change it with `wsl -d Ubuntu-24.04 -u root passwd chaosres`.

`/etc/wsl.conf`:

```ini
[boot]
systemd=true

[automount]
enabled=false

[interop]
enabled=false
appendWindowsPath=false

[user]
default=chaosres
```

After `wsl --shutdown` and a restart, the checks were:

| Check | Result |
| --- | --- |
| Login user | `chaosres`, `uid=1000`, groups `chaosres,sudo` |
| init process | `systemd` (pid 1) |
| `C:` mounted anywhere | **No.** `grep -c drvfs /proc/mounts` = 0 |
| `/mnt` contents | `wsl`, `wslg` only. The empty `/mnt/c` left by the first boot was removed. |
| `/mnt/c` reachable | `No such file or directory` |
| Windows executables | `powershell.exe`, `cmd.exe`, `explorer.exe` all **not found** |
| `PATH` | `/usr/local/sbin:...:/usr/bin:/usr/lib/wsl/lib` — no Windows path entry |
| Windows user folders | Not reachable. There is no mount to reach them through. |

`/mnt/wslg` is WSL's own graphics bridge, not a Windows drive. `guiApplications=false` did **not**
remove it on this WSL version (3.0.5.0); it is recorded as a known leftover in §11.

## 5. Docker Engine (step 4)

Installed **inside** Ubuntu, from Docker's official repository, with the package signature enforced
by `apt` (`Signed-By`):

```
curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
# /etc/apt/sources.list.d/docker.sources:
#   Types: deb
#   URIs: https://download.docker.com/linux/ubuntu
#   Suites: noble
#   Components: stable
#   Architectures: amd64
#   Signed-By: /etc/apt/keyrings/docker.asc
apt-get install docker-ce docker-ce-cli containerd.io docker-buildx-plugin
```

| Item | Value |
| --- | --- |
| Signing key fingerprint | `9DC8 5822 9FC7 DD38 854A  E2D8 8D81 803C 0EBF CD88` (Docker Release (CE deb)) |
| Key file | `/etc/apt/keyrings/docker.asc`, 3,817 bytes, mode 644 |
| `docker-ce` | `5:29.10.2-1~ubuntu.24.04~noble` |
| `docker-ce-cli` | `5:29.10.2-1~ubuntu.24.04~noble` |
| `containerd.io` | `2.4.3-1~ubuntu.24.04~noble` |
| `docker-buildx-plugin` | `0.39.1-1~ubuntu.24.04~noble` |
| `docker-compose-plugin` | `5.8.1-1~ubuntu.24.04~noble` (pulled in as a dependency) |
| Service | `docker` and `containerd` enabled and active under systemd |
| Docker Desktop | **Not installed.** Not needed. |
| `docker` group | The research user is **not** in it. Daemon access stays with root and `sudo`. |
| Daemon socket | `/var/run/docker.sock`, root only. Never mounted into a container. |

Packages installed in the distribution: `ca-certificates`, `curl`, `gnupg`, `docker-ce`,
`docker-ce-cli`, `containerd.io`, `docker-buildx-plugin`. Nothing else.

## 6. The benchmark image (step 5)

Source in the repository, not in the VM:

- `benchmarks/phase2/docker/Dockerfile` — the image
- `benchmarks/phase2/ant/run-entry.xml` — the pinned auxiliary Ant target
- `benchmarks/phase2/container/entrypoint.sh` — pre-flight, gate, pilot, timing, report

| Item | Value |
| --- | --- |
| Base | `ubuntu@sha256:168a88cc61bdd95c8f871e3903d4e0a525e340c2b28a70dadd6d1503ecc7c391` (pinned by digest) |
| Image | `chaosmind/d4j:3.0.1`, digest `sha256:5fe8778f4cae1d95ff6c599a19051898249b7827d6b4c3bffb2a7ec06cb7fdc7` |
| Size | 2.07 GB |
| Defects4J | `v3.0.1`, commit `6d54320e0db5a357f9ab38a8e4d2e5aead7e1c09`, `.git` removed, `/opt/defects4j/PINNED` |
| Project repositories | Official `defects4j-repos-v3.zip`, sha256 `d7386b2f0fd0cfbb3e170daa0c73c24f022f8d4991339c55181d91d67d92a6b3`; only `commons-lang.git` and `joda-time.git` kept |
| Java | OpenJDK 11.0.33.1 (`openjdk-11-jdk`) |
| Ant | 1.10.14 (`ant`, `ant-optional` — the `<junit>` task is in optional) |
| Subversion | 1.14.3 |
| Git | 2.43.0 |
| Perl | 5.38.2, plus the eight modules from the pinned `cpanfile` (47 distributions via `cpanm`) |
| Container user | `researcher`, uid 1001, no sudo, no shell access to a host |
| Network during build | Yes, once. Nothing else is downloaded later. |

### 6.1 Two deliberate deviations from `init.sh`

Defects4J `v3.0.1` has no `defects4j init`. Setup is `./init.sh`, which also downloads all 17 project
repositories, the Major mutation framework, EvoSuite, Randoop, the Gradle caches and the build
analyzer. This study needs `checkout`, `compile` and `test` only, for two projects.

1. **Repositories:** the same official archive is downloaded, but only `commons-lang.git` and
   `joda-time.git` are kept. The evaluation projects (Math, Chart) are therefore absent, which is a
   structural guard against running an evaluation bug by accident.
2. **Major:** not installed. `framework/core/Constants.pm` requires `$MAJOR_ROOT/bin/ant` to exist,
   so that path is a symlink to `/usr/bin/ant`. `ant` therefore behaves exactly like the system
   Apache Ant, with no mutation tooling on the classpath. Mutation analysis is not used here.
   Test-generation tool directories and the Gradle cache directories are created empty, because
   `Constants.pm` checks for them.

Consequence, stated plainly: this image cannot run mutation analysis, mutation testing or the
test-generation tools. It can run the developer test suites, which is what the protocol needs.

### 6.2 Metadata checksum difference from Phase 2.1

| File | Phase 2.1 (Windows clone) | This image (Linux, LF) |
| --- | --- | --- |
| `Lang/active-bugs.csv` | `a858ce1634bbc89d` | `cb68d0b470c72142` |
| `Time/active-bugs.csv` | `2ccda80e99baa4eb` | `29d5edb2fb6276d5` |
| `Math/active-bugs.csv` | `554606711c6466f4` | `b97c27418923cde4` |
| `Chart/active-bugs.csv` | `fea0a6c1375f6fdc` | `6710b4b26bce8f53` |

The content is the same. The Phase 2.1 values were computed by a Git clone on Windows, which
converted line endings to CRLF. **The values in this table's right column are the ones to use**, and
the file is 8,655 bytes with 62 lines and LF endings. Anyone repeating the earlier check on Windows
must expect the left column.

## 7. Container security checks (steps 6 and 7)

The one command shape used for every run:

```
docker run --rm \
  --network none \
  --read-only \
  --mount type=tmpfs,dst=/work,tmpfs-size=3g,tmpfs-mode=1777 \
  --mount type=tmpfs,dst=/tmp,tmpfs-size=256m,tmpfs-mode=1777 \
  --memory=4g --cpus=2 --pids-limit=512 \
  --cap-drop=ALL --security-opt no-new-privileges \
  --user 1001:1001 \
  chaosmind/d4j:3.0.1 <command>
```

`preflight` checks these from **inside** the container, so the result is evidence, not intent:

| # | Check | Result | Observed value |
| --- | --- | --- | --- |
| 1 | Non-root user | PASS | `uid=1001 user=researcher groups=researcher` |
| 2 | Read-only root filesystem | PASS | writes to `/`, `/etc`, `/opt`, `/usr` refused |
| 3 | Writable storage only where needed | PASS | `/work` writable, nothing else |
| 4 | Network disabled | PASS | 1 interface (`lo`), 0 default routes, DNS fails, TCP 1.1.1.1:443 blocked |
| 5 | Host filesystem not exposed | PASS | no bind mount, no `drvfs`, no `/mnt/c`, no Docker socket, `/mnt` empty |
| 6 | Resource limits active | PASS | `memory.max=4294967296`, `cpu.max=200000 100000`, `pids.max=512`, `nproc=4` |
| 7 | Capabilities dropped | PASS | `CapEff=0000000000000000` |
| 8 | No privilege gain | PASS | `NoNewPrivs=1` |
| 9 | No credentials or personal files | PASS | no `.ssh`, `.aws`, `.gitconfig`, `.docker`, `.netrc`; `/root` and `/etc/shadow` unreadable; no secret-like environment variable names |
| 10 | Toolchain as expected | PASS | OpenJDK 11.0.33.1, Defects4J metadata present, image metadata recorded |

The check script exits with code 97 if any check fails. It returned 0 every time, including after
`wsl --shutdown` and a full restart of the distribution.

Also verified, outside the script:

- **Destroy and recreate:** 12 containers were created and destroyed with `--rm`. No named volume,
  no bind mount, no container survives.
- **Reproducible:** the same image digest produced the same gate and pilot results across four
  separate runs (see §9 and §10).
- **Disk bounded:** `/work` is a `tmpfs` of fixed size. Peak use was 203 MB of a 3 GB limit.
- **No `--privileged`, no `--cap-add`, no host network, no `--pid=host`, no Docker socket.**

## 8. The five-method validation gate (step 8, first gate)

The protocol's class unit needs proof that the auxiliary target reproduces the official command.
The gate ran on development bug **Lang-63**, whose trigger test is
`org.apache.commons.lang.time.DurationFormatUtilsTest::testJiraLang281`. That bug has one trigger
method, so four more methods of the same class were added. A pass is as informative as a failure.

| Class::method | `d4j test -t` failed | Auxiliary target failed | Agree | Methods executed |
| --- | --- | --- | --- | --- |
| `DurationFormatUtilsTest::testJiraLang281` | 1 | 1 | **yes** | 11 |
| `DurationFormatUtilsTest::testConstructor` | 0 | 0 | **yes** | 11 |
| `DurationFormatUtilsTest::testFormatDurationWords` | 0 | 0 | **yes** | 11 |
| `DurationFormatUtilsTest::testFormatDurationPluralWords` | 0 | 0 | **yes** | 11 |
| `DurationFormatUtilsTest::testFormatDurationHMS` | 0 | 0 | **yes** | 11 |

**Gate result: PASS on 5 of 5 methods** (log `gate_lang63.txt`, repeated on the final image).

Consequences:

- The experiment unit stays **one test class**, as the protocol declares.
- The fallback to one test method is **not** triggered.
- The auxiliary target is validated, not merely assumed.
- The class run executes 11 methods in 0.5 s. Ant, the JVM start and `compile.tests` are included in
  that number; the exit code is not consulted, only `failing_tests` and `all_tests`.

## 9. The three-bug pilot (step 8)

Development bugs, from the frozen pre-gate selection in
[PHASE_2_1_PILOT_RESULTS.md](PHASE_2_1_PILOT_RESULTS.md): **Lang-63, Lang-28, Time-5** — the first
two entries of the Lang list and the first of the Time list, so both development projects appear.
No evaluation bug was touched.

Per bug: buggy revision checkout, compile, three test classes (the trigger class plus two spread
over the suite), the first class run three times, then the fixed revision, compile, and the trigger
methods.

### 9.1 Class results, final image (log `pilot_run3.txt`)

| Bug | Test class | Outcome | Methods | Failed | Seconds |
| --- | --- | --- | ---: | ---: | ---: |
| Lang-63 | `org.apache.commons.lang.time.DurationFormatUtilsTest` | **fail** | 11 | 1 | 0.502 |
| Lang-63 | `org.apache.commons.lang.StringUtilsSubstringTest` | pass | 14 | 0 | 0.518 |
| Lang-63 | `org.apache.commons.lang.math.IntRangeTest` | pass | 17 | 0 | 0.498 |
| Lang-28 | `org.apache.commons.lang3.text.translate.NumericEntityUnescaperTest` | **fail** | 1 | 1 | 0.484 |
| Lang-28 | `org.apache.commons.lang3.builder.EqualsBuilderTest` | pass | 47 | 0 | 0.491 |
| Lang-28 | `org.apache.commons.lang3.mutable.MutableFloatTest` | pass | 15 | 0 | 0.517 |
| Time-5 | `org.joda.time.TestPeriod_Basics` | **fail** | 81 | 3 | 1.096 |
| Time-5 | `org.joda.time.TestMutableInterval_Basics` | pass | 27 | 0 | 1.188 |
| Time-5 | `org.joda.time.chrono.gj.TestGregorianChronology` | **invalid** | 0 | 1 | 1.079 |

8 of 9 runs are valid. The failing class is the trigger class in every bug, which is what the
answer key predicts.

### 9.2 Reproducibility on the buggy revision

- The first class of each bug was run three times: **identical failure lists every time**
  (`identical_failures=yes`, 3 of 3, for all three bugs), in three separate container runs.
- Across the three pilot runs, the same classes produced the same outcome, the same method count and
  the same failure count. Runtimes varied by about ±5 %.

### 9.3 The fixed revision passes

| Bug | Trigger method | On fixed revision |
| --- | --- | --- |
| Lang-63 | `DurationFormatUtilsTest::testJiraLang281` | passes |
| Lang-28 | `NumericEntityUnescaperTest::testSupplementaryUnescaping` | passes |
| Time-5 | `TestPeriod_Basics::testNormalizedStandard_periodType_months1` | passes |
| Time-5 | `TestPeriod_Basics::testNormalizedStandard_periodType_months2` | passes |
| Time-5 | `TestPeriod_Basics::testNormalizedStandard_periodType_monthsWeeks` | passes |

So all three bugs pass the protocol's reproduction gate: the trigger fails on `<id>b` and passes on
`<id>f`.

### 9.4 A real instance of an invalid experiment

`org.joda.time.chrono.gj.TestGregorianChronology` ran 0 tests and wrote one class-level failure
entry. Under §4.4 of the protocol this is recorded as **invalid**: it consumes its budget and does
not update the posterior. It is not counted as a pass. This is the first observed case of that rule
firing, and it worked as designed — the harness did not need a special case for it.

Side note, for the harness work that follows: at least one class in the Time suite cannot be run this
way, so a class pool must tolerate invalid entries rather than assume every class yields tests.

### 9.5 Setup costs, measured

| Step | Lang-63 | Lang-28 | Time-5 |
| --- | ---: | ---: | ---: |
| Checkout, buggy revision | 3.53 s | 3.37 s | 3.42 s |
| Compile, buggy revision | 4.29 s | 4.27 s | 6.33 s |
| Checkout, fixed revision | 3.38 s | 3.35 s | 3.32 s |
| Compile, fixed revision | 4.21 s | 4.20 s | 6.14 s |
| Checkout size | 35 MB | 35 MB | 21 MB |
| After compile | 38 MB | 38 MB | 27 MB |

### 9.6 Fixed overhead, and what it means for Track B

Measured by running the same target chain without the JUnit block, three times per class, after a
warm compile (logs `timing_lang63.txt`, `timing_time5.txt`):

| Project | Overhead (median) | Full class run (median) | Overhead share |
| --- | ---: | ---: | ---: |
| Lang | 0.468 s | 0.533 s | **87.8 %** |
| Time | 1.011 s | 1.180 s | **85.7 %** |

The protocol fixes, in advance, that Track B is analysed **only if** fixed overhead is below 50 % of
the median experiment cost. On these two classes it is 86–88 %. A 1-method Lang class (0.484 s) and
a 47-method Lang class (0.491 s) cost almost the same, which says the same thing from another angle:
the cost of a class run is the cost of starting Ant and the JVM, not the cost of the tests.

This is a pilot measurement on two classes. The formal decision uses the development-set medians.
But the direction is clear, and it is recorded here **before** any Track B analysis:
**Track B is very likely to be declared uninformative, and H2d untested.** That is a finding about
this benchmark and this harness, not a result about the selector.

## 10. Resource measurements

| Item | Value |
| --- | --- |
| Image size | 2.07 GB |
| Base image | 119 MB |
| Build cache after all builds | 2.25 GB (reclaimable with `docker builder prune`) |
| WSL filesystem used | 5.8 GB of the virtual disk |
| Windows `C:` free, before / after | 92.7 GB / 83.3 GB (**9.4 GB used** in total) |
| Peak `/work` in the pilot | 203 MB (3 bugs × 2 revisions) |
| Peak container memory, pre-flight | 71 MB |
| Peak container memory, gate | 337–429 MB |
| Peak container memory, pilot | 605 MB |
| Peak container memory, timing run | 781 MB (highest seen) |
| VM memory cap | 8 GB (`.wslconfig`), container cap 4 GB |
| Class run time | 0.48–1.25 s |
| Compile time | 4.2–6.6 s |

The 9.4 GB is above the 6–10 GB estimate in
[PHASE_2_2_ISOLATION_ASSESSMENT.md](PHASE_2_2_ISOLATION_ASSESSMENT.md) only at its upper edge, and it
stays far below the 20 GB cap. Most of it is the Docker build cache; pruning it would return about
1.1 GB. That prune was **not** done, because it would throw away the cached layers needed to rebuild
the image offline later.

## 11. Remaining limitations

Inherited from Phase 2.2 and still true:

1. **Docker is not a perfect security boundary.** Containers share the WSL kernel. A kernel bug can
   turn a container into root inside the VM.
2. The **real** boundary is the WSL VM, and it is not a proof. Escaping it needs a hypervisor bug.
3. **Side-channel attacks** (Spectre-class) are not addressed by this setup.
4. **Windows can read the WSL disk.** It is a file on `C:`. This hides the host from the container,
   not the container from Windows.
5. **The Docker daemon is root.** Anyone who can talk to `/var/run/docker.sock` controls the VM.
   That is why the research user is not in the `docker` group.
6. **A forgotten flag removes the safety.** Without `--network none` or `--read-only` the same image
   is far less safe. The safety lives in the command, not in the platform.
7. **The image build is not sandboxed.** Build steps ran with network access.

New in this phase:

8. **The image is not bit-for-bit reproducible.** The base is pinned by digest and the repository
   archive by sha256, but `apt` and `cpanm` fetch the current versions of their packages, and the
   WSL kernel comes from Windows Update (6.18.58.1 today). The digest in §6 identifies *this*
   build, not a recipe that will rebuild it byte for byte tomorrow.
9. **`init.sh` is not used** (see §6.1). Mutation analysis and test generation do not work in this
   image. Nothing in the protocol needs them.
10. **`/mnt/wslg` remains** despite `guiApplications=false` on WSL 3.0.5.0. It is WSL's own graphics
    bridge and exposes no Windows drive, but it is an extra mount that was meant to be gone.
11. **Ant and JUnit share one JVM** (`fork="no"`). A class run is one process, and classloaders are
    recreated per class, but static state outside classloaders could in principle leak between
    classes inside one run. One class per container run keeps this small.
12. **Timing excludes container start.** Each measured number starts at the `ant` call inside the
    container. Docker start-up (about 0.4 s) is not charged to the experiment. The protocol charges
    fixed overhead, so this is consistent, but it is a choice and it is recorded.
13. **No independent proof that the container never wrote to the host.** There is nothing mounted
    for it to write to, and `--read-only` refuses writes elsewhere. That is a design argument, not
    an audit of every system call.
14. **Antivirus interference is unknown.** Phase 2.1 recorded Avast and McAfee on this machine.
    Runtimes may be inflated. No scan was disabled or reconfigured, and none was measured against a
    clean baseline.

## 12. Exact reproduction instructions

On this machine, from Windows PowerShell (one elevation) and then Ubuntu:

```powershell
# 1. Once, as administrator, if WSL is absent: approve the UAC prompt.
wsl --install -d Ubuntu-24.04 --no-launch --web-download
# 2. No reboot was needed here. If Windows asks for one, save your work first.
wsl --status
wsl --list --verbose
```

`C:\Users\<you>\.wslconfig`:

```ini
[wsl2]
memory=8GB
processors=4
swap=2GB
guiApplications=false
```

Inside Ubuntu, as root (`wsl -d Ubuntu-24.04 -u root`):

```bash
# user
useradd -m -s /bin/bash chaosres
passwd chaosres                       # set a long random password, store it outside the repo
usermod -aG sudo chaosres

# /etc/wsl.conf
printf '[boot]\nsystemd=true\n\n[automount]\nenabled=false\n\n[interop]\nenabled=false\nappendWindowsPath=false\n\n[user]\ndefault=chaosres\n' > /etc/wsl.conf
wsl --shutdown                        # from PowerShell, then reopen Ubuntu

# docker
apt-get update && apt-get -y install ca-certificates curl gnupg
install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
chmod a+r /etc/apt/keyrings/docker.asc
# verify the fingerprint is 9DC8 5822 9FC7 DD38 854A E2D8 8D81 803C 0EBF CD88
printf 'Types: deb\nURIs: https://download.docker.com/linux/ubuntu\nSuites: noble\nComponents: stable\nArchitectures: amd64\nSigned-By: /etc/apt/keyrings/docker.asc\n' > /etc/apt/sources.list.d/docker.sources
apt-get update && apt-get -y install docker-ce docker-ce-cli containerd.io docker-buildx-plugin
systemctl enable --now docker
```

Build and run the image. The build context is `benchmarks/phase2` in this repository; copy it into
the VM over standard input, because the WSL distribution has no Windows drive mounted:

```powershell
# from the repository root
tar czf - -C CHAOSMIND/benchmarks/phase2 . | wsl -d Ubuntu-24.04 -u root -- bash -c `
  'rm -rf /opt/build/phase2 && mkdir -p /opt/build/phase2 && tar xzf - -C /opt/build/phase2'
```

```bash
# inside Ubuntu, as root
cd /opt/build/phase2
docker build -f docker/Dockerfile -t chaosmind/d4j:3.0.1 .

RUN="docker run --rm --network none --read-only \
  --mount type=tmpfs,dst=/work,tmpfs-size=3g,tmpfs-mode=1777 \
  --mount type=tmpfs,dst=/tmp,tmpfs-size=256m,tmpfs-mode=1777 \
  --memory=4g --cpus=2 --pids-limit=512 \
  --cap-drop=ALL --security-opt no-new-privileges \
  --user 1001:1001 chaosmind/d4j:3.0.1"

$RUN preflight                                  # expect 10 PASS, exit 0
$RUN versions                                   # tool versions and metadata checksums
$RUN gate Lang 63 5                             # expect "RESULT PASS"
$RUN pilot Lang:63 Lang:28 Time:5               # 3 bugs, 3 classes each
$RUN timing Lang 63 org.apache.commons.lang.time.DurationFormatUtilsTest 3
```

`$RUN` above is shell shorthand; the literal command is the `docker run ...` line without the
variable.

Rebuild time on this machine: about 6 minutes with a warm apt cache, about 12 minutes cold. Network
is needed only for the build.

## 13. What this phase did not do

- No evaluation bug (Math, Chart) was downloaded, checked out or run.
- No 1,200-episode experiment, no budget track, no selector, no analysis.
- No change to the research hypothesis, the likelihood model, the quotas or the selection rule.
- No change to any earlier research artefact, test or Phase 1 / 1.1 output.
- No paid service, API, cloud host or language model.
- No credentials, no personal file, no Windows user folder.
- No Windows security setting was read, changed or disabled.

## 14. Decision

**The environment gate is met.** The blocker recorded in Phase 2.1 is gone, and the first gate in
§17 of the protocol (container pre-flight, then the five-method validation, then a three-bug pilot)
is now passed with evidence in `experiments/phase2/phase2_3/`.

Two things follow, and both are honest limits rather than results:

1. The class unit **works**, so the method-level fallback is not needed.
2. Fixed overhead is **86–88 %** of a class run on the two classes measured. Under the rule fixed in
   Phase 2.1, Track B (equal wall-clock) will almost certainly be declared uninformative and H2d
   untested. The cost-aware comparison then rests on Track A (equal experiment count) alone.

The next step is a design question, not an installation: fix how costs are estimated, decide Track B
formally on the development set, build the selector harness and the static reference map with the
leak checks, and freeze them before any evaluation bug is touched. **No evaluation run should start
before that.** Nothing in this document authorises the full experiment.
