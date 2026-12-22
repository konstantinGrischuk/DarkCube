ExcludeArch: %{ix86}

Name:           virt-top
Version:        1.1.2
Release:        1%{?dist}
Summary:        Utility like top(1) for displaying virtualization stats
License:        GPL-2.0-or-later

%if 0%{?rhel}
%if 0%{?darkcube} < 10
ExcludeArch:    %{power64}
%endif
%endif

URL:            https://people.redhat.com/~rjones/virt-top/
Source0:        https://people.redhat.com/~rjones/virt-top/files/%{name}-%{version}.tar.gz
Source1:        https://people.redhat.com/~rjones/virt-top/files/%{name}-%{version}.tar.gz.sig

Source2:        processcsv.py
Source3:        processcsv.py.pod

Source4:        libguestfs.keyring

Patch1:         virt-top-1.0.9-processcsv-documentation.patch

Patch2:         virt-top-1.1.1-ocaml-bytecode.patch

BuildRequires:  gcc
BuildRequires:  make
BuildRequires:  ocaml >= 3.10.2
BuildRequires:  ocaml-ocamldoc
BuildRequires:  ocaml-findlib-devel
BuildRequires:  ocaml-curses-devel >= 1.0.3-7
BuildRequires:  ocaml-calendar-devel
BuildRequires:  ocaml-libvirt-devel >= 0.6.1.5
BuildRequires:  ocaml-gettext-devel >= 0.3.3
BuildRequires:  ocaml-fileutils-devel
BuildRequires:  gettext

BuildRequires:  libvirt-devel
BuildRequires:  libxml2-devel
BuildRequires:  perl-interpreter
BuildRequires:  perl(Pod::Perldoc)
BuildRequires:  gawk
BuildRequires:  gnupg2
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%description
virt-top is a 'top(1)'-like utility for showing stats of virtualized
domains.  Many keys and command line options are the same as for
ordinary 'top'.

It uses libvirt so it is capable of showing stats across a variety of
different virtualization systems.

%prep
%{gpgverify} --keyring='%{SOURCE4}' --signature='%{SOURCE1}' --data='%{SOURCE0}'
%setup -q

%if 0%{?rhel} >= 6
%patch -P1 -p1
%endif
%ifnarch %{ocaml_native_compiler}
%patch -P2 -p1
%endif

sed -i 's/\(OCAMLBEST=\)byte/\1ocamlc/' configure

%build
%configure
make

rm -f src/virt-top.1
make -C src virt-top.1

%if 0%{?rhel} >= 6
pod2man -c "Virtualization Support" --release "%{name}-%{version}" \
  %{SOURCE3} > processcsv.py.1
%endif

%install
make DESTDIR=$RPM_BUILD_ROOT install

%find_lang %{name}

mkdir -p $RPM_BUILD_ROOT%{_mandir}/man1
install -m 0644 src/virt-top.1 $RPM_BUILD_ROOT%{_mandir}/man1

%if 0%{?rhel} >= 6
install -m 0755 %{SOURCE2} $RPM_BUILD_ROOT%{_bindir}

install -m 0644 processcsv.py.1 $RPM_BUILD_ROOT%{_mandir}/man1/
%endif

%files -f %{name}.lang
%doc README TODO
%license COPYING
%{_bindir}/virt-top
%{_mandir}/man1/virt-top.1*
%if 0%{?rhel} >= 6
%{_bindir}/processcsv.py
%{_mandir}/man1/processcsv.py.1*
%endif
