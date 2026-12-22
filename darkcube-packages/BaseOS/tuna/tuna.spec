%bcond oscilloscope %{undefined rhel}

Name: tuna
Version: 0.20
Release: 5%{?dist}
License: GPL-2.0-only AND LGPL-2.1-only
Summary: Application tuning GUI & command line utility
Source: https://www.kernel.org/pub/software/utils/%{name}/%{name}-%{version}.tar.xz
URL: https://rt.wiki.kernel.org/index.php/Tuna
BuildArch: noarch
BuildRequires: python3-devel
BuildRequires: pyproject-rpm-macros
BuildRequires: python3-pip
BuildRequires: python3-setuptools
BuildRequires: python3-wheel
BuildRequires: gettext
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

Patch1: tuna-Disable-the-tuna-apply-functionality.patch
Patch2: tuna-Remove-tuna-apply-from-the-man-page.patch
Patch3: tuna-Print-warning-if-setting-affinity-results-in-EP.patch

%description
Provides interface for changing scheduler and IRQ tunables, at whole CPU and at
per thread/IRQ level. Allows isolating CPUs for use by a specific application
and moving threads and interrupts to a CPU by just dragging and dropping them.
Operations can be done on CPU sockets, understanding CPU topology.

Can be used as a command line utility without requiring the GUI libraries to be
installed.

%prep
%autosetup -v -p1
rm -f setup.py
cp -p tuna-cmd.py %{_builddir}/tuna-script
gzip -c docs/tuna.8 > %{_builddir}/tuna.8.gz

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files tuna
install -D -m 0755 %{_builddir}/tuna-script %{buildroot}%{_bindir}/tuna
install -D -m 0644 %{_builddir}/tuna.8.gz %{buildroot}%{_mandir}/man8/tuna.8.gz

rm -f %{buildroot}/%{_bindir}/oscilloscope

mkdir -p %{buildroot}/%{_sysconfdir}/tuna/
mkdir -p %{buildroot}/%{_datadir}/tuna/help/kthreads
mkdir -p %{buildroot}/%{_datadir}/polkit-1/actions/
install -p -m644 tuna/tuna_gui.glade %{buildroot}/%{_datadir}/tuna/
install -p -m644 help/kthreads/* %{buildroot}/%{_datadir}/tuna/help/kthreads/
install -p -m644 etc/tuna/example.conf %{buildroot}/%{_sysconfdir}/tuna/
install -p -m644 etc/tuna.conf %{buildroot}/%{_sysconfdir}/
install -p -m644 org.tuna.policy %{buildroot}/%{_datadir}/polkit-1/actions/

for lng in `cat po/LINGUAS`; do
        po=po/"$lng.po"
        mkdir -p %{buildroot}/%{_datadir}/locale/${lng}/LC_MESSAGES
        msgfmt $po -o %{buildroot}/%{_datadir}/locale/${lng}/LC_MESSAGES/%{name}.mo
done

%find_lang %name

%files -f %{name}.lang -f %{pyproject_files}
%doc ChangeLog
%{_bindir}/tuna
%{_datadir}/tuna/
%{_mandir}/man8/tuna.8.gz
%{_sysconfdir}/tuna.conf
%{_sysconfdir}/tuna/*
%{_datadir}/polkit-1/actions/org.tuna.policy
