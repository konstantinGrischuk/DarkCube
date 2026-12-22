%global oname configshell-fb

Name:           python-configshell
License:        Apache-2.0
Summary:        A framework to implement simple but nice CLIs
Epoch:          1
Version:        1.1.30
Release:        9%{?dist}
URL:            https://github.com/open-iscsi/configshell-fb
Source:         %{url}/archive/v%{version}/%{oname}-%{version}.tar.gz
Patch0:         regex.patch
BuildArch:      noarch

BuildRequires:  python3-devel python3-setuptools
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%global _description\
A framework to implement simple but nice configuration-oriented\
command-line interfaces.

%description %_description

%package -n python3-configshell
Summary:        A framework to implement simple but nice CLIs
Requires:       python3-pyparsing python3-urwid
%{?python_provide:%python_provide python3-configshell}

%description -n python3-configshell %_description

%prep
%setup -q -n %{oname}-%{version}
%patch0 -p1

sed -r -i "s/'pyparsing.*'/'pyparsing'/" setup.py

%build
%py3_build

%install
%py3_install

%files -n python3-configshell
%{python3_sitelib}/configshell*
%doc COPYING README.md
