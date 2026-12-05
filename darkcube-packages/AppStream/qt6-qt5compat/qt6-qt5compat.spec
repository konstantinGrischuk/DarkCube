
%global qt_module qt5compat

%global examples 1

#global unstable 1
%if 0%{?unstable}
%global prerelease rc2
%endif

%global examples 1
%global build_tests 1

Summary: Qt6 - Qt 5 Compatibility Libraries
Name:    qt6-%{qt_module}
Version: 6.10.1
Release: 2%{?dist}.1

License: LGPL-3.0-only OR GPL-3.0-only WITH Qt-GPL-exception-1.0
Url:     http://www.qt.io
%global majmin %(echo %{version} | cut -d. -f1-2)
%global  qt_version %(echo %{version} | cut -d~ -f1)

%if 0%{?unstable}
Source0: https://download.qt.io/development_releases/qt/%{majmin}/%{qt_version}/submodules/%{qt_module}-everywhere-src-%{qt_version}-%{prerelease}.tar.xz
%else
Source0: https://download.qt.io/official_releases/qt/%{majmin}/%{version}/submodules/%{qt_module}-everywhere-src-%{version}.tar.xz
%endif

# Upstream patches
# https://issues.redhat.com/browse/RHEL-247204
# https://download.qt.io/official_releases/qt/6.10/CVE-2026-9499-qt5compat-6.10.diff
Patch0: qt5compat-6.10.1-CVE-2026-9499.patch

# CVE-2026-100140
# https://github.com/qt/qt5compat/commit/6cae8a4aebc82fb59116d55a551c168b2cd9e053
# https://github.com/qt/qt5compat/commit/4b72520e50cd04f2c29524f28bf77eefc81956fe
# https://github.com/qt/qt5compat/commit/0d2c086cb8cfa6833b82abb200b53a51a0321bdf
# https://github.com/qt/qt5compat/commit/a8def6219491537fd9dbdb74d98b8f67946ad82d
Patch1: qt5compat-sax-use-ranged-for-loops.patch
Patch2: qt5compat-sax-port-internal-implementation-to-qsizetype.patch
Patch3: qt5compat-sax-avoid-integer-truncation-when-reporting-column-and-line.patch
Patch4: qt5compat-qxmlattributes-do-not-allow-more-than-int-max-attributes.patch
# CVE-2026-97845
# https://github.com/qt/qt5compat/commit/24bcae6106ffb43817833635e2c0534485b0e8b2
# https://github.com/qt/qt5compat/commit/7506719c627ad01e6cd963921d84e75820e1939e
# https://github.com/qt/qt5compat/commit/de2eda7048492fef213d3b45ca15af20f2eb2b4b
# https://github.com/qt/qt5compat/commit/a36eb11cf7f6fe4831baf0d80a28e90a7c3bf926
# https://github.com/qt/qt5compat/commit/464577c5f76dc8f11ab5badd49d1f81c96a607e4
# https://github.com/qt/qt5compat/commit/40a613fd423968184367a9d5668071f8b74d1701
Patch5: qt5compat-qxmlsimplereader-extract-method-to-unwind-the-parse-stack.patch
Patch6: qt5compat-qxmlsimplereader-extract-method-private-resumesuspendedcall.patch
Patch7: qt5compat-qxmlsimplereader-extract-methods-private-parse-element-content-frame.patch
Patch8: qt5compat-qxmlsimplereader-extract-method-parsenestedframes.patch
Patch9: qt5compat-qxmlsimplereader-fix-unbounded-recursion-when-parsing-nested-elements.patch
Patch10: qt5compat-qxmlsimplereader-fix-unbounded-recursion-when-parsing-dtd.patch
# CVE-2026-105925
# https://github.com/qt/qt5compat/commit/82cccc5cd6842c51f0217842329a9961754a44c3
# https://github.com/qt/qt5compat/commit/b79352273c9a841efeddfa768646f0cc9e378a4d
# https://github.com/qt/qt5compat/commit/039d8e1ef3e7e5b23924bcfa725bd80d6368e0ab
# https://github.com/qt/qt5compat/commit/3aee49e27e58b41af1050ec1b71bb71a9ad5ddfc
Patch11: qt5compat-qxmlsimplereader-add-tests-that-show-unconstrained-entity-expansion.patch
Patch12: qt5compat-qxmlsimplereader-limit-entity-expansion-size-at-expansion-time.patch
Patch13: qt5compat-qxmlsimplereader-add-parameter-entity-length-checks.patch
Patch14: qt5compat-qxmlsimplereader-add-a-property-to-control-entity-expansion-limit.patch

