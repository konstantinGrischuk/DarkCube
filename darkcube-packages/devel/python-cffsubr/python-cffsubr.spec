Name:           python-cffsubr
Version:        0.2.9.post1
Release:        12%{?dist}
Summary:        Standalone CFF subroutinizer based on the AFDKO tx tool

License:        Apache-2.0
URL:            https://pypi.org/project/cffsubr
Source0:        %{pypi_source cffsubr}
Source1:        cffsubr.1

Patch:          https://github.com/adobe-type-tools/cffsubr/pull/24.patch

BuildArch:      noarch

BuildRequires:  python3-devel
BuildRequires:  python3dist(setuptools-scm)

%global txbin /usr/bin/tx
BuildRequires:  adobe-afdko
BuildRequires:  symlinks
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%description
Standalone CFF subroutinizer based on the AFDKO tx tool.

%generate_buildrequires
%pyproject_buildrequires -x testing

%package -n python3-cffsubr
Summary:        %{summary}

Requires:       adobe-afdko

%description -n python3-cffsubr
Standalone CFF subroutinizer based on the AFDKO tx tool.

%prep
%autosetup -n cffsubr-%{version} -p1

sed -r -i '/setuptools-git-ls-files/d' setup.py pyproject.toml

sed -r -i 's/(ext_modules=)/# \1/' setup.py

rm -rf external

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files -l cffsubr

install -d "%{buildroot}$(dirname '%{txbin}')"
ln -s '%{txbin}' '%{buildroot}%{txbin}'

ln -s '%{buildroot}%{txbin}' %{buildroot}/%{python3_sitelib}/cffsubr/tx
symlinks -c -o %{buildroot}/%{python3_sitelib}/cffsubr/tx

install -t '%{buildroot}%{_mandir}/man1' -D -p -m 0644 '%{SOURCE1}'

%check
%pytest

%files -n python3-cffsubr -f %{pyproject_files}
%doc README.md

%{python3_sitelib}/cffsubr/tx
%exclude %{txbin}

%{_bindir}/cffsubr
%{_mandir}/man1/cffsubr.1*
