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
# macOS bsdtar would add ._* metadata files; GNU tar has no such option.
TAR_OPTS=""
tar --version 2>/dev/null | grep -q bsdtar && TAR_OPTS="--no-mac-metadata"
mkdir "$S/.cargo"
# Run as the calling user so the vendored files can be removed afterwards (Linux).
docker run --rm --user "$(id -u):$(id -g)" -e CARGO_HOME=/tmp/cargo-home -v "$S":/s -w /s rust:1.100.1 sh -c 'cargo vendor --locked vendor > .cargo/config.toml'
find "$W/x" -name "._*" -delete
COPYFILE_DISABLE=1 tar $TAR_OPTS -C "$W/x" -czf "$OUT/rpm/sailfish-passless-$VER-vendored.tar.gz" "sailfish-passless-$VER"
rm -rf "$W"
ls -l "$OUT/rpm/sailfish-passless-$VER-vendored.tar.gz"
