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

## Sailfish Secrets encryption (`rpm/sailfish-secrets.patch`)
Built with the `sailfish` cargo feature, the `local` backend seals each credential file
(AES-256-GCM, magic `PLSF1`). The 32-byte key is kept in the Sailfish Secrets collection `passless`
(SQLCipher default plugin, device-locked, owner-only). The key is fetched on first use:

1. quiet read; 2. if the collection is locked (always after a boot), a second read that lets the
system show its "confirm" dialog (once per boot, 90 s timeout); 3. if no key exists **and no sealed
file exists yet**, a new key is created. With sealed files but no key, it fails instead of
generating a new key that would orphan them.

Existing plain files stay readable and are encrypted in place once the key is available.
Limits: the old plain bytes may linger in free blocks on disk; the PIN file is not encrypted;
untested on a phone so far (in particular whether the unlock dialog appears for this background
service). Shim: `cmd/passless/shim/sfsecrets.cpp` (C++/Qt5, one thread owns the event loop).
The patch is regenerated with `diff -urN a b` against the vendored upstream tree.

## Turn-key install
`rpm -U` / Chum install is all that is needed:
- the user unit is enabled through a shipped symlink in `user-session.target.wants` (the phone's
  own convention), so it starts with the session;
- the unit sets `PASSLESS_BACKEND_TYPE=local` and pre-creates `~/.local/share/passless/local`
  (no config file, no "create storage?" prompt);
- `%post` adds the device user (uid 100000) to group `uhid`.
First start after install: log out/in or reboot (group membership), then confirm the Sailfish
Secrets dialog the first time a passkey is used after each boot.
