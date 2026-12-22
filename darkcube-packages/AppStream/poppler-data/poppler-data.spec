
Name:             poppler-data
Summary:          Encoding files for use with poppler
Version:          0.4.11
Release:          9%{?dist}

License:          (GPL-2.0-only OR GPL-3.0-only) AND BSD-3-Clause

URL:              https://poppler.freedesktop.org/
Source:           https://poppler.freedesktop.org/poppler-data-%{version}.tar.gz

BuildArch:        noarch
BuildRequires: make
BuildRequires:    git

%if %{defined rhel} || %{defined centos}
%endif

%description
This package consists of encoding files for use with poppler. The encoding
files are optional and poppler will automatically read them if they are present.

When installed, the encoding files enables poppler to correctly render both CJK
and Cyrrilic characters properly.

%package          devel
Summary:          Devel files for %{name}

Requires:         %{name} = %{version}-%{release}
BuildRequires:    pkgconfig
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%description devel
This sub-package currently contains only pkgconfig file, which can be used with
pkgconfig utility allowing your software to be build with poppler-data.

%prep
%autosetup -S git

%build

%install
%make_install prefix=%{_prefix}

%files
%license COPYING COPYING.adobe COPYING.gpl2
%{_datadir}/poppler/

%files devel
%{_datadir}/pkgconfig/poppler-data.pc
