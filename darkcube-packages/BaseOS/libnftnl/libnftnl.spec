Name:           libnftnl
Version:        1.3.0
Release:        3%{?dist}
Summary:        Library for low-level interaction with nftables Netlink's API over libmnl
License:        GPL-2.0-or-later
URL:            https://netfilter.org/projects/libnftnl/
Source0:        %{url}/files/%{name}-%{version}.tar.xz

Patch1:             0001-udata-Introduce-NFTNL_UDATA_TABLE_NFT-VER-BLD.patch
Patch2:             0002-utils-Add-helpers-for-interface-name-wildcards.patch
Patch3:             0003-utils-Drop-asterisk-from-end-of-NFTA_DEVICE_PREFIX-s.patch
Patch4:             0004-set_elem-Review-debug-output.patch
Patch5:             0005-expr-data_reg-Avoid-extra-whitespace.patch
Patch6:             0006-expr-Pass-byteorder-to-struct-expr_ops-set-callback.patch
Patch7:             0007-data_reg-Introduce-struct-nftnl_data_reg-byteorder-f.patch
Patch8:             0008-data_reg-Introduce-struct-nftnl_data_reg-sizes-array.patch
Patch9:             0009-Introduce-nftnl_-expr-set_elem-_set_imm.patch
Patch10:            0010-data_reg-Respect-data-byteorder-when-printing.patch
Patch11:            0011-data_reg-Support-concatenated-data.patch
Patch12:            0012-udata-Store-u32-udata-values-in-Big-Endian.patch
Patch13:            0013-Revert-udata-Store-u32-udata-values-in-Big-Endian.patch
Patch14:            0014-src-Do-not-include-userdata-content-in-debug-output.patch

BuildRequires:  libmnl-devel
BuildRequires:  gcc
BuildRequires:  make
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%description
A library for low-level interaction with nftables Netlink's API over libmnl.

%package        devel
Summary:        Development files for %{name}
Requires:       %{name}%{_isa} = %{version}-%{release}

%description    devel
The %{name}-devel package contains libraries and header files for
developing applications that use %{name}.

%prep
%autosetup -p1

%build

%configure --disable-static --disable-silent-rules
%make_build

%check
%make_build check

%install
%make_install
find $RPM_BUILD_ROOT -name '*.la' -exec rm -f {} ';'

%files
%doc COPYING
%{_libdir}/*.so.*

%files devel
%{_libdir}/libnft*.so
%{_libdir}/pkgconfig/libnftnl.pc
%{_includedir}/libnftnl
