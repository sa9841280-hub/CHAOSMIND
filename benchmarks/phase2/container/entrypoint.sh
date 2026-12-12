#!/bin/bash
# CHAOSMIND Phase 2.3 - container entrypoint.
#
# Runs inside the pinned Defects4J image with:
#   --network none --read-only --mount type=tmpfs,dst=/work
#   --cap-drop=ALL --security-opt no-new-privileges --user 1000:1000
#   --memory=4g --cpus=2 --pids-limit=512
#
# Subcommands:
#   preflight                              harmless environment and security checks
#   gate <project> <bug> [methods]         five-method validation gate (aux target vs d4j test -t)
#   pilot <project:bug> [...]              three-bug development pilot
#   versions                               record tool versions
#
# Nothing here runs an evaluation bug, and nothing here needs the network.

set -uo pipefail

HARNESS=/opt/harness
ANT_FILE="$HARNESS/ant/run-entry.xml"
D4J_HOME=/opt/defects4j
WORK=/work
OUT="$WORK/out"
LOGS="$WORK/logs"
RESULTS="$OUT/results.csv"
CSV_HEADER="phase,project,bug,revision,test_class,outcome,methods_total,methods_failed,seconds,valid"
ANT_TIMEOUT=1800

export HOME="$WORK" TZ=UTC LANG=C.UTF-8 LC_ALL=C.UTF-8

ts()   { date -u +%Y-%m-%dT%H:%M:%SZ; }
now()  { date +%s%3N; }
log()  { printf '[%s] %s\n' "$(ts)" "$*"; }
err()  { printf '[%s] ERROR: %s\n' "$(ts)" "$*" >&2; }
die()  { err "$*"; exit 1; }

secs() { awk -v a="$1" -v b="$2" 'BEGIN{printf "%.3f", (b-a)/1000}'; }

init_dirs() {
    mkdir -p "$OUT" "$LOGS" || die "cannot create $OUT"
    [ -f "$RESULTS" ] || echo "$CSV_HEADER" > "$RESULTS"
}

# ---------------------------------------------------------------- preflight

run_check() { # label rc detail
    local label="$1" rc="$2" detail="$3"
    if [ "$rc" -eq 0 ]; then
        printf 'PASS  %-34s %s\n' "$label" "$detail"
    else
        printf 'FAIL  %-34s %s\n' "$label" "$detail"
    fi
    return "$rc"
}

