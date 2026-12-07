%global min_osbuild_version 183
%global goipath         github.com/osbuild/image-builder

Version:        79.0.0

%gometa

%global common_description %{expand:
A local binary for building customized OS artifacts such as VM images and
OSTree commits. Uses osbuild under the hood.
}

Name:           image-builder
Release:        1%{?dist}
Summary:        An image building executable using osbuild
ExcludeArch:    i686

# Upstream license specification: Apache-2.0
# Others generated with:
#   $ go_vendor_license -C <UNPACKED ARCHIVE> report expression
License:        Apache-2.0 AND BSD-2-Clause AND BSD-3-Clause AND CC-BY-SA-4.0 AND ISC AND MIT AND MPL-2.0 AND Unlicense

URL:            %{gourl}
Source0:        https://github.com/osbuild/image-builder/releases/download/v%{version}/image-builder-%{version}.tar.gz


BuildRequires:  %{?go_compiler:compiler(go-compiler)}%{!?go_compiler:golang}
BuildRequires:  libvirt-devel
BuildRequires:  skopeo

# Build requirements of the `kerby/kerby` package
BuildRequires:  krb5-devel
# Build requirements of 'theproglottis/gpgme' package
BuildRequires:  gpgme-devel
BuildRequires:  libassuan-devel
# Build requirements of 'github.com/containers/storage' package
BuildRequires:  device-mapper-devel
BuildRequires:  libxcrypt-devel
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
%if 0%{?fedora}
# Build requirements of 'github.com/containers/storage' package
BuildRequires:  btrfs-progs-devel
# for _tmpfilesdir macro
BuildRequires:  systemd-rpm-macros
# DO NOT REMOVE the BUNDLE_START and BUNDLE_END markers as they are used by 'tools/rpm_spec_add_provides_bundle.sh' to generate the Provides: bundled list
# BUNDLE_START
Provides: bundled(golang(cel.dev/expr)) = 0.25.1
Provides: bundled(golang(cloud.google.com/go)) = 0.121.6
Provides: bundled(golang(cloud.google.com/go/auth)) = 0.16.5
Provides: bundled(golang(cloud.google.com/go/auth/oauth2adapt)) = 0.2.8
Provides: bundled(golang(cloud.google.com/go/compute)) = 1.45.0
Provides: bundled(golang(cloud.google.com/go/compute/metadata)) = 0.9.0
Provides: bundled(golang(cloud.google.com/go/iam)) = 1.5.2
Provides: bundled(golang(cloud.google.com/go/monitoring)) = 1.24.2
Provides: bundled(golang(cloud.google.com/go/storage)) = 1.56.1
Provides: bundled(golang(github.com/Azure/azure-sdk-for-go/sdk/azcore)) = 1.21.0
Provides: bundled(golang(github.com/Azure/azure-sdk-for-go/sdk/azidentity)) = 1.13.1
Provides: bundled(golang(github.com/Azure/azure-sdk-for-go/sdk/internal)) = 1.11.2
Provides: bundled(golang(github.com/Azure/azure-sdk-for-go/sdk/resourcemanager/compute/armcompute/v5)) = 5.7.0
Provides: bundled(golang(github.com/Azure/azure-sdk-for-go/sdk/resourcemanager/network/armnetwork/v7)) = 7.2.0
Provides: bundled(golang(github.com/Azure/azure-sdk-for-go/sdk/resourcemanager/resources/armresources)) = 1.2.0
Provides: bundled(golang(github.com/Azure/azure-sdk-for-go/sdk/resourcemanager/storage/armstorage)) = 1.8.1
Provides: bundled(golang(github.com/Azure/azure-sdk-for-go/sdk/storage/azblob)) = 1.6.4
Provides: bundled(golang(github.com/AzureAD/microsoft-authentication-library-for-go)) = 1.6.0
Provides: bundled(golang(github.com/BurntSushi/toml)) = 1.6.0
Provides: bundled(golang(github.com/GoogleCloudPlatform/opentelemetry-operations-go/detectors/gcp)) = 1.30.0
Provides: bundled(golang(github.com/GoogleCloudPlatform/opentelemetry-operations-go/exporter/metric)) = 0.53.0
Provides: bundled(golang(github.com/GoogleCloudPlatform/opentelemetry-operations-go/internal/resourcemapping)) = 0.53.0
Provides: bundled(golang(github.com/IBM/go-sdk-core/v5)) = 5.21.0
Provides: bundled(golang(github.com/IBM/ibm-cos-sdk-go)) = 1.12.3
Provides: bundled(golang(github.com/VividCortex/ewma)) = 1.2.0
Provides: bundled(golang(github.com/acarl005/stripansi)) = 5a71ef0
Provides: bundled(golang(github.com/asaskevich/govalidator)) = a9d515a
Provides: bundled(golang(github.com/aws/aws-sdk-go-v2)) = 1.42.1
Provides: bundled(golang(github.com/aws/aws-sdk-go-v2/aws/protocol/eventstream)) = 1.7.14
Provides: bundled(golang(github.com/aws/aws-sdk-go-v2/config)) = 1.32.29
Provides: bundled(golang(github.com/aws/aws-sdk-go-v2/credentials)) = 1.19.28
Provides: bundled(golang(github.com/aws/aws-sdk-go-v2/feature/ec2/imds)) = 1.18.30
Provides: bundled(golang(github.com/aws/aws-sdk-go-v2/feature/s3/transfermanager)) = 0.3.1
Provides: bundled(golang(github.com/aws/aws-sdk-go-v2/internal/configsources)) = 1.4.30
Provides: bundled(golang(github.com/aws/aws-sdk-go-v2/internal/endpoints/v2)) = 2.7.30
Provides: bundled(golang(github.com/aws/aws-sdk-go-v2/internal/v4a)) = 1.4.31
Provides: bundled(golang(github.com/aws/aws-sdk-go-v2/service/ec2)) = 1.316.0
Provides: bundled(golang(github.com/aws/aws-sdk-go-v2/service/internal/accept-encoding)) = 1.13.13
Provides: bundled(golang(github.com/aws/aws-sdk-go-v2/service/internal/checksum)) = 1.9.23
Provides: bundled(golang(github.com/aws/aws-sdk-go-v2/service/internal/presigned-url)) = 1.13.30
Provides: bundled(golang(github.com/aws/aws-sdk-go-v2/service/internal/s3shared)) = 1.19.31
Provides: bundled(golang(github.com/aws/aws-sdk-go-v2/service/s3)) = 1.105.0
Provides: bundled(golang(github.com/aws/aws-sdk-go-v2/service/signin)) = 1.4.0
Provides: bundled(golang(github.com/aws/aws-sdk-go-v2/service/sso)) = 1.32.0
Provides: bundled(golang(github.com/aws/aws-sdk-go-v2/service/ssooidc)) = 1.37.0
Provides: bundled(golang(github.com/aws/aws-sdk-go-v2/service/sts)) = 1.44.0
Provides: bundled(golang(github.com/aws/smithy-go)) = 1.27.3
Provides: bundled(golang(github.com/cespare/xxhash/v2)) = 2.3.0
Provides: bundled(golang(github.com/cheggaaa/pb/v3)) = 3.1.7
Provides: bundled(golang(github.com/cncf/xds/go)) = ee656c7
Provides: bundled(golang(github.com/containers/common)) = 0.64.2
Provides: bundled(golang(github.com/containers/image/v5)) = 5.36.2
Provides: bundled(golang(github.com/containers/libtrust)) = c1716e8
Provides: bundled(golang(github.com/containers/ocicrypt)) = 1.2.1
Provides: bundled(golang(github.com/containers/storage)) = 1.59.1
Provides: bundled(golang(github.com/coreos/go-semver)) = 0.3.1
Provides: bundled(golang(github.com/cpuguy83/go-md2man/v2)) = 2.0.6
Provides: bundled(golang(github.com/cyberphone/json-canonicalization)) = 19d51d7
Provides: bundled(golang(github.com/davecgh/go-spew)) = d8f796a
Provides: bundled(golang(github.com/distribution/reference)) = 0.6.0
Provides: bundled(golang(github.com/docker/distribution)) = 2.8.3+incompatible
Provides: bundled(golang(github.com/docker/docker)) = 28.3.2+incompatible
Provides: bundled(golang(github.com/docker/docker-credential-helpers)) = 0.9.3
Provides: bundled(golang(github.com/docker/go-connections)) = 0.5.0
Provides: bundled(golang(github.com/docker/go-units)) = 0.5.0
Provides: bundled(golang(github.com/dougm/pretty)) = add1dbc
Provides: bundled(golang(github.com/envoyproxy/go-control-plane/envoy)) = 1.36.0
Provides: bundled(golang(github.com/envoyproxy/protoc-gen-validate)) = 1.3.0
Provides: bundled(golang(github.com/fatih/color)) = 1.18.0
Provides: bundled(golang(github.com/felixge/httpsnoop)) = 1.0.4
Provides: bundled(golang(github.com/gabriel-vasile/mimetype)) = 1.4.8
Provides: bundled(golang(github.com/go-jose/go-jose/v4)) = 4.1.4
Provides: bundled(golang(github.com/go-logr/logr)) = 1.4.3
Provides: bundled(golang(github.com/go-logr/stdr)) = 1.2.2
Provides: bundled(golang(github.com/go-openapi/errors)) = 0.22.1
Provides: bundled(golang(github.com/go-openapi/strfmt)) = 0.23.0
Provides: bundled(golang(github.com/go-playground/locales)) = 0.14.1
Provides: bundled(golang(github.com/go-playground/universal-translator)) = 0.18.1
Provides: bundled(golang(github.com/go-playground/validator/v10)) = 10.26.0
Provides: bundled(golang(github.com/gobwas/glob)) = 0.2.3
Provides: bundled(golang(github.com/gocomply/scap)) = 0.1.3
Provides: bundled(golang(github.com/golang-jwt/jwt/v5)) = 5.3.0
Provides: bundled(golang(github.com/golang/protobuf)) = 1.5.4
Provides: bundled(golang(github.com/google/go-cmp)) = 0.7.0
Provides: bundled(golang(github.com/google/go-containerregistry)) = 0.20.3
Provides: bundled(golang(github.com/google/s2a-go)) = 0.1.9
Provides: bundled(golang(github.com/google/uuid)) = 1.6.0
Provides: bundled(golang(github.com/googleapis/enterprise-certificate-proxy)) = 0.3.6
Provides: bundled(golang(github.com/googleapis/gax-go/v2)) = 2.15.0
Provides: bundled(golang(github.com/gophercloud/gophercloud/v2)) = 2.10.0
Provides: bundled(golang(github.com/gorilla/mux)) = 1.8.1
Provides: bundled(golang(github.com/hashicorp/errwrap)) = 1.1.0
Provides: bundled(golang(github.com/hashicorp/go-cleanhttp)) = 0.5.2
Provides: bundled(golang(github.com/hashicorp/go-multierror)) = 1.1.1
Provides: bundled(golang(github.com/hashicorp/go-retryablehttp)) = 0.7.8
Provides: bundled(golang(github.com/hashicorp/go-version)) = 1.9.0
Provides: bundled(golang(github.com/inconshreveable/mousetrap)) = 1.1.0
Provides: bundled(golang(github.com/jmespath/go-jmespath)) = b0104c8
Provides: bundled(golang(github.com/json-iterator/go)) = 1.1.12
Provides: bundled(golang(github.com/klauspost/compress)) = 1.18.0
Provides: bundled(golang(github.com/klauspost/pgzip)) = 1.2.6
Provides: bundled(golang(github.com/kolo/xmlrpc)) = a4b6fa1
Provides: bundled(golang(github.com/kr/text)) = 0.2.0
Provides: bundled(golang(github.com/kylelemons/godebug)) = 1.1.0
Provides: bundled(golang(github.com/leodido/go-urn)) = 1.4.0
Provides: bundled(golang(github.com/letsencrypt/boulder)) = de9c061
Provides: bundled(golang(github.com/mattn/go-colorable)) = 0.1.14
Provides: bundled(golang(github.com/mattn/go-isatty)) = 0.0.22
Provides: bundled(golang(github.com/mattn/go-runewidth)) = 0.0.16
Provides: bundled(golang(github.com/mattn/go-sqlite3)) = 1.14.28
Provides: bundled(golang(github.com/miekg/pkcs11)) = 1.1.1
Provides: bundled(golang(github.com/mitchellh/mapstructure)) = 1.5.0
Provides: bundled(golang(github.com/moby/sys/capability)) = 0.4.0
Provides: bundled(golang(github.com/moby/sys/mountinfo)) = 0.7.2
Provides: bundled(golang(github.com/moby/sys/user)) = 0.4.0
Provides: bundled(golang(github.com/modern-go/concurrent)) = bacd9c7
Provides: bundled(golang(github.com/modern-go/reflect2)) = 1.0.2
Provides: bundled(golang(github.com/oklog/ulid)) = 1.3.1
Provides: bundled(golang(github.com/opencontainers/go-digest)) = 1.0.0
Provides: bundled(golang(github.com/opencontainers/image-spec)) = 1.1.1
Provides: bundled(golang(github.com/opencontainers/runtime-spec)) = 1.2.1
Provides: bundled(golang(github.com/oracle/oci-go-sdk/v54)) = 54.0.0
Provides: bundled(golang(github.com/osbuild/blueprint)) = 1.32.0
Provides: bundled(golang(github.com/pkg/browser)) = 5ac0b6a
Provides: bundled(golang(github.com/planetscale/vtprotobuf)) = 0393e58
Provides: bundled(golang(github.com/pmezard/go-difflib)) = 5d4384e
Provides: bundled(golang(github.com/proglottis/gpgme)) = 0.1.4
Provides: bundled(golang(github.com/rivo/uniseg)) = 0.4.7
Provides: bundled(golang(github.com/russross/blackfriday/v2)) = 2.1.0
Provides: bundled(golang(github.com/secure-systems-lab/go-securesystemslib)) = 0.9.0
Provides: bundled(golang(github.com/sigstore/fulcio)) = 1.6.6
Provides: bundled(golang(github.com/sigstore/protobuf-specs)) = 0.4.1
Provides: bundled(golang(github.com/sigstore/sigstore)) = 1.9.5
Provides: bundled(golang(github.com/sirupsen/logrus)) = 1.9.4
Provides: bundled(golang(github.com/smallstep/pkcs7)) = 0.1.1
Provides: bundled(golang(github.com/sony/gobreaker)) = dd874f9
Provides: bundled(golang(github.com/spf13/cobra)) = 1.10.2
Provides: bundled(golang(github.com/spf13/pflag)) = 1.0.10
Provides: bundled(golang(github.com/spiffe/go-spiffe/v2)) = 2.6.0
Provides: bundled(golang(github.com/stefanberger/go-pkcs11uri)) = 7828495
Provides: bundled(golang(github.com/stretchr/testify)) = 1.11.1
Provides: bundled(golang(github.com/supakeen/yamlplus)) = 1.1.0
Provides: bundled(golang(github.com/titanous/rocacheck)) = afe7314
Provides: bundled(golang(github.com/ubccr/kerby)) = 412be7b
Provides: bundled(golang(github.com/ulikunitz/xz)) = 0.5.15
Provides: bundled(golang(github.com/vbatts/tar-split)) = 0.12.1
Provides: bundled(golang(github.com/vbauerster/mpb/v8)) = 8.10.2
Provides: bundled(golang(github.com/vmware/govmomi)) = 0.52.0
Provides: bundled(golang(go.mongodb.org/mongo-driver)) = 1.17.2
Provides: bundled(golang(go.opentelemetry.io/auto/sdk)) = 1.2.1
Provides: bundled(golang(go.opentelemetry.io/contrib/detectors/gcp)) = 1.39.0
Provides: bundled(golang(go.opentelemetry.io/contrib/instrumentation/google.golang.org/grpc/otelgrpc)) = 0.61.0
Provides: bundled(golang(go.opentelemetry.io/contrib/instrumentation/net/http/otelhttp)) = 0.61.0
Provides: bundled(golang(go.opentelemetry.io/otel)) = 1.39.0
Provides: bundled(golang(go.opentelemetry.io/otel/metric)) = 1.39.0
Provides: bundled(golang(go.opentelemetry.io/otel/sdk)) = 1.39.0
Provides: bundled(golang(go.opentelemetry.io/otel/sdk/metric)) = 1.39.0
Provides: bundled(golang(go.opentelemetry.io/otel/trace)) = 1.39.0
Provides: bundled(golang(go.yaml.in/yaml/v2)) = 2.4.2
Provides: bundled(golang(go.yaml.in/yaml/v3)) = 3.0.4
Provides: bundled(golang(golang.org/x/crypto)) = 0.47.0
Provides: bundled(golang(golang.org/x/exp)) = 7d7fa50
Provides: bundled(golang(golang.org/x/mod)) = 0.31.0
Provides: bundled(golang(golang.org/x/net)) = 0.49.0
Provides: bundled(golang(golang.org/x/oauth2)) = 0.35.0
Provides: bundled(golang(golang.org/x/sync)) = 0.19.0
Provides: bundled(golang(golang.org/x/sys)) = 0.41.0
Provides: bundled(golang(golang.org/x/term)) = 0.40.0
Provides: bundled(golang(golang.org/x/text)) = 0.33.0
Provides: bundled(golang(golang.org/x/time)) = 0.12.0
Provides: bundled(golang(golang.org/x/tools)) = 0.40.0
Provides: bundled(golang(google.golang.org/api)) = 0.248.0
Provides: bundled(golang(google.golang.org/genproto)) = 513f239
Provides: bundled(golang(google.golang.org/genproto/googleapis/api)) = ff82c1b
Provides: bundled(golang(google.golang.org/genproto/googleapis/rpc)) = ff82c1b
Provides: bundled(golang(google.golang.org/grpc)) = 1.79.3
Provides: bundled(golang(google.golang.org/protobuf)) = 1.36.10
Provides: bundled(golang(gopkg.in/ini.v1)) = 1.67.3
Provides: bundled(golang(gopkg.in/yaml.v3)) = 3.0.1
Provides: bundled(golang(libvirt.org/go/libvirt)) = 1.12005.0
Provides: bundled(golang(sigs.k8s.io/yaml)) = 1.6.0
# BUNDLE_END
%endif

