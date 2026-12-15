#!/bin/sh
# Compiles the MEGL polyforms package (megl-polyforms/) from source into build/classes.
#
# Requires a Java Development Kit, version 16 or later, with javac and java on the PATH.
# Usage:  ./build_java.sh
# Then, for example:  java -cp build/classes SimplePolyformChecker 5 4 2 9
set -eu

cd "$(dirname "$0")"
SRC=megl-polyforms
OUT=build/classes

if ! javac -version >/dev/null 2>&1; then
    echo "build_java.sh: no working javac on the PATH; install a JDK, version 16 or later." >&2
    exit 1
fi

rm -rf "$OUT"
mkdir -p "$OUT"
javac -d "$OUT" "$SRC"/*.java "$SRC"/megl/polyforms/*.java
echo "Compiled with $(javac -version 2>&1) into $OUT."
echo "Example:  java -cp $OUT SimplePolyformChecker 5 4 2 9"
