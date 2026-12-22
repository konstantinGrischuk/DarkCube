%global upstream_name %{name}

%global clpeak_version 2.1.4

%if 0%{?rhel} == 8
%global darkcube_certify_python_pkg python3.12
%else
%global darkcube_certify_python_pkg python3
%endif
%global darkcube_certify_python %{_bindir}/%{darkcube_certify_python_pkg}

%global darkcube_certify_home %{_datadir}/%{name}

%global _python_bytecompile_extra 0
%global __brp_python_bytecompile %{nil}

Name:           darkcube-certify
Version:        1.0.0
Release:        1%{?dist}
Summary:        DarkCube hardware certification suite

License:        MIT AND PSF-2.0
URL:            https://github.com/DarkCube/%{upstream_name}
Source0:        %{url}/archive/v%{version}/%{upstream_name}-%{version}.tar.gz
Source1:        https://github.com/krrishnarraj/clpeak/archive/%{clpeak_version}/clpeak-%{clpeak_version}.tar.gz

BuildArch:      noarch
ExclusiveArch:  x86_64 aarch64

Provides:       darkcube-certify = %{version}-%{release}

Provides:       %{name}-tui = %{version}-%{release}
Provides:       darkcube-certify-tui = %{version}-%{release}
Obsoletes:      %{name}-tui < %{version}-%{release}
Obsoletes:      darkcube-certify-tui < %{version}-%{release}

BuildRequires:  %{darkcube_certify_python_pkg}-devel
%if 0%{?rhel} == 8
BuildRequires:  python3-rpm-macros
%endif
BuildRequires:  %{darkcube_certify_python_pkg}-pytest
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

Requires:       %{darkcube_certify_python_pkg}
%if 0%{?rhel} != 8
Requires:       python3 >= 3.9
%endif
Requires:       zstd

Provides:       bundled(clpeak) = %{clpeak_version}
Provides:       bundled(qrcodegen) = 1.8.0

Provides:       bundled(python3dist(textual)) = 8.2.8
Provides:       bundled(python3dist(rich)) = 15.0.0
Provides:       bundled(python3dist(markdown-it-py)) = 3.0.0
Provides:       bundled(python3dist(mdurl)) = 0.1.2
Provides:       bundled(python3dist(mdit-py-plugins)) = 0.4.2
Provides:       bundled(python3dist(linkify-it-py)) = 2.0.3
Provides:       bundled(python3dist(uc-micro-py)) = 1.0.3
Provides:       bundled(python3dist(platformdirs)) = 4.4.0
Provides:       bundled(python3dist(typing-extensions)) = 4.16.0

Requires:       dmidecode
Requires:       pciutils
Requires:       usbutils
Requires:       util-linux
Requires:       ethtool
Requires:       smartmontools
Requires:       nvme-cli

%description
darkcube-certify runs three kinds of certification runs on DarkCube systems:
hardware inventory collection, functional validation tests, and benchmarks.
Results are written as a versioned JSON report plus raw artifacts, bundled
into a tarball that can be submitted to the DarkCube certification web
application (Lumina) online or uploaded manually offline.

It includes the full-screen guided interface, `darkcube-certify tui`: a mouse-driven
front-end that collects the run choices, shows the command they add up to, and
either hosts the run or hands it off to the same commands as the CLI. Textual
and its dependencies are bundled because they are not packaged on every
supported EPEL release. This was a separate darkcube-certify-tui subpackage; it is
part of this one now, so the guided interface is there the first time somebody
looks for it.

%prep
%autosetup -n %{upstream_name}-%{version}

%build

%install
install -d %{buildroot}%{darkcube_certify_home}
cp -a darkcube_certify %{buildroot}%{darkcube_certify_home}/

echo "%{version}-%{release}" > %{buildroot}%{darkcube_certify_home}/darkcube_certify/data/BUILDINFO

install -p -m 0644 %{SOURCE1} \
    %{buildroot}%{darkcube_certify_home}/darkcube_certify/data/clpeak-%{clpeak_version}.tar.gz

%py_byte_compile %{darkcube_certify_python} %{buildroot}%{darkcube_certify_home}/darkcube_certify