Requires:   osbuild >= %{min_osbuild_version}
Requires:   osbuild-ostree >= %{min_osbuild_version}
Requires:   osbuild-lvm2 >= %{min_osbuild_version}
Requires:   osbuild-luks2 >= %{min_osbuild_version}
Requires:   osbuild-depsolve-dnf >= %{min_osbuild_version}

%description
%{common_description}

%prep
%if 0%{?rhel}
%forgeautosetup -p1
%else
%goprep -k
%endif

%build
export GOFLAGS="-buildmode=pie"
%if 0%{?rhel}
GO_BUILD_PATH=$PWD/_build
install -m 0755 -vd $(dirname $GO_BUILD_PATH/src/%{goipath})
ln -fs $PWD $GO_BUILD_PATH/src/%{goipath}
cd $GO_BUILD_PATH/src/%{goipath}
install -m 0755 -vd _bin
export PATH=$PWD/_bin${PATH:+:$PATH}
export GOPATH=$GO_BUILD_PATH:%{gopath}
export GOFLAGS+=" -mod=vendor"
%endif

%if 0%{?fedora}
# Fedora disables Go modules by default, but we want to use them.
# Undefine the macro which disables it to use the default behavior.
%undefine gomodulesmode
%endif

# btrfs-progs-devel is not available on RHEL
%if 0%{?rhel}
GOTAGS="exclude_graphdriver_btrfs"
%endif

