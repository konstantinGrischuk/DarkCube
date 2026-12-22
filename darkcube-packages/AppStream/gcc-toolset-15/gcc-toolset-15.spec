%global __python /usr/bin/python3
%global gts_ver 15
%global scl gcc-toolset-%{gts_ver}
%global scl_prefix gcc-toolset-%{gts_ver}-
%global scl_name %scl

%if 0%{?rhel} >= 10
%global have_scl_utils 0
%else
%global have_scl_utils 1
%endif

%if 0%{?rhel} >= 9
%global gts_only_gcc_binutils 1
%else
%global gts_only_gcc_binutils 0
%endif

%if %have_scl_utils
%global long_name %scl Software Collection
%global version_string GCC-Toolset %{gts_ver} Software Collection
BuildRequires: scl-utils-build
%else
%global long_name GCC Toolset %gts_ver
%global version_string GCC-Toolset %{gts_ver}
%include %{_sourcedir}/macros.gts
%endif
%{?scl_package:%scl_package %scl}

Summary: Package that installs %scl
Name: %scl_name
Version: %{gts_ver}.0
Release: 11%{?dist}
License: GPLv2+
BuildRoot: %{_tmppath}/%{name}-%{version}-%{release}-root-%(%{__id_u} -n)
Source0: README
Source2: gts-annobin-plugin-select.sh
Source3: macros.gts
Source4: enable.in
Source5: gcc-toolset-env.in

Requires: %{scl_prefix}runtime == %{version}-%{release}
Requires: %{scl_prefix}gcc %{scl_prefix}gcc-c++ %{scl_prefix}gcc-gfortran
Requires: %{scl_prefix}binutils
%if %gts_only_gcc_binutils == 0
Requires: %{scl_prefix}gdb
Requires: %{scl_prefix}dwz
Requires: %{scl_prefix}annobin-plugin-gcc
%endif
Obsoletes: %{name} < %{version}-%{release}
Obsoletes: %{scl_prefix}dockerfiles < %{version}-%{release}

BuildRequires: iso-codes
BuildRequires: help2man
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
%if 0%{?rhel} >= 8
BuildRequires: python3-devel
%endif

%if %gts_only_gcc_binutils == 0
%global rrcdir %{_scl_root}/usr/lib/rpm/redhat
%endif

%description
This is the main package for %long_name.

%package runtime
Summary: Package that handles %long_name.
Obsoletes: %{name}-runtime < %{version}-%{release}
%if %have_scl_utils
Requires: scl-utils >= 20120927-11
%if 0%{?rhel} >= 7
%{?scl_package:Requires(post): %{_root_sbindir}/semanage %{_root_sbindir}/restorecon}
%{?scl_package:Requires(postun): %{_root_sbindir}/semanage %{_root_sbindir}/restorecon}
%else
Requires(post): libselinux policycoreutils-python
Requires(postun): libselinux policycoreutils-python
%endif
%endif

%description runtime
Package shipping essential scripts to work with %long_name.

%if %have_scl_utils == 0
%package devel
Summary: Scripts needed to build %long_name.
Conflicts: scl-utils-build

%description devel
Package shipping scripts to build %long_name.
%endif

%prep
%setup -c -T

cat <<'EOF' | tee README
%{expand:%(cat %{SOURCE0})}
EOF

%build

cat <<\EOF | tee h2m_helper
if [ "$1" = "--version" ]; then
  printf '%%s' "%{version_string}"
else
  cat README
fi
EOF
chmod a+x h2m_helper
help2man -n "GNU project C, C++ and Fortran compiler and linker" -N --section 7 ./h2m_helper -o %{?scl_name}.7
gzip %{?scl_name}.7

cat <<'EOF' | tee enable
%{expand:%(cat %{SOURCE4})}
EOF

%if %have_scl_utils == 0
cat <<'EOF' | tee gcc-toolset-%{gts_ver}-env
%{expand:%(cat %{SOURCE5})}
EOF
%endif

%install

%if %have_scl_utils
(%{scl_install})

rm -rf %{buildroot}%{_root_sysconfdir}/rpm/macros.%{scl}-config
%else
mkdir -p %{buildroot}%{_root_sysconfdir}/rpm

sed 's/^%%define scl_/%%scl_/' %{SOURCE3} > %{buildroot}%{_root_sysconfdir}/rpm/macros.%{scl}-build
%endif

