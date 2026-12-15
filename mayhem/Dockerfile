# syntax=docker/dockerfile:1.7
#
# Commit image for KawaiiPhysics. The plugin's C++ needs Unreal Engine (not obtainable here), so the
# fuzzed code is the engine-free, stdlib-only Python module
# Plugins/KawaiiPhysics/Content/Python/kawaii_physics_toolset/motion_metrics.py, driven by an Atheris
# (libFuzzer) harness behind a small ELF launcher.
FROM ghcr.io/savantenvs/base:20261023

ARG COMMIT
ARG REPO_URL
ARG SOURCE_DATE_EPOCH
ARG SANITIZER_FLAGS
ARG MAYHEM_JOBS=

# Atheris is installed ONCE here, pinned, into the system python3 (root-owned site-packages, so
# it is $HOME-independent and present for the air-gapped build.sh re-run, which needs no network).
ARG ATHERIS_VERSION=3.0.0
USER root
RUN [ -n "$SOURCE_DATE_EPOCH" ] && repro-sources-list.sh || true ; \
    apt-get update && apt-get install -yq --no-install-recommends python3-dev python3-pip \
    && rm -rf /var/lib/apt/lists/* \
    && python3 -m pip install --no-cache-dir --break-system-packages "atheris==${ATHERIS_VERSION}" \
    && python3 -c "import atheris"
USER mayhem

WORKDIR /mayhem
COPY --chown=2000:2000 . /mayhem

RUN bash mayhem/build.sh
RUN if [ -f mayhem/test.sh ]; then bash mayhem/test.sh; else echo "no mayhem/test.sh"; fi

LABEL org.opencontainers.image.source="${REPO_URL}" \
      org.opencontainers.image.revision="${COMMIT}" \
      rlenv.tier="commit" \
      rlenv.source_date_epoch="${SOURCE_DATE_EPOCH}" \
      rlenv.user="mayhem"

USER mayhem
WORKDIR /mayhem