export LDFLAGS="${LDFLAGS} -X 'main.version=%{version}'"
%gobuild ${GOTAGS:+-tags=$GOTAGS} -o _bin/image-builder %{goipath}/cmd/image-builder

# Generate man pages
mkdir -p man/man1
_bin/image-builder doc man/man1/

%install
install -m 0755 -vd                                 %{buildroot}%{_bindir}
install -m 0755 -vp _bin/image-builder              %{buildroot}%{_bindir}/
# tmpfiles.d snippet
install -m 0755 -vd                                 %{buildroot}%{_tmpfilesdir}
install -m 0644 -vp data/tmpfiles.d/image-builder.conf %{buildroot}%{_tmpfilesdir}/image-builder.conf
install -m 0755 -vd                                 %{buildroot}%{_mandir}/man1
install -m 0644 -vp man/man1/image-builder*.1       %{buildroot}%{_mandir}/man1/
%check
export GOFLAGS="-buildmode=pie"
%if 0%{?rhel}
export GOFLAGS+=" -mod=vendor -tags=exclude_graphdriver_btrfs"
export GOPATH=$PWD/_build:%{gopath}
# cd inside GOPATH, otherwise go with GO111MODULE=off ignores vendor directory
cd $PWD/_build/src/%{goipath}
%gotest ./...
%else
%gocheck
%endif

