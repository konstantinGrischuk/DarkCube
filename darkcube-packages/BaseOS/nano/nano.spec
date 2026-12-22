Summary:         A small text editor
Name:            nano
Version:         8.1
Release:         3%{?dist}
License:         GPL-3.0-or-later
URL:             https://www.nano-editor.org

Source0:         https://www.nano-editor.org/dist/latest/%{name}-%{version}.tar.xz
Source1:         https://www.nano-editor.org/dist/latest/%{name}-%{version}.tar.xz.asc
Source2:         bensberg.pgp

Source3:         nanorc

Patch0:          nano-8.1-fix-leak-after-linter-failure.patch

BuildRequires:   file-devel
BuildRequires:   gettext-devel
BuildRequires:   gcc
BuildRequires:   git
BuildRequires:   gnupg2
BuildRequires:   groff
BuildRequires:   make
BuildRequires:   ncurses-devel
BuildRequires:   sed
BuildRequires:   texinfo
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
Conflicts:       filesystem < 3

%description
GNU nano is a small and friendly text editor.

%prep
%{gpgverify} --keyring='%{SOURCE2}' --signature='%{SOURCE1}' --data='%{SOURCE0}'
%autosetup -S git

%build
mkdir build
cd build
%global _configure ../configure
%configure
%make_build

sed -e 's/^#.*set speller.*$/set speller "hunspell"/' \
    -e 's|^# \(include "/usr/share/nano/\*.nanorc"\)|\1|' \
    %{SOURCE3} doc/sample.nanorc > ./nanorc

%install
cd build
%make_install
rm -f %{buildroot}%{_infodir}/dir

rm -f %{buildroot}%{_docdir}/nano/{nano,nano.1,nanorc.5,rnano.1}.html

mkdir -p %{buildroot}%{_sysconfdir}
install -m 0644 ./nanorc %{buildroot}%{_sysconfdir}/nanorc

mv %{buildroot}%{_datadir}/nano/extra/* %{buildroot}%{_datadir}/nano
rm -rf %{buildroot}%{_datadir}/nano/extra

%find_lang %{name}

%files -f build/%{name}.lang
%license COPYING
%doc AUTHORS ChangeLog NEWS README THANKS TODO
%doc build/doc/sample.nanorc
%doc doc/{faq,nano}.html
%{_bindir}/{,r}nano
%config(noreplace) %{_sysconfdir}/nanorc
%{_mandir}/man1/{,r}nano.1*
%{_mandir}/man5/nanorc.5*
%{_infodir}/nano.info*
%{_datadir}/nano
