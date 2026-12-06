# sailfish-passless

RPM packaging of [passless](https://github.com/pando85/passless) 0.27.4 (software FIDO2/passkey
authenticator) for Sailfish OS, built from source **without** the optional `tpm` feature, so no
`libtss2` is needed. Setup on the phone: see `../passkeys.md`.

## Build
    ./make-source.sh        # vendored upstream tarball -> rpm/ (needs docker, network)
    (download rust-1.100.1-aarch64-unknown-linux-gnu.tar.xz into rpm/; sha256 480fe527...e69153)
    /tmp/sfosbuild 5.2.0.22 aarch64 rpm/sailfish-passless.spec    # -> rpms/

- Sailfish's own Rust is 1.75; passless needs >= 1.85 (edition 2024). The spec unpacks the official
  standalone Rust toolchain (Source3) into the build tree only.
- Runtime deps: glibc, libgcc, libudev, zlib. Nothing from `/nix`.
- The user must be in the `uhid` group and use `backend_type = "local"` (see `../passkeys.md`).

## Chum
Chum builds from source on OBS with no network. Open points before submitting: Chum has to accept a
bundled Rust toolchain (or provide Rust >= 1.85), and the 45 MB vendored source tarball.