%files
%license LICENSE
%doc README.md
%{_bindir}/image-builder
%{_tmpfilesdir}/image-builder.conf
%{_mandir}/man1/image-builder*.1*
%ghost %attr(0755, root, root) %dir /var/cache/image-builder

%changelog
* Thu Aug 20 2026 imagebuilder-bot <imagebuilder-bots+imagebuilder-bot@redhat.com> - 79.0.0-1
- New upstream release

* Mon Aug 10 2026 imagebuilder-bot <imagebuilder-bots+imagebuilder-bot@redhat.com> - 78.0.0-1
- New upstream release

* Tue Jul 28 2026 imagebuilder-bot <imagebuilder-bots+imagebuilder-bot@redhat.com> - 77.0.0-1
- New upstream release

* Wed Jul 22 2026 imagebuilder-bot <imagebuilder-bots+imagebuilder-bot@redhat.com> - 76.0.0-1
- New upstream release

* Wed Jul 15 2026 imagebuilder-bot <imagebuilder-bots+imagebuilder-bot@redhat.com> - 74.0.0-1
- New upstream release

* Fri Jun 05 2026 imagebuilder-bot <imagebuilder-bots+imagebuilder-bot@redhat.com> - 68-1
- New upstream release

* Mon May 25 2026 imagebuilder-bot <imagebuilder-bots+imagebuilder-bot@redhat.com> - 66-1
- New upstream release

