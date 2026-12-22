
%global container_libs_version 6.1
%global container_libs_branch v%{container_libs_version}-rhel
%global container_libs_url https://gitlab.cee.redhat.com/sustaining-engineering/container-tools/src-git/container-libs/-/raw/%{container_libs_branch}

Name: containers-common
Epoch: 6
Version: %{container_libs_version}
Release: 2%{?dist}
License: Apache-2.0
BuildArch: noarch
ExclusiveArch: %{golang_arches} noarch
Summary: Common configuration and documentation for containers
BuildRequires: git-core
BuildRequires: go-md2man
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
Provides: skopeo-containers = %{epoch}:%{version}-%{release}
Requires: (container-selinux >= 2:2.162.1 if selinux-policy)
Requires: netavark
Suggests: fuse-overlayfs
Conflicts: podman < 5:6
Conflicts: buildah < 2:1.44
Conflicts: skopeo < 1:1.23
%if 0%{?rhel}
Requires: /etc/pki/sigstore/REKOR-signing-key
Requires: /etc/pki/sigstore/SIGSTORE-redhat-release3
%endif
URL: https://gitlab.cee.redhat.com/sustaining-engineering/container-tools/src-git/container-libs/
Source1: %{container_libs_url}/storage/storage.conf
Source2: %{container_libs_url}/storage/docs/containers-storage.conf.5.md
Source3: %{container_libs_url}/common/contrib/redhat/mounts.conf
Source4: %{container_libs_url}/image/docs/containers-registries.conf.5.md
Source5: %{container_libs_url}/image/registries.conf
Source6: %{container_libs_url}/image/docs/containers-policy.json.5.md
Source7: %{container_libs_url}/common/pkg/seccomp/seccomp.json
Source8: %{container_libs_url}/common/docs/containers-mounts.conf.5.md
Source9: %{container_libs_url}/image/docs/containers-signature.5.md
Source10: %{container_libs_url}/image/docs/containers-transports.5.md
Source11: %{container_libs_url}/image/docs/containers-certs.d.5.md
Source12: %{container_libs_url}/image/docs/containers-registries.d.5.md
Source13: %{container_libs_url}/common/pkg/config/containers.conf
Source14: %{container_libs_url}/common/docs/containers.conf.5.md
Source15: %{container_libs_url}/image/docs/containers-auth.json.5.md
Source16: %{container_libs_url}/image/docs/containers-registries.conf.d.5
Source17: https://raw.githubusercontent.com/containers/shortnames/refs/heads/main/shortnames.conf
Source18: %{container_libs_url}/common/pkg/hooks/docs/oci-hooks.5.md
Source19: 001-rhel-shortnames-pyxis.conf
Source20: 002-rhel-shortnames-overrides.conf
Source22: registry.access.redhat.com.yaml
Source23: registry.redhat.io.yaml
Source24: default-policy.json
Source25: %{container_libs_url}/image//default.yaml
Source26: %{container_libs_url}/common/docs/Containerfile.5.md
Source27: %{container_libs_url}/common/docs/containerignore.5.md
Source29: REKOR-signing-key
Source30: SIGSTORE-redhat-release3
Source31: %{container_libs_url}/common/rpm/00-containers.conf
Source32: %{container_libs_url}/common/rpm/00-storage.conf
Source33: %{container_libs_url}/common/rpm/00-storage-rootful.conf
Source34: %{container_libs_url}/common/rpm/00-rhel-registries.conf
Source35: %{container_libs_url}/common/rpm/00-storage-rootless.conf

Source100: update.sh
Source102: pyxis.sh

%description
This package contains common configuration files and documentation for container
tools ecosystem, such as Podman, Buildah and Skopeo.

It is required because the most of configuration files and docs come from projects
which are vendored into Podman, Buildah, Skopeo, etc. but they are not packaged
separately.

%package extra
Summary: Extra dependencies for Podman and Buildah
Requires: %{name} = %{epoch}:%{version}-%{release}
Requires: container-network-stack
Requires: oci-runtime
Requires: nftables
Requires: passt

%description extra
This subpackage will handle dependencies common to Podman and Buildah which are
not required by Skopeo.

%prep

%build

%install
install -dp %{buildroot}%{_sysconfdir}/containers/{certs.d,oci/hooks.d,networks,systemd,registries.conf.d,registries.d}
install -dp %{buildroot}%{_datadir}/containers/systemd
install -dp %{buildroot}%{_sharedstatedir}/containers/sigstore
install -dp %{buildroot}%{_prefix}/lib/containers/storage
install -dp -m 700 %{buildroot}%{_prefix}/lib/containers/storage/overlay-images
touch %{buildroot}%{_prefix}/lib/containers/storage/overlay-images/images.lock
install -dp -m 700 %{buildroot}%{_prefix}/lib/containers/storage/overlay-layers
touch %{buildroot}%{_prefix}/lib/containers/storage/overlay-layers/layers.lock

