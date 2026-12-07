# The tag is pinned by digest, so a build always starts from the reviewed base image. Dependabot (docker ecosystem)
# opens a pull request for a new Alpine release or a rebuilt image.
FROM alpine:3.24.4@sha256:f59abe656b692d901e184be3445e084786602108599d2a51d229c0f5a48c71bf AS base
# The UID and GID of the unprivileged user can be changed at build time
ARG WORKER_USER_ID=5555
ENV APP_USER=worker \
    APP_USER_ID=${WORKER_USER_ID} \
    WORK_DIR=/app \
    VIRTUAL_ENV=/opt/venv \
    PYTHON_VERSION=3.14.10

# Minimal Python from Alpine's repos (shared by all stages), frozen to the
# PYTHON_VERSION minor series ("~=" is apk's fuzzy match, so 3.14 -> 3.14.x).
# PYTHON_VERSION is bumped to the latest patch by the "Update Python version" workflow.
# The venv symlinks to /usr/bin/python3, so every stage needs this same package.
RUN apk --no-cache add "python3~=${PYTHON_VERSION}"

# ============================================
# Stage 1: Build stage
# ============================================
FROM base AS builder

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Install build dependencies
RUN apk --no-cache upgrade \
    && apk add --no-cache py3-pip

# Create virtual environment WITHOUT pip/setuptools. Packages are installed from
# the builder's system pip via `pip --python`, so the venv never contains pip.
RUN python3 -m venv --without-pip $VIRTUAL_ENV
ENV PATH="$VIRTUAL_ENV/bin:$PATH"

# Build files
COPY . ${WORK_DIR}
WORKDIR ${WORK_DIR}
# Dependencies come from the hash-pinned requirements.txt, so a build installs exactly the reviewed files. The
# project itself is then installed without resolving dependencies, and `pip check` fails the build if
# requirements.txt no longer satisfies the ranges in pyproject.toml.
# The project contains no Python modules (`py-modules = []`), the daemon is started from the source tree. There is no
# git metadata here for setuptools-scm, and the version of this metadata-only package does not matter, so it gets a
# fixed placeholder. The leftovers of building the package are not needed in the image.
RUN pip --python $VIRTUAL_ENV/bin/python install --require-hashes -r requirements.txt \
    && SETUPTOOLS_SCM_PRETEND_VERSION=0.0.0 pip --python $VIRTUAL_ENV/bin/python install --no-deps . \
    && pip --python $VIRTUAL_ENV/bin/python check \
    && rm -rf build ./*.egg-info

# The version of the daemon, e.g. 0.13.0 or 0.13.1.dev3. The CI/CD pipeline derives it from the git tags with
# setuptools-scm. The build context contains no git metadata, so it is passed as a build argument.
ARG VERSION=unknown
RUN printf '__version__ = "%s"\n' "${VERSION}" > _version.py

# ============================================
# Stage 2: Production stage
# ============================================
FROM base AS prod
LABEL maintainer="Patrick Baus <patrick.baus@physik.tu-darmstadt.de>" \
      description="Labnode PID controller daemon"

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="$VIRTUAL_ENV/bin:$PATH"

# Install runtime deps and add an unprivileged user with a fixed UID/GID
RUN apk --no-cache upgrade \
    && addgroup -g ${APP_USER_ID} ${APP_USER} \
    && adduser -D -u ${APP_USER_ID} -G ${APP_USER} ${APP_USER}

# Copy virtual environment from builder
COPY --from=builder $VIRTUAL_ENV $VIRTUAL_ENV
# Copy application code. It stays owned by root, so the unprivileged runtime user can read but not modify it.
COPY --from=builder ${WORK_DIR} ${WORK_DIR}
WORKDIR ${WORK_DIR}

# Switch to non-root user
USER ${APP_USER}

CMD ["python3", "-OO", "temperature_controller.py"]
