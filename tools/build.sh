#!/bin/bash
set -eu
D="$HOME/.cache/race-pixels"
base="$HOME/.local/share/rattle/3237c14-1/rattle"
compiler="$HOME/.local/share/rattle/rustup/toolchains/stable-x86_64-unknown-linux-gnu/bin/rustc"
out="$D/build"
mkdir -p "$out" "$out/pixels"
cp src/restore.rt "$out"; cp src/*.blood "$out/pixels/"
cd "$out"
if [[ "$*" == *rust* ]]; then
"$compiler" --target x86_64-unknown-linux-musl -C linker=rust-lld -C opt-level=3 restore.rt -o rust
fi
if [[ "$*" == *rattle* ]]; then
libs=()
for crate in core os access heap global alloc std; do libs+=("$crate=/rattle/lib/$crate.rti"); done
bwrap --unshare-all --clearenv --die-with-parent --new-session --proc /proc --dev /dev --tmpfs /tmp --ro-bind "$base" /rattle --ro-bind "$PWD/restore.rt" /main.rt --bind "$PWD" /out -- /rattle/bin/rattle build --unproved -O3 --crate-name restore --output /out/rattle --library-crates core,os,access,heap,global,alloc,std "${libs[@]}" restore=/main.rt,core,std
fi
if [[ "$*" == *blood* ]]; then
toolroot="$HOME/.cache/forge-v040-recheck/tree/usr"
box=(bwrap --unshare-all --die-with-parent --clearenv --new-session --setenv HOME /tmp --setenv PATH /usr/bin:/bin --setenv LC_ALL C --proc /proc --dev /dev --tmpfs /tmp --ro-bind /usr/lib /hostlib --ro-bind "$toolroot" /usr --ro-bind /usr/lib64 /usr/lib64 --symlink usr/lib /lib --symlink usr/lib64 /lib64 --symlink usr/bin /bin --ro-bind "$D/blood" /blood --bind "$out" /job --chdir /job/pixels)
"${box[@]}" -- /blood/blood build --release --opt 3 -o /job/blood
fi
ls -l rust blood rattle 2>/dev/null || :
