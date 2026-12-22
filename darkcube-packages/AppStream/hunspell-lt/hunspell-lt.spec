%if 0%{?fedora} >= 36 || 0%{?rhel} > 9
%global dict_dirname hunspell
%else
%global dict_dirname myspell
%endif

Name: hunspell-lt
Summary: Lithuanian hunspell dictionaries
Version: 1.2.1
Release: 35%{?dist}
Source: ftp://ftp.akl.lt/ispell-lt/lt_LT-%{version}.zip
URL: ftp://ftp.akl.lt/ispell-lt/
License: BSD-3-Clause
BuildArch: noarch

Requires: hunspell-filesystem
Supplements: (hunspell and langpacks-lt)

BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
%description
Lithuanian hunspell dictionaries.

%prep
%autosetup -n lt_LT-%{version}

%build
chmod -x *
for i in INSTRUKCIJOS.txt; do
  tr -d '\r' < $i > $i.new
  touch -r $i $i.new
  mv -f $i.new $i
done

%install
mkdir -p $RPM_BUILD_ROOT/%{_datadir}/%{dict_dirname}
cp -p *.dic *.aff $RPM_BUILD_ROOT/%{_datadir}/%{dict_dirname}

%files
%doc README.EN INSTRUKCIJOS.txt
%{_datadir}/%{dict_dirname}/*
