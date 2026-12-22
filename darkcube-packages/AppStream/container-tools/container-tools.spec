Name: container-tools
Version: 1
Release: 17%{?dist}
Summary: A meta-package with container tools such as podman, buildah, skopeo, etc.
License: MIT
BuildArch: noarch
Requires: aardvark-dns >= 2:1.9.0-1
Requires: buildah >= 1:1.33.2-1
Requires: conmon
Requires: (container-selinux >= 2:2.162.1 if selinux-policy)
Requires: containers-common
Requires: fuse-overlayfs
Requires: netavark >= 2:1.9.0-1
Requires: podman >= 2:4.8.1-1
Requires: podman-docker
Requires: podman-manpages
Requires: python3-podman >= 3:4.8.0.post1-1
Requires: oci-runtime
Requires: crun >= 0.19
Requires: skopeo >= 2:1.14.0-1
Requires: slirp4netns
Requires: cockpit-podman
Requires: toolbox
Requires: udica
Suggests: oci-seccomp-bpf-hook

BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
%description
Latest versions of podman, buildah, skopeo, crun, conmon, CRIU, Udica, etc as
well as dependencies such as container-selinux built and tested together, and
updated.

%package tests
Summary: Test packages for container-tools
Requires: %{name} = %{?epoch:%{epoch}:}%{version}-%{release}
Requires: buildah-tests
Requires: podman-tests
Requires: skopeo-tests

%description tests
This package contains system tests for %{name}.

%prep

%build

%install

%files

%files tests
