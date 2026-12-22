%bcond_without check

%global goipath         github.com/OpenPrinting/goipp
Version:                1.1.0

%gometa

%global common_description %{expand:
Package goipp implements the IPP core protocol in pure Go (RFC 8010).}

%global golicenses      LICENSE
%global godocs          README.md index.md

Name:           %{goname}
Release:        5%{?dist}
Summary:        IPP core protocol in pure Go (RFC 8010)

License:        BSD-2-Clause
URL:            %{gourl}
Source0:        %{gosource}

BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
%description
%{common_description}

%gopkg

%prep
%goprep
%autopatch

%install
%gopkginstall

%if %{with check}
%check
%gocheck
%endif

%gopkgfiles