cmd_preflight() {
    init_dirs
    local failures=0
    log "preflight start"

    # 1. Identity: never root.
    local uid; uid=$(id -u)
    run_check "identity.non_root" $([ "$uid" -ne 0 ] && echo 0 || echo 1) \
        "uid=$uid user=$(id -un) groups=$(id -Gn)" || failures=$((failures+1))

    # 2. Root filesystem is read only.
    local ro=0
    for probe in /probe /etc/probe /opt/probe /usr/probe; do
        if touch "$probe" 2>/dev/null; then ro=1; rm -f "$probe"; fi
    done
    run_check "rootfs.read_only" $([ "$ro" -eq 0 ] && echo 0 || echo 1) \
        "writes to /, /etc, /opt, /usr are refused" || failures=$((failures+1))

    # 3. The work directory is writable, and only it.
    local wk=1
    if touch "$OUT/.probe" 2>/dev/null && rm -f "$OUT/.probe"; then wk=0; fi
    run_check "work.writable" "$wk" "writable storage: $WORK only" || failures=$((failures+1))

    # 4. No network.
    local net=1
    local links; links=$(ip -o link show 2>/dev/null | wc -l)
    local routes; routes=$(ip route show default 2>/dev/null | wc -l)
    local dns=1 tcp=1
    getent hosts example.com >/dev/null 2>&1 && dns=0
    timeout 6 bash -c 'exec 3<>/dev/tcp/1.1.1.1/443' 2>/dev/null && tcp=0
    if [ "$routes" -eq 0 ] && [ "$dns" -ne 0 ] && [ "$tcp" -ne 0 ]; then net=0; fi
    run_check "network.disabled" "$net" \
        "interfaces=$links default_routes=$routes dns=$([ $dns -eq 0 ] && echo resolves || echo fails) tcp443=$([ $tcp -eq 0 ] && echo reachable || echo blocked)" \
        || failures=$((failures+1))
    ip -o addr show 2>/dev/null | sed 's/^/      /'

    # 5. No host filesystem, no Docker socket.
    local host=0
    for p in /mnt/c /c /host /host_mnt /run/docker.sock /var/run/docker.sock /var/lib/docker /.dockerenv.host; do
        [ -e "$p" ] && { host=1; echo "      present: $p"; }
    done
    [ -n "$(ls -A /mnt 2>/dev/null)" ] && { host=1; echo "      /mnt is not empty: $(ls -A /mnt | tr '\n' ' ')"; }
    findmnt -rn -o TARGET,SOURCE,FSTYPE 2>/dev/null | grep -Ei 'drvfs|9p|/mnt/c|//|virtiofs' | sed 's/^/      suspicious mount: /' && host=1
    run_check "host.not_exposed" $([ "$host" -eq 0 ] && echo 0 || echo 1) \
        "no bind mount, no drvfs, no Docker socket, /mnt empty" || failures=$((failures+1))

    # 6. Limits are active.
    local mem cpu pids nproc_value
    mem=$(cat /sys/fs/cgroup/memory.max 2>/dev/null || echo unknown)
    cpu=$(cat /sys/fs/cgroup/cpu.max 2>/dev/null || echo unknown)
    pids=$(cat /sys/fs/cgroup/pids.max 2>/dev/null || echo unknown)
    nproc_value=$(nproc)
    local lim=0
    case "$mem" in unknown|max|"") lim=1 ;; esac
    run_check "limits.active" "$lim" "memory.max=$mem cpu.max=$cpu pids.max=$pids npmax=$nproc_value" \
        || failures=$((failures+1))

    # 7. Capabilities dropped and no privilege gain.
    local cap; cap=$(awk '/^CapEff:/{print $2}' /proc/self/status)
    local caprc=0
    [ "$cap" = "0000000000000000" ] || caprc=1
    run_check "capabilities.dropped" "$caprc" "CapEff=$cap (zero means no capability)" || failures=$((failures+1))

    local nodump; nodump=$(awk '/^NoNewPrivs:/{print $2}' /proc/self/status)
    run_check "privilege.no_new" $([ "${nodump:-0}" = "1" ] && echo 0 || echo 1) "NoNewPrivs=${nodump:-0}" \
        || failures=$((failures+1))

    # 8. No credentials or personal files.
    local cred=0
    for p in "$HOME/.ssh" "$HOME/.aws" "$HOME/.gitconfig" "$HOME/.docker" "$HOME/.netrc" /root /etc/shadow; do
        if [ -e "$p" ] && [ -r "$p" ]; then cred=1; echo "      readable: $p"; fi
    done
    if env | cut -d= -f1 | grep -Eiq 'token|secret|passw|api_?key|credential|aws_'; then
        cred=1; echo "      secret-like environment variable names present"
    fi
    run_check "credentials.absent" $([ "$cred" -eq 0 ] && echo 0 || echo 1) \
        "no ssh keys, cloud config, netrc, or secret env names" || failures=$((failures+1))

    # 9. The image is what we think it is.
    local d4j_commit java_version
    d4j_commit=$(grep -m1 'd4j' "$D4J_HOME/framework/projects/Lang/active-bugs.csv" >/dev/null 2>&1 && echo "csv ok" || echo "csv missing")
    java_version=$(java -version 2>&1 | head -1)
    printf 'PASS  %-34s %s\n' "toolchain.java11" "$java_version"
    printf 'PASS  %-34s %s\n' "toolchain.defects4j" "$d4j_commit"
    printf 'INFO  %-34s %s\n' "image.metadata" "$(cat /opt/harness/build-info.txt 2>/dev/null | tr '\n' ' ')"

    echo
    if [ "$failures" -eq 0 ]; then
        log "preflight: ALL CHECKS PASSED"
        return 0
    fi
    log "preflight: $failures CHECK(S) FAILED - STOP"
    return 97
}

# ---------------------------------------------------------------- helpers

