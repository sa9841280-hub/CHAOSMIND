# CHAOSMIND Phase 2.3 - pinned Defects4J research image.
#
# Base is pinned by digest, not by tag. Everything downloaded here happens once,
# during the build. The image then runs with --network none.
#
# Build (inside Ubuntu 24.04 on WSL2), from benchmarks/phase2:
#   sudo docker build -f docker/Dockerfile -t chaosmind/d4j:3.0.1 .
#
# Recorded facts about this image are in research/PHASE_2_3_ENVIRONMENT_SETUP.md.

FROM ubuntu@sha256:168a88cc61bdd95c8f871e3903d4e0a525e340c2b28a70dadd6d1503ecc7c391

ARG D4J_TAG=v3.0.1
ARG D4J_COMMIT=6d54320e0db5a357f9ab38a8e4d2e5aead7e1c09
ARG DEBIAN_FRONTEND=noninteractive

ENV LANG=C.UTF-8 \
    LC_ALL=C.UTF-8 \
    TZ=UTC \
    JAVA_HOME=/usr/lib/jvm/java-11-openjdk-amd64 \
    PATH=/opt/defects4j/framework/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin

# Only what Defects4J v3.0.1 needs. ant-optional supplies the <junit> task.
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        openjdk-11-jdk \
        ant ant-optional \
        subversion \
        git \
        perl \
        cpanminus \
        build-essential \
        ca-certificates \
        curl \
        unzip zip \
        iproute2 procps util-linux \
    && rm -rf /var/lib/apt/lists/*

# Defects4J at the pinned commit. The .git directory is removed so the image
# holds one exact tree, and the commit is checked before it is deleted.
RUN git clone --quiet https://github.com/rjust/defects4j.git /opt/defects4j \
    && cd /opt/defects4j \
    && git checkout --quiet "${D4J_COMMIT}" \
    && test "$(git rev-parse HEAD)" = "${D4J_COMMIT}" \
    && printf 'defects4j %s %s\n' "${D4J_TAG}" "${D4J_COMMIT}" > /opt/defects4j/PINNED \
    && rm -rf /opt/defects4j/.git

# Perl modules from the pinned cpanfile. Network is used here and only here.
RUN cd /opt/defects4j && cpanm --quiet --notest --installdeps . \
    && rm -rf /root/.cpanm

# Project repositories.
#
# Defects4J v3.0.1 has no "defects4j init" command: setup is init.sh, which
# downloads the official archive of all 17 project repositories plus Major,
# EvoSuite, Randoop and the Gradle caches. This study needs checkout, compile
# and test only, for the two development projects. So this image takes the same
# official archive and keeps two repositories, and creates the marker paths that
# framework/core/Constants.pm checks at start-up.
#
# Deviation from init.sh, recorded in research/PHASE_2_3_ENVIRONMENT_SETUP.md:
#   - Major is not installed. major/bin/ant is a symlink to the system ant, so
#     "ant" behaves exactly as a plain Apache Ant. Mutation analysis is unused.
#   - No test-generation tools (EvoSuite, Randoop) and no Gradle caches.
RUN set -eu; \
    cd /opt/defects4j/project_repos; \
    curl -fsSL -o repos.zip https://defects4j.org/downloads/defects4j-repos-v3.zip; \
    sha256sum repos.zip > /opt/defects4j/REPOS_ARCHIVE.sha256; \
    unzip -q repos.zip -d /tmp/repos; \
    cp -a /tmp/repos/defects4j/project_repos/commons-lang.git .; \
    cp -a /tmp/repos/defects4j/project_repos/joda-time.git .; \
    cp -a /tmp/repos/defects4j/project_repos/README .; \
    rm -rf /tmp/repos repos.zip; \
    mkdir -p /opt/defects4j/major/bin; \
    ln -s /usr/bin/ant /opt/defects4j/major/bin/ant; \
    mkdir -p /opt/defects4j/framework/lib/test_generation/generation \
             /opt/defects4j/framework/lib/test_generation/runtime \
             /opt/defects4j/framework/lib/build_systems/gradle/dists \
             /opt/defects4j/framework/lib/build_systems/gradle/deps; \
    du -sh /opt/defects4j/project_repos; \
    head -1 /opt/defects4j/project_repos/README

# Warm the directory-layout cache for the pilot revisions, because
# framework/core/Project.pm writes to framework/projects/<P>/layout.csv, and that
# tree is read only when the container runs.
RUN set -eu; \
    for spec in Lang:63 Lang:28 Time:5; do \
        p=${spec%%:*}; b=${spec##*:}; \
        for rev in b f; do \
            rm -rf /tmp/warm; \
            defects4j checkout -p "$p" -v "${b}${rev}" -w /tmp/warm >/dev/null; \
        done; \
        echo "layout warm-up ok: $p-$b"; \
    done; \
    rm -rf /tmp/warm

# The project repositories are read by the unprivileged user at run time.
# Git refuses to read a repository owned by another user ("dubious ownership"),
# so hand them to that user here, at build time.
RUN chown -R 1001:1001 /opt/defects4j/project_repos \
    && chmod -R a+rX /opt/defects4j

# Harness (read only at run time) and an unprivileged user.
COPY ant/run-entry.xml /opt/harness/ant/run-entry.xml
COPY container/entrypoint.sh /opt/harness/entrypoint.sh
RUN chmod 0444 /opt/harness/ant/run-entry.xml \
    && chmod 0555 /opt/harness/entrypoint.sh \
    && printf 'base=ubuntu@sha256:168a88cc61bdd95c8f871e3903d4e0a525e340c2b28a70dadd6d1503ecc7c391\nd4j_tag=%s\nd4j_commit=%s\n' "${D4J_TAG}" "${D4J_COMMIT}" > /opt/harness/build-info.txt \
    && chmod 0444 /opt/harness/build-info.txt \
    && useradd --uid 1001 --create-home --shell /bin/bash researcher

ENV HOME=/work
USER 1001:1001
WORKDIR /work

ENTRYPOINT ["/bin/bash", "/opt/harness/entrypoint.sh"]
