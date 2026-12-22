
%global php_base   php8.4

%global pie_vend   apcu
%global pie_proj   apcu
%global pecl_name  apcu
%global ini_name   40-%{pecl_name}.ini
%global sources    %{pecl_name}-%{version}

Name:           %{php_base}-pecl-apcu
Summary:        APC User Cache
Version:        5.1.27
Release:        2%{?dist}
Source0:        https://pecl.php.net/get/%{sources}.tgz
Source1:        %{pecl_name}.ini
Source2:        %{pecl_name}-panel.conf
Source3:        %{pecl_name}.conf.php

License:        PHP-3.01
URL:            https://pecl.php.net/package/APCu

ExcludeArch:    %{ix86}

BuildRequires:  make
BuildRequires:  gcc
BuildRequires:  %{php_base}-devel
BuildRequires:  php-pear
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

Requires:       php(zend-abi) = %{php_zend_api}
Requires:       php(api) = %{php_core_api}

Provides:       php-%{pecl_name}                 = %{version}
Provides:       php-%{pecl_name}%{?_isa}         = %{version}
Provides:       php-pecl(%{pecl_name})           = %{version}
Provides:       php-pecl(%{pecl_name})%{?_isa}   = %{version}
Provides:       php-pie(%{pie_vend}/%{pie_proj}) = %{version}
Provides:       php-%{pie_vend}-%{pie_proj}      = %{version}

%if "%{php_base}" != "php"
Requires:     %{php_base}-common%{?_isa}
Conflicts:    php-pecl-%{pecl_name}
Provides:     php-pecl-%{pecl_name} = %{version}-%{release}
Provides:     php-pecl-%{pecl_name}%{?_isa} = %{version}-%{release}
%endif

%description
APCu is userland caching: APC stripped of opcode caching.

APCu only supports userland caching of variables.

The %{?sub_prefix}php-pecl-apcu-bc package provides a drop
in replacement for APC.

%package devel
Summary:       APCu developer files (header)
Requires:      %{name}%{?_isa} = %{version}-%{release}

%if "%{php_base}" == "php"
Requires:     php-devel%{?_isa}
%else
Requires:     %{php_base}-devel%{?_isa}
Requires:     %{php_base}-common%{?_isa}
Conflicts:    php-pecl-%{pecl_name}-devel
Provides:     php-pecl-%{pecl_name}-devel = %{version}-%{release}
Provides:     php-pecl-%{pecl_name}-devel%{?_isa} = %{version}-%{release}
%endif

%description devel
These are the files needed to compile programs using APCu.

%if "%{php_base}" == "php"
%package -n apcu-panel
%else
%package panel
Requires:      %{php_base}-common
Conflicts:     apcu-panel
Provides:      apcu-panel = %{version}-%{release}
%endif
Summary:       APCu control panel
BuildArch:     noarch
Requires:      %{name} = %{version}-%{release}
Requires:      php(httpd)
Requires:      php-gd
Requires:      httpd

%if "%{php_base}" == "php"
%description -n apcu-panel
%else
%description panel
%endif
This package provides the APCu control panel, with Apache
configuration, available on http://localhost/apcu-panel/

%prep
%setup -qc

sed -e '/LICENSE/s/role="doc"/role="src"/' -i package.xml

cd %{sources}
extver=$(sed -n '/#define PHP_APCU_VERSION/{s/.* "//;s/".*$//;p}' php_apc.h)
if test "x${extver}" != "x%{version}"; then
   : Error: Upstream extension version is ${extver}, expecting %{version}.
   exit 1
fi
cd ..

sed -e s:apc.conf.php:%{_sysconfdir}/apcu-panel/conf.php:g \
    -i  %{sources}/apc.php

%build
cd %{sources}
%{__phpize}
sed -e 's/INSTALL_ROOT/DESTDIR/' -i build/Makefile.global

%configure \
   --enable-apcu \
   --with-php-config=%{__phpconfig}

%make_build

%install
cd %{sources}

%make_install
install -D -m 644 %{SOURCE1} %{buildroot}%{php_inidir}/%{ini_name}

install -D -m 644 ../package.xml %{buildroot}%{pecl_xmldir}/%{name}.xml

install -D -m 644 -p apc.php  \
        %{buildroot}%{_datadir}/apcu-panel/index.php
install -D -m 644 -p %{SOURCE2} \
        %{buildroot}%{_sysconfdir}/httpd/conf.d/apcu-panel.conf
install -D -m 644 -p %{SOURCE3} \
        %{buildroot}%{_sysconfdir}/apcu-panel/conf.php

for i in $(grep 'role="test"' ../package.xml | sed -e 's/^.*name="//;s/".*$//')
do install -Dpm 644 $i %{buildroot}%{pecl_testdir}/%{pecl_name}/$i
done
for i in $(grep 'role="doc"' ../package.xml | sed -e 's/^.*name="//;s/".*$//')
do install -Dpm 644 $i %{buildroot}%{pecl_docdir}/%{pecl_name}/$i
done

%check
cd %{sources}
%{__php} -n \
   -d extension=%{buildroot}%{php_extdir}/%{pecl_name}.so \
   -m | grep '^apcu$'

TEST_PHP_EXECUTABLE=%{__php} \
TEST_PHP_ARGS="-n -d extension=%{buildroot}%{php_extdir}/%{pecl_name}.so" \
%{__php} -n run-tests.php -q --show-diff

%files
%license %{sources}/LICENSE
%doc %{pecl_docdir}/%{pecl_name}
%{pecl_xmldir}/%{name}.xml

%config(noreplace) %{php_inidir}/%{ini_name}
%{php_extdir}/%{pecl_name}.so

%files devel
%doc %{pecl_testdir}/%{pecl_name}
%{php_incldir}/ext/%{pecl_name}

%if "%{php_base}" == "php"
%files -n apcu-panel
%else
%files panel
%endif
%attr(550,apache,root) %dir %{_sysconfdir}/apcu-panel
%config(noreplace) %{_sysconfdir}/apcu-panel/conf.php
%config(noreplace) %{_sysconfdir}/httpd/conf.d/apcu-panel.conf
%{_datadir}/apcu-panel
