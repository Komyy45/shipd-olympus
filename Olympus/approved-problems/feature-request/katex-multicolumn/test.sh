#!/bin/bash
set -e

if [ "$1" = "base" ]; then
    npx jest --testPathPattern='test/.*-spec\.ts$' --testPathIgnorePatterns='test/multicolumn-spec\.ts$' --colors 2>&1
elif [ "$1" = "new" ]; then
    npx jest --testPathPattern='test/multicolumn-spec\.ts$' --colors 2>&1
else
    echo "Usage: ./test.sh [base|new]"
    exit 1
fi
