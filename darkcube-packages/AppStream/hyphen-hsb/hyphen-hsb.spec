Name: hyphen-hsb
Summary: Upper Sorbian hyphenation rules
%global upstreamid 20110620
Version: 0.%{upstreamid}
Release: 28%{?dist}
Source0: hyph-hsb.tex
URL: http://tug.org/tex-hyphen
License: LPPL-1.3a
BuildArch: noarch
BuildRequires: hyphen-devel
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
Requires: hyphen
Supplements: (hyphen and langpacks-hsb)
Patch0: hyphen-hsb-cleantex.patch

%description
Upper Sorbian hyphenation rules.

%prep
%setup -T -q -c -n hyphen-hsb
cp -p %{SOURCE0} .
%patch0 -p0 -b .clean

%build
substrings.pl hyph-hsb.tex hyph_hsb_DE.dic UTF-8
echo "created with substring.pl by substrings.pl hyph-hsb.tex hyph_hsb_DE.dic UTF-8" > README
echo "---" >> README
head -n 70 hyph-hsb.tex >> README

%install
mkdir -p $RPM_BUILD_ROOT/%{_datadir}/hyphen
cp -p hyph_hsb_DE.dic $RPM_BUILD_ROOT/%{_datadir}/hyphen

%files
%doc README
%{_datadir}/hyphen/*