* Thu Feb 19 2026 imagebuilder-bot <imagebuilder-bots+imagebuilder-bot@redhat.com> - 51-1
- New upstream release

* Tue Feb 17 2026 imagebuilder-bot <imagebuilder-bots+imagebuilder-bot@redhat.com> - 50-1
- New upstream release

* Wed Feb 04 2026 imagebuilder-bot <imagebuilder-bots+imagebuilder-bot@redhat.com> - 48-1
- New upstream release

* Wed Dec 10 2025 imagebuilder-bot <imagebuilder-bots+imagebuilder-bot@redhat.com> - 43-1
- New upstream release

* Wed Nov 12 2025 imagebuilder-bot <imagebuilder-bots+imagebuilder-bot@redhat.com> - 41-1
- New upstream release

* Wed Oct 29 2025 imagebuilder-bot <imagebuilder-bots+imagebuilder-bot@redhat.com> - 40-1
- New upstream release

* Wed Sep 24 2025 imagebuilder-bot <imagebuilder-bots+imagebuilder-bot@redhat.com> - 36-1
- New upstream release

* Fri Sep 19 2025 imagebuilder-bot <imagebuilder-bots+imagebuilder-bot@redhat.com> - 35-1
- New upstream release

* Tue Sep 16 2025 imagebuilder-bot <imagebuilder-bots+imagebuilder-bot@redhat.com> - 34-1
- New upstream release

