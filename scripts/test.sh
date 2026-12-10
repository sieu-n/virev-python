#!/usr/bin/env bash
# turbo's virev-sdk-python#test: the unit and drift tests on Python 3.9 (.python-version). Under CI the junit file goes
# into the job log as suite virev-sdk-python#test (scripts/ci/junit-log.sh, scripts/ci/junit-suites.mjs), red or green.
set -euo pipefail
cd "$(dirname "$0")/.."
junit=$(mktemp -d "${RUNNER_TEMP:-/tmp}/virev-sdk-python.XXXXXX")
log_junit() {
  if [ -n "${CI:-}" ] && [ -f "$junit/junit.xml" ]; then
    bash ../../scripts/ci/junit-log.sh 'virev-sdk-python#test' "$junit/junit.xml" || echo "::warning::junit-log.sh exited $?, so virev-sdk-python#test is not in the log"
  fi
  rm -rf "$junit"
}
trap log_junit EXIT
uv run --frozen pytest -q --junitxml="$junit/junit.xml"