%if %have_scl_utils
%define source_cmd source scl_source enable %{scl}
%else
%define source_cmd source %{_root_prefix}/lib/gcc-toolset/%{gts_ver}-env.source
%endif

cat >> %{buildroot}%{_root_sysconfdir}/rpm/macros.%{scl}-enable << EOF
%%enable_gcctoolset%{gts_ver} %%global ___build_pre %%{___build_pre}; %source_cmd || :
EOF

%if %have_scl_utils
mkdir -p %{buildroot}%{_scl_root}/etc/alternatives %{buildroot}%{_scl_root}/var/lib/alternatives

install -d -m 755 %{buildroot}%{_scl_scripts}
install -p -m 755 enable %{buildroot}%{_scl_scripts}/

%if %gts_only_gcc_binutils == 0
install -d -m 755 %{buildroot}%{_datadir}/appdata
install -d -m 755 %{buildroot}%{_libdir}/perl5
install -d -m 755 %{buildroot}%{_libdir}/perl5/vendor_perl
install -d -m 755 %{buildroot}%{_libdir}/perl5/vendor_perl/auto

mkdir -p %{buildroot}%{rrcdir}
install -p -m 755 %{SOURCE2} %{buildroot}%{rrcdir}/
%endif
%else
install -d -m 755 %{buildroot}%{_root_bindir}
install -p -m 755 gcc-toolset-%{gts_ver}-env %{buildroot}%{_root_bindir}/
install -d -m 755 %{buildroot}%{_root_prefix}/lib/gcc-toolset
install -p -m 755 enable %{buildroot}%{_root_prefix}/lib/gcc-toolset/%{gts_ver}-env.source
%endif

install -d -m 755 %{buildroot}%{_root_mandir}/man7
install -p -m 644 %{?scl_name}.7.gz %{buildroot}%{_root_mandir}/man7/
%if %have_scl_utils == 0
pushd %{buildroot}%{_root_mandir}/man7/
ln -s ./%{?scl_name}.7.gz gcc-toolset-%{gts_ver}-env.7.gz
popd
%endif

%if %gts_only_gcc_binutils == 0
%triggerin runtime -- %{scl_prefix}annobin-plugin-gcc %{scl_prefix}gcc-plugin-annobin
%{rrcdir}/gts-annobin-plugin-select.sh %{_scl_root}
%end

%triggerpostun runtime -- %{scl_prefix}annobin-plugin-gcc
%{rrcdir}/gts-annobin-plugin-select.sh %{_scl_root}
%end
%endif

%files
%doc README
%if %have_scl_utils
%{_root_mandir}/man7/%{?scl_name}.*
%endif

%files runtime
%{_root_sysconfdir}/rpm/macros.%{scl}-enable
%if %have_scl_utils
%if %gts_only_gcc_binutils == 0
%attr(0755,-,-) %{rrcdir}/gts-annobin-plugin-select.sh
%dir %{_datadir}/appdata
%endif
%scl_files
%attr(0644,root,root) %verify(not md5 size mtime) %ghost %config(missingok,noreplace) %{_sysconfdir}/selinux-equiv.created
%dir %{_scl_root}/etc/alternatives
%else
%{_root_mandir}/man7/%{?scl_name}.*
%{_root_mandir}/man7/gcc-toolset-%{gts_ver}-env.*
%{_root_bindir}/gcc-toolset-%{gts_ver}-env
%{_root_prefix}/lib/gcc-toolset/%{gts_ver}-env.source
%endif

%if %have_scl_utils
%post runtime
if [ ! -f %{_sysconfdir}/selinux-equiv.created ]; then
  /usr/sbin/semanage fcontext -a -e / %{_scl_root}
  restorecon -R %{_scl_root}
  touch %{_sysconfdir}/selinux-equiv.created
fi

%preun runtime
[ $1 = 0 ] && rm -f %{_sysconfdir}/selinux-equiv.created || :

%postun runtime
if [ $1 = 0 ]; then
  /usr/sbin/semanage fcontext -d %{_scl_root}
  [ -d %{_scl_root} ] && restorecon -R %{_scl_root} || :
fi
%endif

%if %have_scl_utils == 0
%files devel
%{_root_sysconfdir}/rpm/macros.%{scl}-build
%endif
