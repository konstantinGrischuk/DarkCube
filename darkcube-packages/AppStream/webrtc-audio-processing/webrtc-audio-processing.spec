Name:           webrtc-audio-processing
Version:        1.3
Release:        5%{?dist}
Summary:        Library for echo cancellation

License:        BSD-3-Clause
URL:            http://www.freedesktop.org/software/pulseaudio/webrtc-audio-processing/
Source0:        http://freedesktop.org/software/pulseaudio/webrtc-audio-processing/%{name}-%{version}.tar.xz
Source1:        abseil-cpp-20230125.1.tar.gz
Source2:        abseil-cpp_20230125.1-4_patch.zip

Patch0:         arches.patch
Patch1:         65f002e.patch
Patch2:         build-abseil-cpp-from-local-tarbal.patch

BuildRequires: meson
BuildRequires: gcc gcc-c++
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%description
%{name} is a library derived from Google WebRTC project that 
provides echo cancellation functionality. This library is used by for example
PulseAudio to provide echo cancellation.

%package        devel
Summary:        Development files for %{name}
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description    devel
The %{name}-devel package contains libraries and header
files for developing applications that use %{name}.

%prep
%autosetup -p1

mkdir subprojects/packagefiles
cp %{SOURCE1} subprojects/packagefiles/
cp %{SOURCE2} subprojects/packagefiles/

%build
%meson
%meson_build \

%install
%meson_install

%ldconfig_scriptlets

%files
%doc NEWS AUTHORS README.md
%license COPYING
%{_libdir}/libwebrtc-audio-coding-1.so.3*
%{_libdir}/libwebrtc-audio-processing-1.so.3*

%files devel
%{_libdir}/libwebrtc-audio-coding-1.so
%{_libdir}/libwebrtc-audio-processing-1.so
%{_libdir}/pkgconfig/webrtc-audio-coding-1.pc
%{_libdir}/pkgconfig/webrtc-audio-processing-1.pc
%{_includedir}/webrtc-audio-processing-1/
%{_includedir}/absl/