cp -a darkcube_certify_tui %{buildroot}%{darkcube_certify_home}/
%py_byte_compile %{darkcube_certify_python} %{buildroot}%{darkcube_certify_home}/darkcube_certify_tui || :

install -d %{buildroot}%{_bindir}
cat > %{buildroot}%{_bindir}/%{name} <<EOF
#!/bin/sh
exec %{darkcube_certify_python} -I -c 'import sys; sys.path.insert(0, "%{darkcube_certify_home}"); from darkcube_certify.cli import main; sys.exit(main())' "\$@"
EOF
chmod 0755 %{buildroot}%{_bindir}/%{name}

install -d %{buildroot}%{_mandir}/man1
install -p -m 0644 %{name}.1 %{buildroot}%{_mandir}/man1/%{name}.1

install -d %{buildroot}%{_sysconfdir}/%{name}
install -p -m 0644 %{name}.conf \
    %{buildroot}%{_sysconfdir}/%{name}/%{name}.conf

install -d %{buildroot}%{_sharedstatedir}/%{name}/runs

install -d %{buildroot}%{_localstatedir}/cache/%{name}

mkdir -p bundled
cp -a darkcube_certify_tui/_vendor/licenses/. bundled/
for notice in darkcube_certify_tui/_vendor/mdit_py_plugins/*/LICENSE; do
    test -f "$notice" || continue
    install -Dp -m 0644 "$notice" \
        "bundled/mdit-py-plugins/$(basename "$(dirname "$notice")").LICENSE"
done
rm -rf %{buildroot}%{darkcube_certify_home}/darkcube_certify_tui/_vendor/licenses
rm -f %{buildroot}%{darkcube_certify_home}/darkcube_certify_tui/_vendor/mdit_py_plugins/*/LICENSE

%check
test -s %{buildroot}%{darkcube_certify_home}/darkcube_certify/data/BUILDINFO

for datafile in openclprobe.c vulkanprobe.c cudaprobe.cu memlat.c streamish.c \
                corpus.py dmesg-patterns.conf; do
    test -f %{buildroot}%{darkcube_certify_home}/darkcube_certify/data/$datafile || {
        echo "error: darkcube_certify/data/$datafile is missing from the package" >&2
        exit 1
    }
done

PYTHONPATH=%{buildroot}%{darkcube_certify_home} %{darkcube_certify_python} -m pytest -q tests

%{darkcube_certify_python} -I -c 'import importlib, pkgutil, sys; \
    sys.path.insert(0, "%{buildroot}%{darkcube_certify_home}"); \
    import darkcube_certify; \
    [importlib.import_module(module.name) \
     for module in pkgutil.walk_packages(darkcube_certify.__path__, "darkcube_certify.")]'

sh -n %{buildroot}%{_bindir}/%{name}
grep -q -- ' -I -c ' %{buildroot}%{_bindir}/%{name}
%{darkcube_certify_python} -I -c 'import sys; \
    sys.path.insert(0, "%{buildroot}%{darkcube_certify_home}"); \
    from darkcube_certify.cli import main; \
    sys.exit(main(["--help"]))' >/dev/null

%{darkcube_certify_python} -I -c 'import sys; \
    sys.path.insert(0, "%{buildroot}%{darkcube_certify_home}"); \
    import darkcube_certify_tui, darkcube_certify_tui.app; \
    import pygments; \
    assert getattr(pygments, "__vendored_stub__", False), "not the pygments shim"; \
    import textual.app, rich.traceback, textual.highlight; \
    print("guided interface import check OK")'

%files
%license LICENSE
%doc README.md docs/
%{_bindir}/%{name}
%{_mandir}/man1/%{name}.1*
%dir %{darkcube_certify_home}
%{darkcube_certify_home}/darkcube_certify/
%dir %{_sysconfdir}/%{name}
%config(noreplace) %{_sysconfdir}/%{name}/%{name}.conf
%dir %attr(0750,root,root) %{_sharedstatedir}/%{name}
%dir %attr(0750,root,root) %{_sharedstatedir}/%{name}/runs
%dir %attr(0700,root,root) %{_localstatedir}/cache/%{name}
%ghost %attr(0600,root,root) %{_localstatedir}/cache/%{name}/token.json
%license bundled/
%{darkcube_certify_home}/darkcube_certify_tui/
