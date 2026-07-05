#!/bin/bash
# Wrapper script to run all AudioFudge test suites in parallel

echo "Starting parallel test execution using pytest-xdist..."

# Move to project root to ensure virtualenv and test paths resolve correctly
cd "$(dirname "$0")/.."

# '-n auto' automatically spawns one worker per available CPU core
# '--dist loadfile' groups tests by file so they aren't split weirdly across workers if they share fixtures
./venv/bin/python -m pytest -n auto --dist loadfile tests/

echo "Parallel test execution finished!"
