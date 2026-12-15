#!/bin/sh
# Runs SimplePolyformChecker (megl-polyforms/) on the entries of Table 1 as found by this program
# (Table 1 of the first arXiv version, arXiv:2603.18638v1), inside A_{p,q}(3) (RINGS = 2), with
# TILES = the tabulated number of tiles, and prints each command and its output.
# Only the 36 entries whose run finishes within 3 minutes are listed (about 3.5 minutes in total);
# see README.md for the other four.
#
# Usage:  ./build_java.sh && ./table1_java.sh > run.txt
#         diff run.txt expected_output/SimplePolyformChecker.txt
set -eu

cd "$(dirname "$0")"
if [ ! -f build/classes/SimplePolyformChecker.class ]; then
    echo "table1_java.sh: run ./build_java.sh first." >&2
    exit 1
fi

run() {
    echo "\$ java -cp build/classes SimplePolyformChecker $*"
    java -cp build/classes SimplePolyformChecker "$@"
    echo
}

# p q RINGS TILES, by tessellation (columns of Table 1) and number of holes h = 1, ..., 5 (rows)
for cell in \
    "3 7 2 11" "3 7 2 18" "3 7 2 25" "3 7 2 31" "3 7 2 39" \
    "3 8 2 13" "3 8 2 22" "3 8 2 31" "3 8 2 40" "3 8 2 48" \
    "4 5 2 10" "4 5 2 17" "4 5 2 24" "4 5 2 31" "4 5 2 38" \
    "4 6 2 13" "4 6 2 23" "4 6 2 33" "4 6 2 42" "4 6 2 52" \
    "5 4 2 9"  "5 4 2 15" "5 4 2 21" "5 4 2 27" "5 4 2 33" \
    "5 5 2 13" "5 5 2 23" "5 5 2 33" \
    "6 4 2 11" "6 4 2 19" "6 4 2 27" \
    "7 3 2 7"  "7 3 2 12" "7 3 2 17" "7 3 2 22" "7 3 2 26"
do
    # word splitting of $cell into the four arguments is intended
    # shellcheck disable=SC2086
    run $cell
done
