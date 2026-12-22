Summary: A utility which provides statistics based on the output of diff
Name: diffstat
Version: 1.66
Release: 3%{?dist}
License: MIT
URL: https://invisible-island.net/diffstat
Source0: https://invisible-mirror.net/archives/diffstat/%{name}-%{version}.tgz
Source1: COPYING

BuildRequires: gcc
BuildRequires: xz
BuildRequires: make
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%description
The diff command compares files line by line.  Diffstat reads the
output of the diff command and displays a histogram of the insertions,
deletions and modifications in each file.  Diffstat is commonly used
to provide a summary of the changes in large, complex patch files.

Install diffstat if you need a program which provides a summary of the
diff command's output.

%prep
%setup -q

%build
%configure
%make_build

%install
%make_install
cp %{SOURCE1} .

%check
make check

%files
%license COPYING
%doc CHANGES README
%{_bindir}/diffstat
%{_mandir}/*/*
