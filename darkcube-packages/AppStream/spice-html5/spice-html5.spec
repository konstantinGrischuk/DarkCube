Name:           spice-html5
Version:        0.3.0
Release:        8%{?dist}
Summary:        Pure Javascript SPICE client

License:        LGPLv3
URL:            http://www.spice-space.org
Source0:        https://gitlab.freedesktop.org/spice/spice-html5/-/archive/spice-html5-%{version}/spice-html5-spice-html5-%{version}.tar.bz2

BuildRequires:  make
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
BuildArch:      noarch

%description
%{name} is a Javascript SPICE client.  This includes a simple HTML
page to initiate a session, and the client itself.  It includes a configuration
file for Apache, but should work with any web server.

%prep
%setup -q -n spice-html5-spice-html5-%{version}

%build

%install
%make_install

%files
%{_datadir}/%{name}
%doc COPYING COPYING.LESSER README TODO apache.conf.sample
