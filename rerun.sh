#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
: "${RATTLE_HOME:?Set RATTLE_HOME to a directory with bin/rattle and lib/}"
: "${BLOOD_BIN:=blood}"
: "${RUSTC:=rustc}"
rdir=$(realpath "$RATTLE_HOME")
blood=$(realpath "$(command -v "$BLOOD_BIN")")
exe=$(mktemp -d "$PWD/run-XXXXXXXX")
echo "New run directory $exe"
mkdir -p "$exe/pixels"
cp src/*.blood "$exe/pixels/"
command -v taskset bwrap
"$RUSTC" --version
"$blood" --version
python3 src/fixtures.py
"$RUSTC" --target x86_64-unknown-linux-musl -C linker=rust-lld -C opt-level=3 src/restore.rt -o "$exe/rust"
libs=()
for crate in core os access heap global alloc std; do libs+=("$crate=/rattle/lib/$crate.rti"); done
bwrap --unshare-all --clearenv --die-with-parent --new-session --proc /proc --dev /dev --tmpfs /tmp --ro-bind "$rdir" /rattle --ro-bind "$PWD/src/restore.rt" /main.rt --bind "$exe" /out -- /rattle/bin/rattle build --unproved -O3 --crate-name restore --output /out/rattle --library-crates core,os,access,heap,global,alloc,std "${libs[@]}" restore=/main.rt,core,std
(cd "$exe/pixels" && "$blood" build --release --opt 3 -o "$exe/blood")
root=$PWD
cd "$exe"
for i in 1 2 3; do
    python3 "$root/src/bench.py" "$exe" "$root/data" "$i"
done
python3 "$root/src/summarize.py"
echo "Fresh results in $exe/results.json"
