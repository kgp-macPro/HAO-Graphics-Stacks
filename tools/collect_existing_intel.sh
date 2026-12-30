#!/bin/bash
# Read-only inventory for an existing HAO Intel installation. No admission claim.
set -u
umask 077

usage() {
  printf 'Usage: /bin/bash %s --family kaby|broadwell [--output-parent directory]\n' "$0"
}
family=
parent="$HOME/Desktop"
while [ "$#" -gt 0 ]; do
  case "$1" in
    --family|--output-parent)
      [ "$#" -ge 2 ] || { usage >&2; exit 2; }
      case "$1" in --family) family="$2" ;; *) parent="$2" ;; esac
      shift 2 ;;
    --help|-h) usage; exit 0 ;;
    *) usage >&2; exit 2 ;;
  esac
done
case "$family" in kaby|broadwell) ;; *) usage >&2; exit 2 ;; esac
[ "$EUID" -ne 0 ] || { printf 'Run as your normal user, without sudo.\n' >&2; exit 2; }
[ -d "$parent" ] && [ -w "$parent" ] || { printf 'Output parent must be an existing writable directory.\n' >&2; exit 2; }
parent=$(cd "$parent" && /bin/pwd -P) || exit 2
report=$(/usr/bin/mktemp -d "$parent/hao-${family}-existing.XXXXXXXX") || exit 1
capture() {
  local name="$1" result
  shift
  "$@" > "$report/$name" 2>&1
  result=$?
  printf '%s\t%s\n' "$result" "$name" >> "$report/command-status.tsv"
  return 0
}
printf 'exit_status\tfile\n' > "$report/command-status.tsv"
printf '%s\n' "$family" > "$report/requested-family.txt"
capture system-version.txt /usr/bin/sw_vers
capture darwin.txt /usr/bin/uname -a
capture cpu.txt /usr/sbin/sysctl -n machdep.cpu.brand_string
capture displays.txt /usr/sbin/system_profiler -timeout 15 SPDisplaysDataType
capture pci.txt /usr/sbin/ioreg -l -w 0 -r -c IOPCIDevice
capture loaded-kexts.txt /usr/bin/kmutil showloaded --list-only
capture boot-volume.plist /usr/sbin/diskutil info -plist /
capture snapshots.txt /usr/sbin/diskutil apfs listSnapshots /

ext=/System/Library/Extensions
if [ "$family" = kaby ]; then
  bundles=(AppleIntelKBLGraphics.kext AppleIntelKBLGraphicsFramebuffer.kext
    AppleIntelCFLGraphicsFramebuffer.kext AppleIntelKBLGraphicsMTLDriver.bundle
    AppleIntelKBLGraphicsGLDriver.bundle AppleIntelKBLGraphicsVADriver.bundle
    AppleIntelKBLGraphicsVAME.bundle AppleIntelGraphicsShared.bundle)
else
  bundles=(AppleIntelBDWGraphics.kext AppleIntelBDWGraphicsFramebuffer.kext
    AppleIntelBDWGraphicsMTLDriver.bundle AppleIntelBDWGraphicsGLDriver.bundle
    AppleIntelBDWGraphicsVADriver.bundle AppleIntelBDWGraphicsVAME.bundle
    AppleIntelGraphicsShared.bundle)
fi
bundles+=(/System/Library/PrivateFrameworks/RenderBox.framework)
printf '' > "$report/file-sha256.txt"
printf '' > "$report/path-metadata.txt"
printf '' > "$report/macho-headers-and-dependencies.txt"
printf '' > "$report/signatures.txt"
printf '' > "$report/missing-or-unreadable.txt"

