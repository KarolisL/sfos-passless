#!/bin/sh
# Builds sailfish-passless-<ver>.tar.gz: upstream passless source + vendored crates
# (Chum/OBS builds have no network). Needs docker; downloads into a fresh temp dir.
set -eu
VER=${1:-0.27.4}
SHA=${2:-e0a832c45458168324384070629c6e48a9c97faab5694f6afc932bd78b907139}   # v0.27.4 tag tarball
OUT=$(cd "$(dirname "$0")" && pwd)
W=$(mktemp -d)
curl -sL -o "$W/src.tar.gz" "https://github.com/pando85/passless/archive/refs/tags/v$VER.tar.gz"
echo "$SHA  $W/src.tar.gz" | shasum -a 256 -c -
mkdir "$W/x" && tar -xzf "$W/src.tar.gz" -C "$W/x"
mv "$W/x/passless-$VER" "$W/x/sailfish-passless-$VER"
S="$W/x/sailfish-passless-$VER"
mkdir "$S/.cargo"
docker run --rm -v "$S":/s -w /s rust:latest sh -c 'cargo vendor --locked vendor > .cargo/config.toml'
find "$W/x" -name "._*" -delete
COPYFILE_DISABLE=1 tar --no-mac-metadata -C "$W/x" -czf "$OUT/rpm/sailfish-passless-$VER-vendored.tar.gz" "sailfish-passless-$VER"
rm -rf "$W"
ls -l "$OUT/rpm/sailfish-passless-$VER-vendored.tar.gz"
