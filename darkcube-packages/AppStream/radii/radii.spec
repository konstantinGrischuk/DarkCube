
%global goipath github.com/mizdebsk/radii
%global tag %{version}
%gometa -L -f

Name:           radii
Epoch:          1
Version:        1.2.0
Release:        1%{?dist}
Summary:        GPU and AI accelerator driver manager
License:        GPL-3.0-or-later
URL:            %{gourl}

Source:         %{gourl}/releases/download/%{version}/%{archivename}.tar.gz
Source:         %{gourl}/releases/download/%{version}/%{archivename}-vendor.tar.gz

Requires:       radii-hwdata-nv

Obsoletes:      rhel-drivers < 1:0
Provides:       rhel-drivers = %{epoch}:%{version}-%{release}

BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
%description
The radii tool is a command-line utility that provides a consistent
interface for installing and maintaining third-party AI-accelerator
and GPU driver stacks. It detects compatible accelerator hardware,
enables the appropriate package repositories, and installs the
required kernel and user-mode components from distribution
packages. The tool manages multi-component driver stacks end-to-end
and integrates with the standard dnf workflow so that installed
drivers are updated through normal system package management.

%prep
%goprep -p1
tar -xf %{S:1}

%build
GO_LDFLAGS="-X main.version=%{version}-%{release}"
%gobuild -o %{gobuilddir}/bin/radii %{goipath}/cmd/radii
echo "complete -F _radii rhel-drivers" >completions/rhel-drivers.bash
sed /^.Nm/s/radii$/rhel-drivers/ man/radii.1 >man/rhel-drivers.1
sed /^complete/s/radii$/rhel-drivers/ completions/radii.bash >completions/rhel-drivers.bash

%install
install -d -m 755 %{buildroot}%{_bindir}
install -p -m 755 %{gobuilddir}/bin/radii %{buildroot}%{_bindir}/
ln -s radii %{buildroot}%{_bindir}/rhel-drivers
install -d -m 755 %{buildroot}%{_sysconfdir}/%{name}
install -d -m 755 %{buildroot}%{_mandir}/man1
install -p -m 644 man/radii.1 %{buildroot}%{_mandir}/man1/
install -p -m 644 man/rhel-drivers.1 %{buildroot}%{_mandir}/man1/
install -d -m 755 %{buildroot}%{_datadir}/bash-completion/completions/
install -p -m 644 completions/radii.bash %{buildroot}%{_datadir}/bash-completion/completions/
install -p -m 644 completions/rhel-drivers.bash %{buildroot}%{_datadir}/bash-completion/completions/

%check
%{buildroot}%{_bindir}/radii --version
%{buildroot}%{_bindir}/rhel-drivers --version
%gocheck

%files
%license LICENSE
%doc AUTHORS README.md
%{_bindir}/*
%dir %{_sysconfdir}/%{name}
%ghost %config(noreplace) %{_sysconfdir}/%{name}/config.json
%{_mandir}/man1/*
%{_datadir}/bash-completion
