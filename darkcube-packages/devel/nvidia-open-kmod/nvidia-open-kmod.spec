%{!?x86_64: %global x86_64 x86_64 amd64 em64t}
%{!?arm64: %global arm64 aarch64}

%{!?kernel_module_package_buildreqs:%global kernel_module_package_buildreqs kernel-devel kernel-abi-stablelists darkcube-rpm-config kernel-rpm-macros elfutils-libelf-devel kmod}

%undefine _auto_set_build_flags

%dnl %global kernel_extra_flavor_devel_packages kernel-debug-devel
%ifarch %{arm64}
%dnl %global kernel_extra_flavor_devel_packages %{?kernel_extra_flavor_devel_packages} kernel-64k-devel kernel-64k-debug-devel
%global kernel_extra_flavor_devel_packages %{?kernel_extra_flavor_devel_packages} kernel-64k-devel
%endif

%global kmodname nvidia-open

Name:           %{kmodname}-kmod
Version:        580.105.08
Release:        2%{?dist}
Summary:        Kernel module (kmod) for NVIDIA GPU hardware

License:        GPL-2.0-only and MIT
URL:            https://github.com/NVIDIA/open-gpu-kernel-modules
Source0:        %{url}/archive/%{version}/open-gpu-kernel-modules-%{version}.tar.gz

Patch0:         0001-kernel-open-nvidia-drm-Enable-kernel-mode-setting-by.patch

Source10:       kmod-%{kmodname}.spec.preamble

Source20:       kmp-local-override.macros
Source21:       kmodtool-local-override

BuildRequires:  git-core

BuildRequires:  kernel-rpm-macros
BuildRequires:  %kernel_module_package_buildreqs
%{?kernel_extra_flavor_devel_packages:BuildRequires:  %kernel_extra_flavor_devel_packages}
BuildRequires:  %{_bindir}/envsubst
BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  make
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

Requires:      nvidia-kmod-common = 3:%{version}

ExclusiveArch:  %{x86_64} %{arm64}

%{load:%{S:20}}

%{?kernel_module_package:%kernel_module_package -s %{S:21} -n %{kmodname} -p %{S:10}}

%description
This package contains the kernel modules for providing
hardware support for the NVIDIA Turing (GTX 16/RTX 20)
and newer models of GPU hardware.

%files
%license COPYING
%doc README.md

%prep
%if "%{modsign_os}" != "darkcube-nvidia-signing"
%{error:modsign_os macro not set to darkcube-nvidia-signing, exiting}
%endif

%autosetup -n open-gpu-kernel-modules-%{version} -S git_am

for flavor in %{flavors_to_build}; do
    cp -a ../open-gpu-kernel-modules-%{version} ../%{name}-%{version}-kmodbuild-$flavor
    mv ../%{name}-%{version}-kmodbuild-$flavor .
done

%build
export NV_EXCLUDE_KERNEL_MODULES=nvidia-peermem
for flavor in %{flavors_to_build}; do
    pushd %{name}-%{version}-kmodbuild-$flavor
    export SYSSRC=%{kernel_source $flavor}
    %make_build modules
    popd
done

%install
export INSTALL_MOD_PATH=%{buildroot}
export INSTALL_MOD_DIR=extra/%{kmodname}
export NV_EXCLUDE_KERNEL_MODULES=nvidia-peermem
for flavor in %{flavors_to_build}; do
    pushd %{name}-%{version}-kmodbuild-$flavor
    export SYSSRC=%{kernel_source $flavor}
    %{__make} V=1 modules_install
    popd
done
