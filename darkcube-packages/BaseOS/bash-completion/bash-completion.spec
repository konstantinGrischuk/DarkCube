%bcond_with tests
%global _python_bytecompile_errors_terminate_build 0

Name:           bash-completion
Version:        2.11
Release:        16%{?dist}
Epoch:          1
Summary:        Programmable completion for Bash

License:        GPL-2.0-or-later
URL:            https://github.com/scop/bash-completion
Source0:        https://github.com/scop/bash-completion/releases/download/%{version}/%{name}-%{version}.tar.xz

BuildArch:      noarch
%if %{with tests}
BuildRequires:  dejagnu
BuildRequires:  screen
BuildRequires:  tcllib
%endif
BuildRequires:  automake
BuildRequires: make
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
Requires:       bash >= 4.1

%description
bash-completion is a collection of shell functions that take advantage
of the programmable completion feature of bash.

%prep
%autosetup -p1

%build
autoreconf -fi -v
%configure
%make_build

%install
%make_install

rm %{buildroot}%{_datadir}/bash-completion/completions/{cowsay,cowthink}

rm %{buildroot}%{_datadir}/bash-completion/completions/makepkg

rm %{buildroot}%{_datadir}/bash-completion/completions/prelink

rm %{buildroot}%{_datadir}/bash-completion/completions/javaws

%check
export LANG=C.UTF-8
%if %{with tests}
tmpfile=$(mktemp)
screen -D -m sh -c '( make check ; echo $? ) >'$tmpfile
cat $tmpfile
result=$(tail -n 1 $tmpfile)
rm -f $tmpfile
exit $result
%else
make -C completions check
%endif

%files
%license COPYING
%doc AUTHORS CHANGES CONTRIBUTING.md README.md
%doc doc/bash_completion.txt
%config(noreplace) %{_sysconfdir}/profile.d/bash_completion.sh
%{_datadir}/bash-completion/
%{_datadir}/cmake/
%{_datadir}/pkgconfig/bash-completion.pc
