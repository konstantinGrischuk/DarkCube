
%bcond check 1

%global crate sequoia-sq

%if 0%{?rhel}
%global __brp_mangle_shebangs_exclude_from ^/usr/src/debug/.*$
%endif

Name:           rust-sequoia-sq
Version:        1.4.0.2
Release:        3%{?dist}
Summary:        Command-line frontends for Sequoia

License:        LGPL-2.0-or-later
URL:            https://crates.io/crates/sequoia-sq
Source0:        %{crates_source}
Source1:        %{crate}-vendor-%{version}.tar.gz
Source3:        vendor.toml
Patch:          sequoia-sq-fix-metadata.diff
Patch1:         rust-sequoia-sq-mldsa-alias.patch
Patch2:         sequoia-sq-decrypt-password.patch

Patch102:       rust-sequoia-sq-1.4.0.1-hickory-resolver-CVE-2026-93657.patch
Patch103:       rust-sequoia-sq-1.4.0.1-hickory-proto-CVE-2026-93657.patch

%if 0%{?rhel}
BuildRequires:  rust-toolset
%else
BuildRequires:  cargo-rpm-macros >= 24
%endif

BuildRequires:  openssl-devel
BuildRequires:  sqlite-devel
BuildRequires:  capnproto
BuildRequires:  capnproto-devel

BuildRequires:  clang
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%global _description %{expand:
Command-line frontends for Sequoia.}

%description %{_description}

%package     -n %{crate}
Summary:        %{summary}
License:        %{shrink:
    LGPL-2.0-or-later AND
    Apache-2.0 AND
    BSL-1.0 AND
    BSD-3-Clause AND
    MIT AND
    MPL-2.0 AND
    Unicode-DFS-2016 AND
    (0BSD OR MIT OR Apache-2.0) AND
    (Apache-2.0 OR BSL-1.0) AND
    (Apache-2.0 OR ISC OR MIT) AND
    (Apache-2.0 OR MIT) AND
    (Apache-2.0 WITH LLVM-exception OR Apache-2.0 OR MIT) AND
    (MIT OR Apache-2.0 OR Zlib) AND
    (Unlicense OR MIT)
}

%description -n %{crate} %{_description}

%files       -n %{crate}
%license LICENSE.txt
%license LICENSE.dependencies
%license cargo-vendor.txt
%doc README.md
%{_bindir}/sq
%{_mandir}/man1/sq*
%if 0%{?rhel} > 9
%{bash_completions_dir}/sq.bash
%{fish_completions_dir}/sq.fish
%{zsh_completions_dir}/_sq
%endif

%prep
%autosetup -n %{crate}-1.4.0 -a1 -N
%autopatch -p1 -M 100

cp -a vendor/hickory-resolver hickory-resolver
pushd hickory-resolver
patch -p3 < %{PATCH102}
popd
cp -a vendor/hickory-proto hickory-proto
pushd hickory-proto
patch -p3 < %{PATCH103}
popd

cat >> Cargo.toml << 'EOF'
[patch.crates-io] # the section is alread in the Cargo.toml
hickory-resolver = { path = "./hickory-resolver" }
hickory-proto = { path = "./hickory-proto" }
EOF

%cargo_prep -N
cat %{SOURCE3} >> .cargo/config.toml

rm -vr subplot/
rm -v tests/sq-subplot.rs

%build
export ASSET_OUT_DIR=target/assets

%cargo_build
%{cargo_license_summary}
%{cargo_license} > LICENSE.dependencies
%{cargo_vendor_manifest}
sed 's/\(.*\) (.*#\(.*\))/\1+git\2/' -i cargo-vendor.txt

%install
install -Dpm 0755 target/rpm/sq -t %{buildroot}/%{_bindir}
mkdir -p %{buildroot}/%{_mandir}/man1
cp -pav target/assets/man-pages/sq*.1 %{buildroot}/%{_mandir}/man1/
%if 0%{?rhel} > 9
install -Dpm 0644 target/assets/shell-completions/sq.bash \
    %{buildroot}/%{bash_completions_dir}/sq.bash
install -Dpm 0644 target/assets/shell-completions/sq.fish \
    %{buildroot}/%{fish_completions_dir}/sq.fish
install -Dpm 0644 target/assets/shell-completions/_sq \
    %{buildroot}/%{zsh_completions_dir}/_sq
%endif

%if %{with check}
%check
%cargo_test
%endif