install -m0644 %{SOURCE1} %{buildroot}%{_datadir}/containers/storage.conf
install -m0644 %{SOURCE5} %{buildroot}%{_datadir}/containers/registries.conf
install -Dp -m0644 %{SOURCE17} %{buildroot}%{_datadir}/containers/registries.conf.d/000-shortnames.conf
%if 0%{?fedora} == 0 && 0%{?centos} == 0
    install -m0644 %{SOURCE19} %{buildroot}%{_datadir}/containers/registries.conf.d/001-rhel-shortnames.conf
    install -m0644 %{SOURCE20} %{buildroot}%{_datadir}/containers/registries.conf.d/002-rhel-shortnames-overrides.conf
%endif

install -Dp -m0644 %{SOURCE24} %{buildroot}%{_datadir}/containers/policy.json
install -Dp -m0644 %{SOURCE25} %{buildroot}%{_datadir}/containers/registries.d/default.yaml
install -Dp -m0644 %{SOURCE22} %{buildroot}%{_datadir}/containers/registries.d/registry.access.redhat.com.yaml
install -Dp -m0644 %{SOURCE23} %{buildroot}%{_datadir}/containers/registries.d/registry.redhat.io.yaml
install -dp %{buildroot}%{_sharedstatedir}/containers/sigstore

install -Dp -m0644 %{SOURCE31} %{buildroot}%{_datadir}/containers/containers.conf.d/00-vendor.conf
install -Dp -m0644 %{SOURCE32} %{buildroot}%{_datadir}/containers/storage.conf.d/00-vendor.conf
install -Dp -m0644 %{SOURCE33} %{buildroot}%{_datadir}/containers/storage.rootful.conf.d/00-vendor-rootful.conf
install -Dp -m0644 %{SOURCE35} %{buildroot}%{_datadir}/containers/storage.rootless.conf.d/00-vendor-rootless.conf
install -Dp -m0644 %{SOURCE34} %{buildroot}%{_datadir}/containers/registries.conf.d/00-vendor.conf

install -dp %{buildroot}%{_mandir}/man5
go-md2man -in %{SOURCE2} -out %{buildroot}%{_mandir}/man5/containers-storage.conf.5
go-md2man -in %{SOURCE4} -out %{buildroot}%{_mandir}/man5/containers-registries.conf.5
go-md2man -in %{SOURCE6} -out %{buildroot}%{_mandir}/man5/containers-policy.json.5
go-md2man -in %{SOURCE8} -out %{buildroot}%{_mandir}/man5/containers-mounts.conf.5
go-md2man -in %{SOURCE9} -out %{buildroot}%{_mandir}/man5/containers-signature.5
go-md2man -in %{SOURCE10} -out %{buildroot}%{_mandir}/man5/containers-transports.5
go-md2man -in %{SOURCE11} -out %{buildroot}%{_mandir}/man5/containers-certs.d.5
go-md2man -in %{SOURCE12} -out %{buildroot}%{_mandir}/man5/containers-registries.d.5
go-md2man -in %{SOURCE14} -out %{buildroot}%{_mandir}/man5/containers.conf.5
go-md2man -in %{SOURCE15} -out %{buildroot}%{_mandir}/man5/containers-auth.json.5
install -m0644 %{SOURCE16} %{buildroot}%{_mandir}/man5/containers-registries.conf.d.5
go-md2man -in %{SOURCE18} -out %{buildroot}%{_mandir}/man5/oci-hooks.5
go-md2man -in %{SOURCE26} -out %{buildroot}%{_mandir}/man5/Containerfile.5
go-md2man -in %{SOURCE27} -out %{buildroot}%{_mandir}/man5/containerignore.5
ln -s containerignore.5 %{buildroot}%{_mandir}/man5/.containerignore.5

install -dp %{buildroot}%{_datadir}/containers
install -m0644 %{SOURCE3} %{buildroot}%{_datadir}/containers/mounts.conf
install -m0644 %{SOURCE7} %{buildroot}%{_datadir}/containers/seccomp.json
install -m0644 %{SOURCE13} %{buildroot}%{_datadir}/containers/containers.conf