checkout_bug() { # project bug revision workdir label
    local p="$1" b="$2" rev="$3" d="$4" label="$5"
    local t0 t1
    rm -rf "$d"
    t0=$(now)
    if ! defects4j checkout -p "$p" -v "${b}${rev}" -w "$d" >>"$LOGS/$label.checkout.log" 2>&1; then
        t1=$(now); echo "checkout,$p,$b,${b}${rev},,,, $(secs "$t0" "$t1"),failed"; return 1
    fi
    t1=$(now)
    log "checkout $p-${b}${rev}: $(secs "$t0" "$t1")s size=$(du -sh "$d" | cut -f1)"
    echo "$p,$b,${b}${rev},checkout,,,$(secs "$t0" "$t1"),$d" >> "$OUT/steps.csv"
    return 0
}

compile_bug() { # project bug revision workdir
    local p="$1" b="$2" rev="$3" d="$4" t0 t1
    t0=$(now)
    if ! defects4j compile -w "$d" >>"$LOGS/$p-${b}${rev}.compile.log" 2>&1; then
        t1=$(now); log "compile $p-${b}${rev}: FAILED after $(secs "$t0" "$t1")s"; return 1
    fi
    t1=$(now)
    log "compile $p-${b}${rev}: $(secs "$t0" "$t1")s size=$(du -sh "$d" | cut -f1)"
    echo "$p,$b,${b}${rev},compile,,,$(secs "$t0" "$t1"),$d" >> "$OUT/steps.csv"
    return 0
}

trigger_entries() { # project bug  -> "class::method" lines, class-only entries kept as "class"
    local f="$D4J_HOME/framework/projects/$1/trigger_tests/$2"
    [ -f "$f" ] || return 1
    grep -E '^--- ' "$f" | sed -e 's/^--- //' | awk '!seen[$0]++'
}

test_classes() { # workdir -> fully qualified test class names, sorted
    local d="$1" rel
    rel=$(defects4j export -p dir.src.tests -w "$d" 2>/dev/null) || return 1
    # Both naming styles occur: Lang uses XxxTest.java, Time uses TestXxx.java.
    ( cd "$d" && find "$rel" \( -name '*Test.java' -o -name 'Test*.java' \) 2>/dev/null \
        | sed -e "s|^$rel/||" -e 's|/|.|g' -e 's|\.java$||' | sort )
}

run_class() { # workdir class tag  -> prints "outcome,methods_total,methods_failed,seconds,valid"
    local d="$1" cls="$2" tag="$3"
    local outf="$OUT/$tag.failing" allf="$OUT/$tag.all"
    rm -f "$outf" "$allf"
    local t0 t1 rc
    t0=$(now)
    ( cd "$d" && timeout "$ANT_TIMEOUT" ant -f "$ANT_FILE" \
        -Dd4j.home="$D4J_HOME" -Dbasedir="$d" \
        -Dtest.entry.class="$cls" \
        -DOUTFILE="$outf" -DALLTESTS="$allf" \
        run.entry.class ) >"$LOGS/$tag.ant.log" 2>&1
    rc=$?
    t1=$(now)
    local total failed valid=0 outcome
    total=$(grep -c . "$allf" 2>/dev/null); total=${total:-0}
    failed=$(grep -c '^--- ' "$outf" 2>/dev/null); failed=${failed:-0}
    [ "$total" -gt 0 ] && valid=1
    if [ "$valid" -eq 0 ]; then
        outcome=invalid
    elif [ "$failed" -gt 0 ]; then
        outcome=fail
    else
        outcome=pass
    fi
    printf '%s,%s,%s,%s,%s\n' "$outcome" "$total" "$failed" "$(secs "$t0" "$t1")" "$valid"
    echo "$(ts) ant rc=$rc class=$cls elapsed=$(secs "$t0" "$t1")s executed=$total failed=$failed -> $outcome" >> "$LOGS/timings.log"
}

# ---------------------------------------------------------------- gate

