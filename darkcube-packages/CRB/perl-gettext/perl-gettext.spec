%global tarname Locale-gettext

Name:           perl-gettext
Version:        1.07
Release:        35%{?dist}
Summary:        Interface to gettext family of functions

License:        GPL-1.0-or-later OR Artistic-1.0-Perl
URL:            https://metacpan.org/release/gettext
Source0:        https://cpan.metacpan.org/authors/id/P/PV/PVANDRY/%{tarname}-%{version}.tar.gz

BuildRequires:  gcc
BuildRequires:  %{__make}
BuildRequires:  %{__perl}

BuildRequires:  perl-devel
BuildRequires:  perl-generators
BuildRequires:  perl(Config)
BuildRequires:  perl(ExtUtils::MakeMaker)
BuildRequires:  gettext
BuildRequires:  perl(Carp)
BuildRequires:  perl(Exporter)
BuildRequires:  perl(DynaLoader)
BuildRequires:  perl(POSIX)

BuildRequires:  perl(Encode)
BuildRequires:  perl(Test)

BuildRequires:  glibc-langpack-en
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%global __provides_exclude_from %{?__provides_exclude_from:%__provides_exclude_from|}^%{_libexecdir}
%global __requires_exclude %{?__requires_exclude:%__requires_exclude|}^perl\\(test_data.*\\)

%description
The gettext module permits access from perl to the gettext() family of
functions for retrieving message strings from databases constructed to
internationalize software.

%package -n perl-%{tarname}
Summary:        %{summary}

%description -n perl-%{tarname}
The gettext module permits access from perl to the gettext() family of
functions for retrieving message strings from databases constructed to
internationalize software.

%package -n perl-%{tarname}-tests
Summary:        Tests for %{name}
Requires:       perl-%{tarname} = %{?epoch:%{epoch}:}%{version}-%{release}
Requires:       perl-Test-Harness

%description -n perl-%{tarname}-tests
Tests from perl-%{tarname}. Execute them
with "%{_libexecdir}/perl-%{tarname}/test".

%prep
%setup -q -n %{tarname}-%{version}
for F in t/*.t; do
    perl -i -MConfig -ple 'print $Config{startperl} if $. == 1 && !s{\A#!.*perl\b}{$Config{startperl}}' "$F"
    chmod +x "$F"
done

%build
%{__perl} Makefile.PL INSTALLDIRS=vendor OPTIMIZE="$RPM_OPT_FLAGS" NO_PACKLIST=1 NO_PERLLOCAL=1
%{make_build}

%install
%{make_install}
%{_fixperms} $RPM_BUILD_ROOT/*
mkdir -p $RPM_BUILD_ROOT%{_libexecdir}/perl-%{tarname}
cp -a t test_data $RPM_BUILD_ROOT%{_libexecdir}/perl-%{tarname}
cat > $RPM_BUILD_ROOT%{_libexecdir}/perl-%{tarname}/test << 'EOF'
#!/bin/sh
cd %{_libexecdir}/perl-%{tarname} && exec prove -I . -j "$(getconf _NPROCESSORS_ONLN)"
EOF
chmod +x $RPM_BUILD_ROOT%{_libexecdir}/perl-%{tarname}/test

%check
LANG=en_US.UTF-8 %{__make} test

%files -n perl-%{tarname}
%doc README
%{perl_vendorarch}/auto/Locale
%{perl_vendorarch}/Locale
%{_mandir}/man3/*.3*

%files -n perl-%{tarname}-tests
%{_libexecdir}/perl-%{tarname}
