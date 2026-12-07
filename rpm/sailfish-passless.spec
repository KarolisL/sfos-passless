Name:       sailfish-passless
Summary:    Software FIDO2/passkey authenticator (passless) for Sailfish OS
Version:    0.27.4
Release:    4
License:    GPL-3.0-only
URL:        https://github.com/pando85/passless
Source0:    %{name}-%{version}.tar.gz
Source1:    %{name}-%{version}-vendored.tar.gz
Source2:    passless.service
# Upstream needs Rust >= 1.85 (edition 2024); Sailfish ships 1.75. Use the official
# standalone toolchain (sha256 480fe527...e69153), unpacked in the build tree only.
Patch0:     sailfish-secrets.patch
Source3:    rust-1.100.1-aarch64-unknown-linux-gnu.tar.xz

# Rust crates are vendored in Source0 (no network during the build).
# The optional "tpm" feature is left off, so no libtss2 is needed and
# credentials use the "local" backend.
Requires(post): shadow-utils
BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  libsailfishsecrets-devel
BuildRequires:  pkgconfig(Qt5Core)
BuildRequires:  systemd-devel

%description
passless presents a virtual FIDO2 security key through /dev/uhid so that a
browser with passkey support can use it. This package builds it without TPM
support and ships a systemd user service. The user must be in the "uhid"
group, which the package arranges. The service starts with the user session.

%prep
# Source0 is the packaging tree; Source1 is upstream + vendored crates.
%setup -q -c -n %{name}-%{version}
tar -xzf %{SOURCE1} --strip-components=1
mkdir ../rust-src ../rust-tc
tar -xJf %{SOURCE3} -C ../rust-src --strip-components=1
../rust-src/install.sh --prefix=$PWD/../rust-tc --components=rustc,cargo,rust-std-aarch64-unknown-linux-gnu --disable-ldconfig >/dev/null
%patch0 -p1

%build
# Sailfish Secrets shim (holds the key that seals the credential files).
mkdir -p shim-build
g++ -std=c++17 -fPIC -O2 -mno-outline-atomics -c cmd/passless/shim/sfsecrets.cpp -o shim-build/sfsecrets.o \
    $(pkg-config --cflags Qt5Core) -I/usr/include/Sailfish
ar rcs shim-build/libsfsecrets.a shim-build/sfsecrets.o
export SFSECRETS_LIB_DIR=$PWD/shim-build
export PATH=$PWD/../rust-tc/bin:$PATH
export LD_LIBRARY_PATH=$PWD/../rust-tc/lib
cargo build --release --locked --offline -p passless-rs --bin passless --features sailfish

%install
install -D -m 0755 target/release/passless %{buildroot}%{_bindir}/passless
install -D -m 0644 %{SOURCE2} %{buildroot}%{_userunitdir}/passless.service

# Sailfish starts user services through symlinks shipped in the package.
mkdir -p %{buildroot}%{_userunitdir}/user-session.target.wants
ln -s ../passless.service %{buildroot}%{_userunitdir}/user-session.target.wants/passless.service

%post
# /dev/uhid is group "uhid"; the device user needs it. Applies from the next login/boot.
getent group uhid >/dev/null || groupadd -r uhid
user=$(getent passwd 100000 | cut -d: -f1)
[ -n "$user" ] && usermod -aG uhid "$user" || :

%files
%license LICENSE
%{_bindir}/passless
%{_userunitdir}/passless.service
%{_userunitdir}/user-session.target.wants/passless.service