# Upstreamable patches

BuildRequires: gcc-c++
BuildRequires: cmake
BuildRequires: ninja-build
BuildRequires: qt6-qtbase-devel >= %{version}
BuildRequires: qt6-qtbase-private-devel
# qt6-qtdeclarative is required for QtGraphicalEffects
BuildRequires: qt6-qtdeclarative-devel
BuildRequires: qt6-qtshadertools-devel
BuildRequires: pkgconfig(xkbcommon)
%{?_qt6:Requires: %{_qt6}%{?_isa} = %{_qt6_version}}
BuildRequires: libicu-devel

%description
%{summary}.

%package devel
Summary: Development files for %{name}
Requires: %{name}%{?_isa} = %{version}-%{release}
Requires: qt6-qtbase-devel%{?_isa}
%description devel
%{summary}.

%if 0%{?examples}
%package examples
Summary: Programming examples for %{name}
Requires: %{name}%{?_isa} = %{version}-%{release}
%description examples
%{summary}.
%endif

%if 0%{?build_tests}
%package tests
Summary: Unit tests for %{name}
Requires: %{name}%{?_isa} = %{version}-%{release}

%description tests
%{summary}.
%endif


%prep
%autosetup -n %{qt_module}-everywhere-src-%{qt_version}%{?unstable:-%{prerelease}} -p1


%build
%cmake_qt6 \
  -DQT_BUILD_EXAMPLES:BOOL=%{?examples:ON}%{!?examples:OFF} \
  -DQT_BUILD_TESTS=%{?build_tests:ON}%{!?build_tests:OFF} \
  -DQT_INSTALL_EXAMPLES_SOURCES=%{?examples:ON}%{!?examples:OFF}

%cmake_build


%install
%if 0%{?build_tests}
%qt6_dont_autoinstall_tests
%endif

%cmake_install

%if 0%{?build_tests}
%qt6_install_tests
%endif

## .prl/.la file love
# nuke .prl reference(s) to %%buildroot, excessive (.la-like) libs
pushd %{buildroot}%{_qt6_libdir}
for prl_file in libQt6*.prl ; do
  sed -i -e "/^QMAKE_PRL_BUILD_DIR/d" ${prl_file}
  if [ -f "$(basename ${prl_file} .prl).so" ]; then
    rm -fv "$(basename ${prl_file} .prl).la"
    sed -i -e "/^QMAKE_PRL_LIBS/d" ${prl_file}
  fi
done
popd


%ldconfig_scriptlets

