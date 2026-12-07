Name:           darkcube-bookmarks
Version:        10
Release:        1%{?dist}
Summary:        DarkCube bookmarks
Group:          Applications/Internet
License:        GFDL
URL:            http://www.darkcube.org
Source0:        default-bookmarks.html
BuildRoot:      %{_tmppath}/%{name}-%{version}-%{release}-root-%(%{__id_u} -n)
BuildArch:      noarch
Provides:       system-bookmarks




BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
%description
This package contains the default bookmarks for DarkCube

%prep

%build

%install
%{__rm} -rf $RPM_BUILD_ROOT
%{__mkdir_p} $RPM_BUILD_ROOT%{_datadir}/bookmarks
install -p -m 644 %{SOURCE0} $RPM_BUILD_ROOT%{_datadir}/bookmarks


%clean
%{__rm} -rf $RPM_BUILD_ROOT


%files
%defattr(-,root,root,-)
%dir %{_datadir}/bookmarks
%{_datadir}/bookmarks/default-bookmarks.html

%changelog
* Fri Aug 09 2024 Andrew Lukoshko <alukoshko@almalinux.org> - 10-1
- Initial release for DarkCube 10