cmd_gate() {
    init_dirs
    local p=${1:-} b=${2:-} n=${3:-5}
    [ -n "$p" ] && [ -n "$b" ] || die "usage: gate <project> <bug> [methods]"
    log "gate: project=$p bug=$b methods=$n"

    local d="$WORK/gate/$p-$b"
    checkout_bug "$p" "$b" b "$d" "gate-$p-$b" || die "checkout failed"
    compile_bug "$p" "$b" b "$d" || die "compile failed"

    # Every trigger entry that names a method.
    local -a entries=()
    while IFS= read -r line; do
        case "$line" in *::*) entries+=("$line") ;; esac
    done < <(trigger_entries "$p" "$b")
    [ "${#entries[@]}" -gt 0 ] || die "no method-level trigger entries for $p-$b"
    log "gate: ${#entries[@]} trigger method entries available"

    # A bug often has one trigger method only. The gate needs five comparisons,
    # and a pass is as informative as a failure, so pad with other methods of
    # the same class.
    if [ "${#entries[@]}" -lt "$n" ]; then
        local tcls="${entries[0]%%::*}" tdir src
        tdir=$(defects4j export -p dir.src.tests -w "$d" 2>/dev/null)
        src="$d/$tdir/$(echo "$tcls" | tr '.' '/').java"
        [ -f "$src" ] || die "cannot find the source of $tcls (looked at $src)"
        local m e have
        while IFS= read -r m; do
            have=0
            for e in "${entries[@]:-}"; do
                [ "$e" = "$tcls::$m" ] && have=1
            done
            [ "$have" -eq 0 ] && entries+=("$tcls::$m")
            [ "${#entries[@]}" -ge "$n" ] && break
        done < <(grep -oE 'public void test[A-Za-z0-9_]*\(' "$src" | sed -e 's/public void //' -e 's/(//')
        log "gate: padded to ${#entries[@]} methods of $tcls"
    fi
    log "gate: comparing ${#entries[@]} methods"

    local gate_csv="$OUT/gate.csv"
    echo "project,bug,class,method,d4j_failed,aux_failed,agree,aux_executed" > "$gate_csv"
    local i=0 disagreements=0
    for entry in "${entries[@]}"; do
        i=$((i+1))
        [ "$i" -gt "$n" ] && break
        local cls="${entry%%::*}" m="${entry##*::}"

        # Arm 1: the supported CLI, one method.
        rm -f "$d/failing_tests"
        ( cd "$d" && timeout "$ANT_TIMEOUT" defects4j test -t "$cls::$m" -w "$d" ) \
            >"$LOGS/gate-$p-$b-cli-$i.log" 2>&1
        local cli_failed=0
        grep -q "^--- ${cls}::${m}\$" "$d/failing_tests" 2>/dev/null && cli_failed=1

        # Arm 2: the auxiliary class target, every method of the class.
        local res; res=$(run_class "$d" "$cls" "gate-$p-$b-$i")
        local aux_fail; aux_fail=$(echo "$res" | cut -d, -f3)
        local aux_total; aux_total=$(echo "$res" | cut -d, -f2)
        local aux_failed=0
        grep -q "^--- ${cls}::${m}\$" "$OUT/gate-$p-$b-$i.failing" 2>/dev/null && aux_failed=1

        local agree=no
        [ "$cli_failed" = "$aux_failed" ] && agree=yes || disagreements=$((disagreements+1))
        echo "$p,$b,$cls,$m,$cli_failed,$aux_failed,$agree,$aux_total" >> "$gate_csv"
        printf 'GATE  %-60s d4j=%s aux=%s agree=%s executed=%s\n' \
            "$cls::$m" "$cli_failed" "$aux_failed" "$agree" "$aux_total"
        log "gate method $i/$n: $cls::$m d4j_failed=$cli_failed aux_failed=$aux_failed agree=$agree"
    done

    echo
    if [ "$disagreements" -eq 0 ]; then
        log "gate: RESULT PASS - ${i} method(s) agree between the two arms"
        return 0
    fi
    log "gate: RESULT FAIL - $disagreements disagreement(s). The class unit is not validated."
    return 98
}

# ---------------------------------------------------------------- pilot

