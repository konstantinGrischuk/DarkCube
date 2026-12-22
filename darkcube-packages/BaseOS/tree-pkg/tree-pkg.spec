Summary: File system tree viewer
Name: tree-pkg
Version: 2.1.0
Release: 8%{?dist}

License: GPL-2.0-or-later AND LGPL-2.1-or-later

URL: https://mama.indstate.edu/users/ice/tree/
Source: https://mama.indstate.edu/users/ice/tree/src/tree-%{version}.tgz

BuildRequires: gcc
BuildRequires: make
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

Patch0: tree-license-fsf-addr.patch

Patch4: tree-args.patch

Patch7: tree-size-field-len.patch

Patch8: tree-static-analysis.patch

Patch9: tree-static-analysis-2.patch

%description
The source RPM package of tree, which has to be named differently due to
limitations of Pagure and Gitlab.

%package -n tree
Summary: File system tree viewer

%description -n tree
The tree utility recursively displays the contents of directories in a
tree-like format.  Tree is basically a UNIX port of the DOS tree
utility.

%prep
%autosetup -p1 -n tree-%{version}

sed -e 's/LINUX/__linux__/' -i tree.c

%build
%set_build_flags
%make_build CFLAGS="$RPM_OPT_FLAGS $(getconf LFS_CFLAGS)" LDFLAGS="$LDFLAGS"

%install
%make_install DESTDIR=$RPM_BUILD_ROOT%{_bindir} \
	      MANDIR=$RPM_BUILD_ROOT%{_mandir}

%files -n tree
%{_bindir}/tree
%{_mandir}/man1/tree.1*
%license LICENSE
%doc README
