%global commit d79eacf77abe3b799387bb8a4e07a18f1f1031e8
%global shortcommit %(c=%{commit}; echo ${c:0:7})
%global date 20250123

Name: compsize
Version: 1.5^git%{date}.%{shortcommit}
Release: 12%{?dist}
Summary: Utility for measuring compression ratio of files on btrfs
License: GPL-2.0-or-later
URL: https://github.com/kilobyte/compsize
Source: https://github.com/kilobyte/%{name}/archive/%{commit}/%{name}-%{shortcommit}.tar.gz   
Patch: %{name}-1.5_fix_includes.patch
BuildRequires: gcc
BuildRequires: btrfs-progs-devel
BuildRequires: make
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%description
compsize takes a list of files (given as arguments) on a btrfs filesystem and
measures used compression types and effective compression ratio, producing
a report.

%prep
%autosetup -n %{name}-%{commit}

%build
%set_build_flags
%make_build

%install
install -D -m 0755 %{name} %{buildroot}%{_bindir}/%{name}
install -D -m 0644 %{name}.8 %{buildroot}%{_mandir}/man8/%{name}.8

%files
%doc README.md
%license LICENSE
%{_bindir}/%{name}
%{_mandir}/man8/%{name}.8*
