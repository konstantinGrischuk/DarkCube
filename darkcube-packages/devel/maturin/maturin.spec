
%bcond check 1

Name:           maturin
Version:        1.4.0
Release:        3%{?dist}
Summary:        Build and publish Rust crates as Python packages
SourceLicense:  MIT OR Apache-2.0

%global pypi_version %(echo %{version} | tr -d "~")

License:        0BSD AND Apache-2.0 AND Apache-2.0 WITH LLVM-exception AND BSD-3-Clause AND MIT AND MPL-2.0 AND Unicode-DFS-2016 AND (0BSD OR MIT OR Apache-2.0) AND (Apache-2.0 OR BSD-2-Clause) AND (Apache-2.0 OR BSL-1.0) AND (Apache-2.0 OR MIT) AND (Apache-2.0 WITH LLVM-exception OR Apache-2.0 OR MIT) AND (BSD-2-Clause OR Apache-2.0 OR MIT) AND (CC0-1.0 OR MIT-0 OR Apache-2.0) AND (MIT OR Apache-2.0 OR Zlib) AND (Unlicense OR MIT)

URL:            https://github.com/PyO3/maturin
Source0:        %{pypi_source maturin %{pypi_version}}
Source1:        %{name}-%{version}-vendor.tar.xz

Patch:          0001-drop-unavailable-features-and-unused-dev-dependencie.patch

Patch:          0002-drop-incompatible-cargo-flags-from-setuptools_rust.patch

Patch:          0003-remove-shebang-from-non-executable-__init__.py-file.patch

%if %{defined rhel}
BuildRequires:  rust-toolset
%else
BuildRequires:  cargo-rpm-macros >= 24
%endif
BuildRequires:  python3-devel
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%py_provides python3-maturin

%description
Build and publish crates with pyo3, rust-cpython and cffi bindings as
well as rust binaries as python packages.

%prep
%autosetup -n maturin-%{pypi_version} -p1 %{?rhel:-a1}
%cargo_prep %{?rhel:-v vendor}

%generate_buildrequires
%pyproject_buildrequires
%if %{undefined rhel}
%cargo_generate_buildrequires
%endif

%build
export RUSTFLAGS="%{build_rustflags}"
%pyproject_wheel

%{cargo_license_summary}
%{cargo_license} > LICENSE.dependencies
%if %{defined rhel}
%{cargo_vendor_manifest}
%endif

%install
%pyproject_install
%pyproject_save_files maturin

target/release/maturin completions bash > maturin.bash
target/release/maturin completions fish > maturin.fish
target/release/maturin completions zsh > _maturin

install -Dpm 0644 maturin.bash -t %{buildroot}/%{bash_completions_dir}
install -Dpm 0644 maturin.fish -t %{buildroot}/%{fish_completions_dir}
install -Dpm 0644 _maturin -t %{buildroot}/%{zsh_completions_dir}

%if %{with check}
%check
%cargo_test -- -- --skip build_context::test::test_macosx_deployment_target --skip build_options::test::test_find_bridge --skip metadata::test::test_implicit_readme --skip metadata::test::test_merge_metadata_from_pyproject --skip pyproject_toml::tests::test_warn_missing_maturin_version
%endif

%files -f %{pyproject_files}
%license license-apache
%license license-mit
%license LICENSE.dependencies
%if %{defined rhel}
%license cargo-vendor.txt
%endif
%doc README.md
%doc Changelog.md

%{_bindir}/maturin

%{bash_completions_dir}/maturin.bash
%{fish_completions_dir}/maturin.fish
%{zsh_completions_dir}/_maturin