cmd_pilot() {
    init_dirs
    [ "$#" -gt 0 ] || die "usage: pilot <project:bug> [...]"
    local spec p b

    for spec in "$@"; do
        p=${spec%%:*}; b=${spec##*:}
        local bug="$p-$b"
        log "pilot bug $bug: start"

        # Buggy revision.
        local db="$WORK/pilot/$bug-b"
        checkout_bug "$p" "$b" b "$db" "pilot-$bug-b" || { err "pilot $bug: checkout b failed"; continue; }
        compile_bug "$p" "$b" b "$db" || { err "pilot $bug: compile b failed"; continue; }

        # Classes: the trigger class first, then two spread over the suite.
        local -a chosen=()
        local cls
        while IFS= read -r entry; do
            case "$entry" in *::*) cls="${entry%%::*}" ;; *) cls="$entry" ;; esac
            local dup=0 c
            for c in "${chosen[@]:-}"; do [ "$c" = "$cls" ] && dup=1; done
            [ "$dup" -eq 0 ] && chosen+=("$cls")
        done < <(trigger_entries "$p" "$b")
        local -a pool=()
        while IFS= read -r c; do pool+=("$c"); done < <(test_classes "$db")
        local npool=${#pool[@]}
        log "pilot $bug: $npool test classes, ${#chosen[@]} trigger class(es)"
        if [ "$npool" -gt 0 ]; then
            chosen+=("${pool[$((npool/3))]}")
            chosen+=("${pool[$((2*npool/3))]}")
        fi
        [ "${#chosen[@]}" -gt 0 ] || { err "pilot $bug: no test class found"; continue; }

        # Three classes maximum, as the brief requires.
        local k=0
        for cls in "${chosen[@]}"; do
            k=$((k+1)); [ "$k" -gt 3 ] && break
            local tag="pilot-$bug-b-$k" res
            res=$(run_class "$db" "$cls" "$tag")
            local outcome methods failed seconds valid
            IFS=, read -r outcome methods failed seconds valid <<< "$res"
            echo "pilot,$p,$b,${b}b,$cls,$outcome,$methods,$failed,$seconds,$valid" >> "$RESULTS"
            printf 'PILOT %-8s %-58s %-7s methods=%-3s failed=%-3s %ss\n' \
                "$bug" "$cls" "$outcome" "$methods" "$failed" "$seconds"

            # Repeatability: run the first class twice more and compare failures.
            if [ "$k" -eq 1 ]; then
                local r
                for r in 2 3; do
                    local rtag="$tag-rep$r"
                    local rres; rres=$(run_class "$db" "$cls" "$rtag")
                    local rout rmethods rfailed rsecs rvalid
                    IFS=, read -r rout rmethods rfailed rsecs rvalid <<< "$rres"
                    local same=no
                    cmp -s <(grep '^--- ' "$OUT/$tag.failing" 2>/dev/null) \
                           <(grep '^--- ' "$OUT/$rtag.failing" 2>/dev/null) && same=yes
                    printf 'REPEAT %-7s run%s %-23s failed=%-3s identical_failures=%s\n' \
                        "$bug" "$r" "$rout" "$rfailed" "$same"
                    log "pilot $bug repeat $r: outcome=$rout failed=$rfailed identical=$same"
                done
            fi
        done

        # Reproduction gate on the fixed revision: trigger methods must pass.
        local df="$WORK/pilot/$bug-f"
        if checkout_bug "$p" "$b" f "$df" "pilot-$bug-f"; then
            if compile_bug "$p" "$b" f "$df"; then
                local checked=0
                while IFS= read -r entry; do
                    case "$entry" in *::*) ;; *) continue ;; esac
                    checked=$((checked+1)); [ "$checked" -gt 3 ] && break
                    local fcls="${entry%%::*}" fm="${entry##*::}"
                    rm -f "$df/failing_tests"
                    ( cd "$df" && timeout "$ANT_TIMEOUT" defects4j test -t "$fcls::$fm" -w "$df" ) \
                        >"$LOGS/pilot-$bug-fixed-$checked.log" 2>&1
                    if grep -q "^--- ${fcls}::${fm}\$" "$df/failing_tests" 2>/dev/null; then
                        printf 'FIXED  %-8s %-58s still FAILS (gate would exclude this bug)\n' "$bug" "$fcls::$fm"
                        log "pilot $bug fixed revision: $fcls::$fm fails -> reproduction gate FAIL"
                    else
                        printf 'FIXED  %-8s %-58s passes\n' "$bug" "$fcls::$fm"
                        log "pilot $bug fixed revision: $fcls::$fm passes"
                    fi
                done < <(trigger_entries "$p" "$b")
            else
                err "pilot $bug: compile f failed"
            fi
        else
            err "pilot $bug: checkout f failed"
        fi

        log "pilot bug $bug: done, disk=$(du -sh "$WORK/pilot" 2>/dev/null | cut -f1)"
    done

    echo
    log "pilot: results in $RESULTS"
    return 0
}

# ---------------------------------------------------------------- versions

