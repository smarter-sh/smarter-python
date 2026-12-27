#!/usr/bin/env bash
#------------------------------------------------------------------------------
# Write a release's version into smarter/__version__.py, which pyproject.toml
# reads.
#
# semantic-release runs it on main, before it commits the file (release.config.js).
# The Release workflow's dist job runs it on every release, before it builds, so
# that a prerelease from alpha or beta, whose tag commits no version, builds with
# its own version too.
#
# Usage: scripts/write_version.sh 1.2.0-alpha.1
#------------------------------------------------------------------------------
set -euo pipefail

VERSION="${1:?usage: scripts/write_version.sh <version>}"
printf '"""The version of the package."""\n\n# DO NOT EDIT.\n# Managed by semantic-release, through release.config.js.\n__version__ = "%s"\n' "$VERSION" \
  > smarter/__version__.py