%if 0%{?fedora} || 0%{?centos}
install -dp %{buildroot}%{_sysconfdir}/pki/sigstore
install -m0644 %{SOURCE29} %{buildroot}%{_sysconfdir}/pki/sigstore
install -m0644 %{SOURCE30} %{buildroot}%{_sysconfdir}/pki/sigstore
%endif

install -d -p -m 755 %{buildroot}/%{_datadir}/rhel/secrets
ln -s ../../../..%{_sysconfdir}/pki/entitlement %{buildroot}%{_datadir}/rhel/secrets/etc-pki-entitlement
ln -s ../../../..%{_sysconfdir}/rhsm %{buildroot}%{_datadir}/rhel/secrets/rhsm
ln -s ../../../..%{_sysconfdir}/yum.repos.d/redhat.repo %{buildroot}%{_datadir}/rhel/secrets/redhat.repo

%check

%posttrans
  for file in \
      policy.json \
      registries.conf \
      registries.conf.d/000-shortnames.conf \
      registries.conf.d/001-rhel-shortnames.conf \
      registries.conf.d/002-rhel-shortnames-overrides.conf \
      registries.d/default.yaml \
      registries.d/registry.redhat.io.yaml \
      registries.d/registry.access.redhat.com.yaml
  do
      file="%{_sysconfdir}/containers/${file}"
      if [ -f "${file}.rpmsave" ]; then
          mv "${file}.rpmsave" "${file}"
      fi
  done

%files
%dir %{_sysconfdir}/containers
%dir %{_sysconfdir}/containers/certs.d
%dir %{_sysconfdir}/containers/networks
%dir %{_sysconfdir}/containers/oci
%dir %{_sysconfdir}/containers/oci/hooks.d
%dir %{_sysconfdir}/containers/registries.conf.d
%dir %{_sysconfdir}/containers/registries.d
%dir %{_sysconfdir}/containers/systemd
%dir %{_prefix}/lib/containers
%dir %{_prefix}/lib/containers/storage
%dir %{_prefix}/lib/containers/storage/overlay-images
%dir %{_prefix}/lib/containers/storage/overlay-layers
%{_prefix}/lib/containers/storage/overlay-images/images.lock
%{_prefix}/lib/containers/storage/overlay-layers/layers.lock

%if 0%{?fedora} || 0%{?centos}
%{_sysconfdir}/pki/sigstore/REKOR-signing-key
%{_sysconfdir}/pki/sigstore/SIGSTORE-redhat-release3
%endif
%ghost %{_sysconfdir}/containers/storage.conf
%ghost %{_sysconfdir}/containers/containers.conf
%dir %{_sharedstatedir}/containers/sigstore
%{_mandir}/man5/Containerfile.5.gz
%{_mandir}/man5/containerignore.5.gz
%{_mandir}/man5/.containerignore.5.gz
%{_mandir}/man5/containers*.5.gz
%{_mandir}/man5/oci-hooks.5.gz
%dir %{_datadir}/containers
%dir %{_datadir}/containers/systemd
%{_datadir}/containers/storage.conf
%{_datadir}/containers/containers.conf
%{_datadir}/containers/mounts.conf
%{_datadir}/containers/seccomp.json
%{_datadir}/containers/policy.json
%{_datadir}/containers/registries.conf
%dir %{_datadir}/containers/registries.conf.d
%{_datadir}/containers/registries.conf.d/000-shortnames.conf
%if 0%{?fedora} == 0 && 0%{?centos} == 0
%{_datadir}/containers/registries.conf.d/001-rhel-shortnames.conf
%{_datadir}/containers/registries.conf.d/002-rhel-shortnames-overrides.conf
%endif
%{_datadir}/containers/registries.conf.d/00-vendor.conf
%dir %{_datadir}/containers/registries.d
%{_datadir}/containers/registries.d/default.yaml
%{_datadir}/containers/registries.d/registry.redhat.io.yaml
%{_datadir}/containers/registries.d/registry.access.redhat.com.yaml
%dir %{_datadir}/containers/containers.conf.d
%{_datadir}/containers/containers.conf.d/00-vendor.conf
%dir %{_datadir}/containers/storage.conf.d
%{_datadir}/containers/storage.conf.d/00-vendor.conf
%dir %{_datadir}/containers/storage.rootful.conf.d
%{_datadir}/containers/storage.rootful.conf.d/00-vendor-rootful.conf
%dir %{_datadir}/containers/storage.rootless.conf.d
%{_datadir}/containers/storage.rootless.conf.d/00-vendor-rootless.conf
%dir %{_datadir}/rhel
%dir %{_datadir}/rhel/secrets
%{_datadir}/rhel/secrets/*

%files extra