inspect_file() {
  local path="$1" kind status
  if [ ! -r "$path" ]; then
    printf '%s\n' "$path" >> "$report/missing-or-unreadable.txt"
    return
  fi
  /usr/bin/shasum -a 256 "$path" >> "$report/file-sha256.txt" 2>> "$report/missing-or-unreadable.txt"
  kind=$(/usr/bin/file -b "$path" 2>/dev/null)
  case "$kind" in
    *Mach-O*)
      {
        printf '\nFILE %s\n' "$path"
        /usr/bin/otool -hv "$path"
        /usr/bin/otool -L "$path"
        /usr/bin/otool -l "$path"
      } >> "$report/macho-headers-and-dependencies.txt" 2>&1
      {
        printf '\nMACH-O %s\n' "$path"
        /usr/bin/codesign --verify --strict --verbose=2 "$path"
        status=$?
        printf 'exit_status=%s\n' "$status"
      } >> "$report/signatures.txt" 2>&1 ;;
  esac
}

for name in "${bundles[@]}"; do
  case "$name" in /*) bundle="$name" ;; *) bundle="$ext/$name" ;; esac
  if [ ! -d "$bundle" ]; then
    printf '%s\n' "$bundle" >> "$report/missing-or-unreadable.txt"
    continue
  fi
  {
    printf '\nCODE OBJECT %s\n' "$bundle"
    /usr/bin/codesign --verify --deep --strict --verbose=2 "$bundle"
    printf 'exit_status=%s\n' "$?"
  } >> "$report/signatures.txt" 2>&1
  while IFS= read -r -d '' path; do
    /usr/bin/stat -f '%Sp %Su:%Sg %N' "$path" >> "$report/path-metadata.txt" 2>&1
    if [ -L "$path" ]; then
      printf 'LINK %s -> %s\n' "$path" "$(/usr/bin/readlink "$path")" >> "$report/path-metadata.txt"
    elif [ -f "$path" ]; then
      inspect_file "$path"
    fi
  done < <(/usr/bin/find "$bundle" -print0 2>> "$report/missing-or-unreadable.txt")
done

# Record both family provider paths. Missing versions are evidence, not a repair.
for version in 31001 32023 A; do
  for library in libLLVM.dylib libGPUCompilerImplLazy.dylib; do
    path="/System/Library/PrivateFrameworks/GPUCompiler.framework/Versions/$version/Libraries/$library"
    if [ -f "$path" ]; then inspect_file "$path"
    else printf '%s\n' "$path" >> "$report/missing-or-unreadable.txt"; fi
  done
done
for path in /usr/lib/hao/libhao.dylib /usr/lib/hao/libhao_identity.dylib; do
  if [ -f "$path" ]; then inspect_file "$path"
  else printf '%s\n' "$path" >> "$report/missing-or-unreadable.txt"; fi
done
for path in /usr/lib/hao/install.json /usr/share/hao-gpu/kaby-26B131.json; do
  if [ -f "$path" ]; then
    /usr/bin/shasum -a 256 "$path" >> "$report/file-sha256.txt" 2>&1
    /bin/cat "$path" > "$report/$(/usr/bin/basename "$path")"
  fi
done
cat > "$report/READ-ME.txt" <<'EOF'
Read-only collection from an existing HAO installation, not an installation
approval, a hardware-acceleration test or a requirement to rebuild anything.
The requested family is supplied by the user; PCI identity and active drivers
must be reviewed in the reports. Missing files, inaccessible commands and
signature failures are recorded without sudo, re-signing or replacement.
No EFI is read, and no System, runtime, NVRAM, security, KC, snapshot or boot
selection is changed. All intentional writes are in this new report and ZIP.
No Apple executable or library is copied. This private report can contain
hardware identifiers, paths and volume details; review before sharing.
EOF
archive="${report}.zip"
if /usr/bin/ditto -c -k --keepParent "$report" "$archive"; then
  /bin/chmod 600 "$archive"
  printf 'Collection complete (not a graphics PASS). Send privately:\n%s\n' "$archive"
else
  printf 'ZIP creation failed; the report directory is preserved:\n%s\n' "$report" >&2
  exit 1
fi
