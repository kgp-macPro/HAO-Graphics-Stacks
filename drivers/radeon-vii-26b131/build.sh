#!/bin/sh
# Offline helper build. It does not patch, install, sign or boot any system file.
set -eu
here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
out=${1:?usage: build.sh NEW_OUTPUT_DIRECTORY}
test ! -e "$out" || { echo "output already exists: $out" >&2; exit 1; }
mkdir -p "$out"
clang=$(/usr/bin/xcrun --sdk macosx --find clang)
sdk=$(/usr/bin/xcrun --sdk macosx --show-sdk-path)
"$clang" -isysroot "$sdk" -arch x86_64 -mmacosx-version-min=26.0 -O2 -fobjc-arc \
  -dynamiclib -install_name '@loader_path/rbfix.dylib' \
  -framework Foundation -framework Metal -framework CoreFoundation \
  -I "$here/src" "$here/src/StatusRenderBoxFix.m" \
  "$here/src/DestinationRead.m" -o "$out/rbfix.dylib"
"$clang" -isysroot "$sdk" -arch x86_64 -mmacosx-version-min=26.0 -O2 -fobjc-arc \
  -dynamiclib -install_name '@loader_path/../Frameworks/libHAOMPSGraphHeap.dylib' \
  -framework Foundation -framework Metal \
  "$here/src/mpsgraph-heap.m" -o "$out/libHAOMPSGraphHeap.dylib"
echo "Built two offline x86_64 helpers in $out; nothing was installed."
