[![GitHub release](https://img.shields.io/github/release/TU-Darmstadt-APQ/lab_temperature-Backend.svg)](../../releases/latest)
[![CI workflow](https://img.shields.io/github/actions/workflow/status/TU-Darmstadt-APQ/lab_temperature-Backend/ci.yml?branch=master&label=ci&logo=github)](../../actions?workflow=ci)
[![code style](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![License: GPL v3](https://img.shields.io/badge/License-GPL%20v3-blue.svg)](LICENSE)
[![Docker](https://img.shields.io/badge/docker-%230db7ed.svg?style=flat&logo=docker&logoColor=white)](../../pkgs/container/lab_temperature-backend)
# Labnode PID Demo

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->

## Contents

- [Versioning](#versioning)

<!-- END doctoc -->

## Versioning
I use [SemVer](http://semver.org/) for versioning. For the versions available, see the
[tags on this repository](../../tags).

The version is not stored in the source code. It is taken from the git tag by
[setuptools-scm](https://setuptools-scm.readthedocs.io/). To release a new version, push a new tag, e.g. `0.13.0`. The
Docker image built from it reports version 0.13.0. Commits after a tag get a development version like `0.13.1.dev3`.

When running the daemon from a git checkout, write `_version.py` first:
```bash
python3 -m pip install --group version
python3 -m setuptools_scm --force-write-version-files
```
