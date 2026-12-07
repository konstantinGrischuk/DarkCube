%global upstream_name %{name}

# Pinned: a benchmark whose result depends on what a mirror served that day is not
# comparable between machines, and nothing here downloads at run time.
%global clpeak_version 2.1.4

# pin different python versions per release
# el8 - 3.12
# el9 - 3.9 (default python3)
# el10 - python3.12 (default python3)
%if 0%{?rhel} == 8
%global darkcube_certify_python_pkg python3.12
%else
%global darkcube_certify_python_pkg python3
%endif
%global darkcube_certify_python %{_bindir}/%{darkcube_certify_python_pkg}

%global darkcube_certify_home %{_datadir}/%{name}

# package is byte-compiled by hand in %%install with the interpreter above
# don't auto compile against different/stock python3 version
%global _python_bytecompile_extra 0
%global __brp_python_bytecompile %{nil}

Name:           darkcube-certify
Version:        1.0.0
Release:        1%{?dist}
Summary:        DarkCube hardware certification suite

# MIT for this suite and everything vendored with it, except typing-extensions, which is
# PSF-2.0. See the bundled() list below and bundled/ for the notices.
License:        MIT AND PSF-2.0
URL:            https://github.com/DarkCube/%{upstream_name}
Source0:        %{url}/archive/v%{version}/%{upstream_name}-%{version}.tar.gz
Source1:        https://github.com/krrishnarraj/clpeak/archive/%{clpeak_version}/clpeak-%{clpeak_version}.tar.gz

BuildArch:      noarch
# dmidecode is not built for ppc64le or s390x
ExclusiveArch:  x86_64 aarch64

# Install alias
Provides:       darkcube-certify = %{version}-%{release}

# old dedicated tui package
Provides:       %{name}-tui = %{version}-%{release}
Provides:       darkcube-certify-tui = %{version}-%{release}
Obsoletes:      %{name}-tui < %{version}-%{release}
Obsoletes:      darkcube-certify-tui < %{version}-%{release}

BuildRequires:  %{darkcube_certify_python_pkg}-devel
# el8's python3.12-devel doesn't pull this in and we need it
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
# Result bundles are .tar.zst.
Requires:       zstd

# clpeak is shipped in this package and built on the host being tested
Provides:       bundled(clpeak) = %{clpeak_version}
# alma_certify/_qrcodegen.py, verbatim from Project Nayuki (MIT); its notice is in the file
Provides:       bundled(qrcodegen) = 1.8.0

# Vendored under alma_certify_tui/_vendor because Textual is not packaged across all EPEL
# releases this suite targets. Regenerate the tree and this block with
# packaging/vendor/update_vendor.py, which prints these Provides and the License.
# MIT
Provides:       bundled(python3dist(textual)) = 8.2.8
# MIT
Provides:       bundled(python3dist(rich)) = 15.0.0
# MIT
Provides:       bundled(python3dist(markdown-it-py)) = 3.0.0
# MIT
Provides:       bundled(python3dist(mdurl)) = 0.1.2
# MIT
Provides:       bundled(python3dist(mdit-py-plugins)) = 0.4.2
# MIT
Provides:       bundled(python3dist(linkify-it-py)) = 2.0.3
# MIT
Provides:       bundled(python3dist(uc-micro-py)) = 1.0.3
# MIT
Provides:       bundled(python3dist(platformdirs)) = 4.4.0
# PSF-2.0
Provides:       bundled(python3dist(typing-extensions)) = 4.16.0

# injected local shims
#   pygments  - Our own MIT null-highlighter shim, not the real Pygments. See patches/pygments/__init__.py.

# Collection stage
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

# Traces a stored result back to the suite build that measured it.
echo "%{version}-%{release}" > %{buildroot}%{darkcube_certify_home}/darkcube_certify/data/BUILDINFO

install -p -m 0644 %{SOURCE1} \
    %{buildroot}%{darkcube_certify_home}/darkcube_certify/data/clpeak-%{clpeak_version}.tar.gz

# Installed privately here rather than into %%{python3_sitelib} by the pyproject macros
%py_byte_compile %{darkcube_certify_python} %{buildroot}%{darkcube_certify_home}/darkcube_certify

# A sibling, not a submodule, so the base package stays stdlib-only
cp -a darkcube_certify_tui %{buildroot}%{darkcube_certify_home}/
%py_byte_compile %{darkcube_certify_python} %{buildroot}%{darkcube_certify_home}/darkcube_certify_tui || :

install -d %{buildroot}%{_bindir}
# A launcher rather than a console script, because this package's interpreter is not the
# default python3 on every supported release. -I (not -P, which does less and does not
# exist before 3.11) keeps the working directory, PYTHONPATH, and user site off sys.path
# for a tool that runs as root.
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

# The submission token lands here, written 0600 by `darkcube-certify register`.
install -d %{buildroot}%{_localstatedir}/cache/%{name}

# Every bundled license text in one tree, for %%files to mark. mdit-py-plugins carries a per-plugin
# notice for code it vendored in turn; those are separate copyrights.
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

# Probe sources and data the suite compiles or reads on the machine under test
for datafile in openclprobe.c vulkanprobe.c cudaprobe.cu memlat.c streamish.c \
                corpus.py dmesg-patterns.conf; do
    test -f %{buildroot}%{darkcube_certify_home}/darkcube_certify/data/$datafile || {
        echo "error: darkcube_certify/data/$datafile is missing from the package" >&2
        exit 1
    }
done

PYTHONPATH=%{buildroot}%{darkcube_certify_home} %{darkcube_certify_python} -m pytest -q tests

# module imports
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

# the guided interface and its vendored stack, with our local pygments shim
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
# 0700: this holds the submission token.
%dir %attr(0700,root,root) %{_localstatedir}/cache/%{name}
# Written by `darkcube-certify register`, so it is owned but not shipped, and goes on erase.
%ghost %attr(0600,root,root) %{_localstatedir}/cache/%{name}/token.json
%license bundled/
%{darkcube_certify_home}/darkcube_certify_tui/

%changelog
* Mon Sep 21 2026 Jonathan Wright <jonathan@almalinux.org> - 1.0.0-1
- Initial package: rewritten Python suite replacing the Ansible prototype