* Thu Aug 28 2025 imagebuilder-bot <imagebuilder-bots+imagebuilder-bot@redhat.com> - 33-1
- New upstream release

* Tue Aug 19 2025 imagebuilder-bot <imagebuilder-bots+imagebuilder-bot@redhat.com> - 31-1
- New upstream release

* Mon Aug 11 2025 imagebuilder-bot <imagebuilder-bots+imagebuilder-bot@redhat.com> - 30-1
- New upstream release

* Fri Aug 01 2025 imagebuilder-bot <imagebuilder-bots+imagebuilder-bot@redhat.com> - 29-1
- New upstream release

* Thu Jul 31 2025 imagebuilder-bot <imagebuilder-bots+imagebuilder-bot@redhat.com> - 28-1
- New upstream release

* Mon Jul 28 2025 imagebuilder-bot <imagebuilder-bots+imagebuilder-bot@redhat.com> - 27-1
- New upstream release

* Mon Jul 14 2025 Packit <hello@packit.dev> - 24-1
Changes with 24
----------------
  * Always set rhsm.Facts when generating manifests (#239)
    * Author: Tomáš Hozza, Reviewers: Achilleas Koutsou, Simon de Vlieger
  * doc/01-usage.md: avoid multiple h1 in one document (#235)
    * Author: Florian Schüller, Reviewers: Michael Vogt, Simon de Vlieger
  * doc/10-faq.md: add image types documentation (#236)
    * Author: Florian Schüller, Reviewers: Michael Vogt, Simon de Vlieger
  * docs: subscription basic info (#205)
    * Author: Lukáš Zapletal, Reviewers: Brian C. Lane, Michael Vogt
  * readme: mention mount for container (#232)
    * Author: Simon de Vlieger, Reviewers: Brian C. Lane, Jelle van der Waa, Michael Vogt

— Somewhere on the Internet, 2025-07-09


* Wed Jun 25 2025 Packit <hello@packit.dev> - 23-1
Changes with 23
----------------
  * cmd/describe: ensure that all image types can be described (HMS-7044) (#231)
    * Author: Tomáš Hozza, Reviewers: Achilleas Koutsou, Simon de Vlieger

— Somewhere on the Internet, 2025-06-25


* Sun Jun 22 2025 Packit <hello@packit.dev> - 22-1
Changes with 22
----------------
  * GHA: add the common-stale-action (#225)
    * Author: Tomáš Hozza, Reviewers: Lukáš Zapletal, Simon de Vlieger
  * chore: bump `images` (#228)
    * Author: Simon de Vlieger, Reviewers: Tomáš Hozza

— Somewhere on the Internet, 2025-06-22


* Wed Jun 11 2025 Packit <hello@packit.dev> - 21-1
Changes with 21
----------------
  * image-builder: fix cross-arch uploading (#218)
    * Author: Michael Vogt, Reviewers: Achilleas Koutsou, Simon de Vlieger
  * packit: rename epel9-next (#224)
    * Author: Simon de Vlieger, Reviewers: Lukáš Zapletal

— Somewhere on the Internet, 2025-06-11


* Fri May 30 2025 Packit <hello@packit.dev> - 20-1
Changes with 20
----------------
  * deps: update (#219)
    * Author: Simon de Vlieger, Reviewers: Achilleas Koutsou

— Somewhere on the Internet, 2025-05-30


* Wed May 14 2025 Packit <hello@packit.dev> - 19-1
Changes with 19
----------------
  * refactor: use standard logger instead of logrus (#214)
    * Author: Lukáš Zapletal, Reviewers: Michael Vogt

— Somewhere on the Internet, 2025-05-14


* Wed Apr 02 2025 Packit <hello@packit.dev> - 15-1
Changes with 15
----------------
  * README: document that cross building works (#168)
    * Author: Michael Vogt, Reviewers: Simon de Vlieger
  * Revert "blueprintload: enable strict checking for toml" (#174)
    * Author: Simon de Vlieger, Reviewers: Achilleas Koutsou, Michael Vogt
  * blueprintload: enable strict checking for toml (#163)
    * Author: Michael Vogt, Reviewers: Achilleas Koutsou, Brian C. Lane
  * go.mod: update to latest version of `github.com/osbuild/blueprint` (#172)
    * Author: Michael Vogt, Reviewers: Achilleas Koutsou
  * import: `progress` from `bootc-image-builder` (#179)
    * Author: Simon de Vlieger, Reviewers: Achilleas Koutsou
  * import: `setup`, `util`, `podmanutil` from `bootc-image-builder` (#178)
    * Author: Simon de Vlieger, Reviewers: Achilleas Koutsou
  * main: Add a --version flag to show the build version (#175)
    * Author: Brian C. Lane, Reviewers: Michael Vogt, Simon de Vlieger
  * main: allow seed setting (#176)
    * Author: Simon de Vlieger, Reviewers: Achilleas Koutsou, Michael Vogt
  * main: automatically cross build when --arch <foreign> is passed (#164)
    * Author: Michael Vogt, Reviewers: Achilleas Koutsou, Simon de Vlieger
  * main: show output directory content after image build (#162)
    * Author: Michael Vogt, Reviewers: Brian C. Lane
  * main: tweak handling of --output-name to avoid adding double extensions (#161)
    * Author: Michael Vogt, Reviewers: Simon de Vlieger
  * main: tweak how ibcli determines if bootstraping is needed (#167)
    * Author: Michael Vogt, Reviewers: Achilleas Koutsou
  * many: move to use the new github.com/osbuild/blueprint module (HMS-5804) (#169)
    * Author: Michael Vogt, Reviewers: Achilleas Koutsou
  * progress: set --cache-max-size in osbuild (#182)
    * Author: Simon de Vlieger, Reviewers: Michael Vogt

— Somewhere on the Internet, 2025-04-02


* Fri Mar 14 2025 Packit <hello@packit.dev> - 14-1
Changes with 14
----------------
  * build(deps): bump github.com/cheggaaa/pb/v3 from 3.1.6 to 3.1.7 in the go-deps group (#147)
    * Author: dependabot[bot], Reviewers: Simon de Vlieger
  * doc: fix typo (#152)
    * Author: Simon de Vlieger, Reviewers: Michael Vogt
  * ibcli: add new --output-name flag and predictable default names (#158)
    * Author: Michael Vogt, Reviewers: Achilleas Koutsou, Simon de Vlieger
  * main: fix creating output dir for `--with-buildlog` (#150)
    * Author: Michael Vogt, Reviewers: Achilleas Koutsou, Simon de Vlieger
  * main: show "success" message with output dir when build finishes (#154)
    * Author: Michael Vogt, Reviewers: Simon de Vlieger
  * main: skip arch checks on`IMAGE_BUILDER_EXPERIMENTAL=bootstrap` (#155)
    * Author: Michael Vogt, Reviewers: Achilleas Koutsou
  * packit: enable epel-9 and epel-10 (#149)
    * Author: Simon de Vlieger, Reviewers: Michael Vogt, Ondřej Budai

— Somewhere on the Internet, 2025-03-14


* Wed Mar 05 2025 Packit <hello@packit.dev> - 13-1
Changes with 13
----------------
  * chore: bump deps (#146)
    * Author: Simon de Vlieger, Reviewers: Brian C. Lane
  * main: add build --with-buildlog (#106)
    * Author: Michael Vogt, Reviewers: Ondřej Budai, Simon de Vlieger
  * main: argument names (#138)
    * Author: Simon de Vlieger, Reviewers: Michael Vogt, Tomáš Hozza
  * more doc updates (#132)
    * Author: Simon de Vlieger, Reviewers: Michael Vogt
  * readme: update installation instructions (#143)
    * Author: Simon de Vlieger, Reviewers: Ondřej Budai

— Somewhere on the Internet, 2025-03-05


* Fri Feb 14 2025 Packit <hello@packit.dev> - 11-1
Changes with 11
----------------
  * describeimg: typo in describe output (#129)
    * Author: Simon de Vlieger, Reviewers: Michael Vogt
  * go.mod: update to get the latest `progress` fixes from `bib` (#127)
    * Author: Michael Vogt, Reviewers: Simon de Vlieger
  * main: add `-v,--verbose` switch that enables verbose build logging (#126)
    * Author: Michael Vogt, Reviewers: Ondřej Budai
  * main: add add `--force-repo` flag (#134)
    * Author: Michael Vogt, Reviewers: Simon de Vlieger, Tomáš Hozza
  * main: add new `--extra-repo` flag (#113)
    * Author: Michael Vogt, Reviewers: Achilleas Koutsou, Tomáš Hozza
  * main: add new upload command (#119)
    * Author: Michael Vogt, Reviewers: Tomáš Hozza
  * main: update for new reporegistry.New() api (c.f. pr#1179) (#128)
    * Author: Michael Vogt, Reviewers: Achilleas Koutsou

— Somewhere on the Internet, 2025-02-14


* Wed Feb 05 2025 Packit <hello@packit.dev> - 10-1
Changes with 10
----------------
  * main: fix auto-detected distro that is non-visible, tweak order (#124)
    * Author: Michael Vogt, Reviewers: Ondřej Budai
  * main: reset the terminal properly on SIGINT (#125)
    * Author: Michael Vogt, Reviewers: Ondřej Budai

— Somewhere on the Internet, 2025-02-05


* Mon Feb 03 2025 Packit <hello@packit.dev> - 9-1
Changes with 9
----------------
  * ci/packit: set downstream name (#116)
    * Author: Simon de Vlieger, Reviewers: Ondřej Budai
  * specfile: build requires `libxcrypt-compat` (#117)
    * Author: Simon de Vlieger, Reviewers: Ondřej Budai

— Somewhere on the Internet, 2025-02-03


* Sat Feb 01 2025 Björn Esser <besser82@fedoraproject.org> - 7-2
- Add explicit BR: libxcrypt-devel

# the changelog is distribution-specific, therefore there's just one entry
# to make rpmlint happy.

* Fri Jan 24 2025 Image Builder team <osbuilders@redhat.com> - 0-1
- On this day, this project was born and the RPM created.