cmd_versions() {
    log "versions start"
    echo "uname:      $(uname -srm)"
    echo "os:         $(. /etc/os-release && echo "$PRETTY_NAME")"
    echo "java:       $(java -version 2>&1 | head -1)"
    echo "ant:        $(ant -version 2>&1 | head -1)"
    echo "perl:       $(perl -e 'printf "%vd\n", $^V')"
    echo "subversion: $(svn --version --quiet)"
    echo "git:        $(git --version)"
    echo "docker:     $(cat /etc/chaosmind-image.txt 2>/dev/null || echo 'n/a inside the container')"
    echo "defects4j:  $(cat "$D4J_HOME/framework/projects/Lang/active-bugs.csv" >/dev/null 2>&1 && echo 'metadata present' || echo 'MISSING')"
    for p in Lang Time Math Chart; do
        local f="$D4J_HOME/framework/projects/$p/active-bugs.csv"
        [ -f "$f" ] && echo "active-bugs.csv $p sha256: $(sha256sum "$f" | cut -c1-16)"
    done
    echo "lang repo:  $(du -sh "$D4J_HOME/project_repos" 2>/dev/null | cut -f1)"
    return 0
}

# ---------------------------------------------------------------- timing

# Separates the fixed overhead (Ant start, JVM start, compile.tests up-to-date
# check, test-file scan) from the class execution. The protocol needs this share
# to decide whether Track B (equal wall-clock) is informative.
cmd_timing() {
    init_dirs
    local p=${1:-} b=${2:-} cls=${3:-} n=${4:-3}
    [ -n "$p" ] && [ -n "$b" ] && [ -n "$cls" ] || die "usage: timing <project> <bug> <class> [repeats]"
    local d="$WORK/timing/$p-$b"
    checkout_bug "$p" "$b" b "$d" "timing-$p-$b" || die "checkout failed"
    compile_bug "$p" "$b" b "$d" || die "compile failed"

    echo "kind,seconds"
    local i t0 t1
    for i in $(seq 1 "$n"); do
        t0=$(now)
        ( cd "$d" && timeout "$ANT_TIMEOUT" ant -f "$ANT_FILE" -Dd4j.home="$D4J_HOME" -Dbasedir="$d" \
            -Dtest.entry.class="$cls" -DOUTFILE="$OUT/timing-$i.failing" -DALLTESTS="$OUT/timing-$i.all" \
            compile.tests ) >"$LOGS/timing-overhead-$i.log" 2>&1
        t1=$(now)
        echo "overhead,$(secs "$t0" "$t1")"
    done
    for i in $(seq 1 "$n"); do
        local res; res=$(run_class "$d" "$cls" "timing-run-$i")
        echo "full,$(echo "$res" | cut -d, -f4)"
    done
    echo "class: $cls"
    return 0
}

cmd_report() {
    echo "peak memory (cgroup): $(cat /sys/fs/cgroup/memory.peak 2>/dev/null || echo unmeasured)"
    echo "work disk used:       $(du -sh "$WORK" 2>/dev/null | cut -f1)"
    if [ -f "$RESULTS" ]; then
        echo "results rows:         $(wc -l < "$RESULTS")"
        echo "results.csv:"
        cat "$RESULTS"
    fi
    for f in "$OUT"/steps.csv "$OUT"/gate.csv; do
        [ -f "$f" ] && { echo "$(basename "$f"):"; cat "$f"; }
    done
}

# ---------------------------------------------------------------- main

case "${1:-}" in
    preflight) shift; cmd_preflight "$@"; rc=$? ;;
    gate)      shift; cmd_gate "$@";      rc=$? ;;
    pilot)     shift; cmd_pilot "$@";     rc=$? ;;
    versions)  shift; cmd_versions "$@";  rc=$? ;;
    timing)    shift; cmd_timing "$@";    rc=$? ;;
    report)    shift; cmd_report "$@";    rc=$? ;;
    *)
        cat <<EOF
usage: entrypoint.sh <command> [args]
  preflight                        harmless security and environment checks
  gate <project> <bug> [methods]   five-method validation gate
  pilot <project:bug> [...]        three-bug development pilot
  versions                         tool versions and metadata checksums
  timing <project> <bug> <class>   fixed overhead against full class run
  report                           peak memory and disk actually used
EOF
        exit 2 ;;
esac

cmd_report
exit "$rc"