%files
%license LICENSES/*
%{_qt6_archdatadir}/sbom/%{qt_module}-%{qt_version}.spdx
%{_qt6_libdir}/libQt6Core5Compat.so.6*
%{_qt6_libdir}/qt6/qml/Qt5Compat/GraphicalEffects/*

%files devel
%{_qt6_headerdir}/QtCore5Compat/
%{_qt6_libdir}/libQt6Core5Compat.prl
%{_qt6_libdir}/libQt6Core5Compat.so
%{_qt6_libdir}/cmake/Qt6/FindWrapIconv.cmake
%{_qt6_libdir}/cmake/Qt6Qml/QmlPlugins/*.cmake
%{_qt6_libdir}/cmake/Qt6BuildInternals/StandaloneTests/Qt5CompatTestsConfig.cmake
%dir %{_qt6_libdir}/cmake/Qt6Core5Compat/
%dir %{_qt6_libdir}/cmake/Qt6Core5CompatPrivate/
%{_qt6_libdir}/cmake/Qt6Core5Compat/*.cmake
%{_qt6_libdir}/cmake/Qt6Core5CompatPrivate/*.cmake
%{_qt6_archdatadir}/mkspecs/modules/*.pri
%{_qt6_libdir}/qt6/modules/*.json
%{_qt6_libdir}/qt6/metatypes/qt6*_metatypes.json
%{_qt6_libdir}/pkgconfig/*.pc

%if 0%{?examples}
%files examples
%{_qt6_examplesdir}/
%endif

%if 0%{?build_tests}
%files tests
%{_qt6_archdatadir}/tests
%endif

%changelog
* Mon Nov 30 2026 Jan Grulich <jgrulich@redhat.com> - 6.10.1-2.1
- Fix integer overflow in XML QXmlSimpleReader (CVE-2026-100140)
- Fix uncontrolled recursion in QXmlSimplReader XML parsing (CVE-2026-97845)
- Fix denial of service in QXmlSimplReader (CVE-2026-105925)
  Resolves: RHEL-307710

* Tue Aug 25 2026 RHEL Packaging Agent <redhat-ymir-agent@redhat.com> - 6.10.1-2
- Fix out-of-bounds read in QTextCodec::codecForName() (CVE-2026-9499)
  Resolves: RHEL-247207

* Mon Nov 24 2025 Jan Grulich <jgrulich@redhat.com> - 6.10.1-1
- 6.10.1
  Resolves: RHEL-109197

* Fri Jun 06 2025 Jan Grulich <jgrulich@redhat.com> - 6.9.1-2
- Rebuild (broken buildroot)
  Resolves: RHEL-78530

* Wed May 14 2025 Jan Grulich <jgrulich@redhat.com> - 6.9.1-1
- 6.9.1
  Resolves: RHEL-78530

* Fri Dec 06 2024 Jan Grulich <jgrulich@redhat.com> - 6.8.1-1
- 6.8.1
  Resolves: RHEL-53982

* Tue Oct 29 2024 Troy Dawson <tdawson@redhat.com> - 6.7.1-4
- Bump release for October 2024 mass rebuild:
  Resolves: RHEL-64018

* Mon Jun 24 2024 Troy Dawson <tdawson@redhat.com> - 6.7.1-3
- Bump release for June 2024 mass rebuild

* Tue Jun 04 2024 Jan Grulich <jgrulich@redhat.com> - 6.7.1-2
- Add rpminspect.yaml
  Resolves: RHEL-36430

* Fri May 31 2024 Jan Grulich <jgrulich@redhat.com> - 6.7.1-1
- 6.7.1
  Resolves: RHEL-36430

* Fri Apr 19 2024 Jan Grulich <jgrulich@redhat.com> - 6.7.0-1
- 6.7.0
  Resolves: RHEL-27845
  Resolves: RHEL-31146

* Wed Mar 27 2024 Jan Grulich <jgrulich@redhat.com> - 6.6.1-5
- Add -tests subpackage with unit tests that can run in CI
  Resolves: RHEL-28239

* Wed Jan 31 2024 Pete Walter <pwalter@fedoraproject.org> - 6.6.1-4
- Rebuild for ICU 74

* Fri Jan 26 2024 Fedora Release Engineering <releng@fedoraproject.org> - 6.6.1-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Mon Jan 22 2024 Fedora Release Engineering <releng@fedoraproject.org> - 6.6.1-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Mon Nov 27 2023 Jan Grulich <jgrulich@redhat.com> - 6.6.1-1
- 6.6.1

* Tue Oct 10 2023 Jan Grulich <jgrulich@redhat.com> - 6.6.0-1
- 6.6.0

* Sun Oct 01 2023 Justin Zobel <justin.zobel@gmail.com> - 6.5.3-1
- new version

* Fri Jul 21 2023 Fedora Release Engineering <releng@fedoraproject.org> - 6.5.2-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_39_Mass_Rebuild

* Fri Jul 21 2023 Jan Grulich <jgrulich@redhat.com> - 6.5.2-1
- 6.5.2

* Thu Jul 13 2023 František Zatloukal <fzatlouk@redhat.com> - 6.5.1-5
- Rebuilt for ICU 73.2

* Wed Jul 12 2023 Jan Grulich <jgrulich@redhat.com> - 6.5.1-4
- Rebuild for qtbase private API version change

* Wed Jul 12 2023 Jan Grulich <jgrulich@redhat.com> - 6.5.1-3
- Rebuild for qtbase private API version change

* Tue Jul 11 2023 František Zatloukal <fzatlouk@redhat.com> - 6.5.1-2
- Rebuilt for ICU 73.2

* Mon May 22 2023 Jan Grulich <jgrulich@redhat.com> - 6.5.1-1
- 6.5.1

* Tue Apr 04 2023 Jan Grulich <jgrulich@redhat.com> - 6.5.0-1
- 6.5.0

* Thu Mar 23 2023 Jan Grulich <jgrulich@redhat.com> - 6.4.3-1
- 6.4.3

* Tue Jan 31 2023 Jan Grulich <jgrulich@redhat.com> - 6.4.2-3
- migrated to SPDX license

* Fri Jan 20 2023 Fedora Release Engineering <releng@fedoraproject.org> - 6.4.2-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_38_Mass_Rebuild

* Mon Jan 16 2023 Jan Grulich <jgrulich@redhat.com> - 6.4.2-1
- 6.4.2

* Sat Dec 31 2022 Pete Walter <pwalter@fedoraproject.org> - 6.4.1-2
- Rebuild for ICU 72

* Wed Nov 23 2022 Jan Grulich <jgrulich@redhat.com> - 6.4.1-1
- 6.4.1

* Mon Oct 31 2022 Jan Grulich <jgrulich@redhat.com> - 6.4.0-1
- 6.4.0

* Mon Aug 01 2022 Frantisek Zatloukal <fzatlouk@redhat.com> - 6.3.1-3
- Rebuilt for ICU 71.1

* Sat Jul 23 2022 Fedora Release Engineering <releng@fedoraproject.org> - 6.3.1-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_37_Mass_Rebuild

* Wed Jul 13 2022 Jan Grulich <jgrulich@redhat.com> - 6.3.1-1
- 6.3.1

* Wed Apr 13 2022 Jan Grulich <jgrulich@redhat.com> - 6.3.0-1
- 6.3.0

* Fri Feb 25 2022 Jan Grulich <jgrulich@redhat.com> - 6.2.3-2
- Enable s390x builds

* Mon Jan 31 2022 Jan Grulich <jgrulich@redhat.com> - 6.2.3-1
- 6.2.3

* Mon Jan 31 2022 Uwe Klotz <uwe.klotz@gmail.com> - 6.2.2-3
- Add missing unpackaged files for QtGraphicalEffects

* Fri Jan 21 2022 Fedora Release Engineering <releng@fedoraproject.org> - 6.2.2-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_36_Mass_Rebuild

* Tue Dec 14 2021 Jan Grulich <jgrulich@redhat.com> - 6.2.2-1
- 6.2.2

* Fri Oct 29 2021 Jan Grulich <jgrulich@redhat.com> - 6.2.1-1
- 6.2.1

* Thu Sep 30 2021 Jan Grulich <jgrulich@redhat.com> - 6.2.0-1
- 6.2.0

* Mon Sep 27 2021 Jan Grulich <jgrulich@redhat.com> - 6.2.0~rc2-1
- 6.2.0 - rc2

* Sat Sep 18 2021 Jan Grulich <jgrulich@redhat.com> - 6.2.0~rc-1
- 6.2.0 - rc

* Mon Sep 13 2021 Jan Grulich <jgrulich@redhat.com> - 6.2.0~beta4-1
- 6.2.0 - beta4

* Thu Aug 12 2021 Jan Grulich <jgrulich@redhat.com> - 6.1.2-1
- 6.1.2

* Fri Jul 23 2021 Fedora Release Engineering <releng@fedoraproject.org> - 6.1.1-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_35_Mass_Rebuild

* Mon Jun 07 2021 Jan Grulich <jgrulich@redhat.com> - 6.1.1-1
- 6.1.1

* Thu May 20 2021 Pete Walter <pwalter@fedoraproject.org> - 6.1.0-2
- Rebuild for ICU 69

* Thu May 06 2021 Jan Grulich <jgrulich@redhat.com> - 6.1.0-1
- 6.1.0

* Mon Apr 05 2021 Jan Grulich <jgrulich@redhat.com> - 6.0.3-1
- 6.0.3

* Thu Feb 04 2021 Jan Grulich <jgrulich@redhat.com> - 6.0.1-1
- 6.0.1

* Wed Jan 27 2021 Fedora Release Engineering <releng@fedoraproject.org> - 6.0.0-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_34_Mass_Rebuild

* Wed Jan 13 2021 Jan Grulich <jgrulich@redhat.com> - 6.0.0
- 6.0.0
