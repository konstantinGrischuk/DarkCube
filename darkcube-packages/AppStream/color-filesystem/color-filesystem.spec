Name:           color-filesystem
Version:        1
Release:        35%{?dist}
Summary:        Color filesystem layout

License:        LicenseRef-Not-Copyrightable
BuildArch:      noarch

Requires:  filesystem
Requires:  rpm       

BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
%description
This package provides some directories that are required/used to store color. 

%prep

%build

%install
rm -rf $RPM_BUILD_ROOT
mkdir -p $RPM_BUILD_ROOT%{_datadir}/color/icc
mkdir -p $RPM_BUILD_ROOT%{_datadir}/color/cmms
mkdir -p $RPM_BUILD_ROOT%{_datadir}/color/settings
mkdir -p $RPM_BUILD_ROOT%{_localstatedir}/lib/color/icc

mkdir -p $RPM_BUILD_ROOT%{_rpmconfigdir}/macros.d/
cat >$RPM_BUILD_ROOT%{_rpmconfigdir}/macros.d/macros.color<<EOF
%%_colordir %%_datadir/color
%%_syscolordir %%_colordir
%%_icccolordir %%_colordir/icc
%%_cmmscolordir %%_colordir/cmms
%%_settingscolordir %%_colordir/settings
EOF

%files
%dir %{_datadir}/color
%dir %{_datadir}/color/icc
%dir %{_datadir}/color/cmms
%dir %{_datadir}/color/settings
%dir %{_localstatedir}/lib/color
%dir %{_localstatedir}/lib/color/icc
%{_rpmconfigdir}/macros.d/macros.color
