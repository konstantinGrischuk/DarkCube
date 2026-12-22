%define compile_frontend 0

%if 0%{?rhel}
%define enable_fips_mode 1
%else
%define enable_fips_mode 0
%endif

%global grafana_arches %{go_arches}

%global gomodulesmode GO111MODULE=auto
%global _gotestflags_save %{?gotestflags}
%global gotestflags %{?_gotestflags_save} -tags=integration

%global selinux_variants mls targeted

Name:             grafana
Version:          12.4.3
Release:          2%{?dist}
Summary:          Metrics dashboard and graph editor
License:          AGPL-3.0-only
URL:              https://grafana.org

Source0:          https://github.com/grafana/grafana/archive/v%{version}/%{name}-%{version}.tar.gz

Source1:          grafana-vendor-%{version}-2.tar.xz

%if %{compile_frontend} == 0
Source2:          grafana-webpack-%{version}-2.tar.gz
%endif

Source3:          grafana.sysusers

Source4:          create_bundles.sh

Source5:          build_frontend.sh

Source6:          list_bundled_nodejs_packages.py

Source7:          create_bundles_in_container.sh

Source8:          grafana.te
Source9:          grafana.fc
Source10:         grafana.if

Patch1:           0001-update-grafana-cli-script-with-distro-specific-paths.patch
Patch2:           0002-add-manpages.patch
Patch3:           0003-update-default-configuration.patch
Patch4:           0004-remove-unused-frontend-crypto.patch
Patch5:           0005-skip-marketplace-plugin-install-test.patch
Patch6:           0006-redact-weak-ciphers.patch
Patch7:           0007-update-wrappers-and-systemd-with-distro-paths.patch
Patch8:           0008-fix-plugin-details-for-versions-not-in-GCOM-registry.patch
Patch9:           0009-suppress-signature-warning-for-pcp-plugin.patch
Patch10:          0010-update-golang-x-net-to-v0.56.0.patch

Patch1001:        1001-vendor-patch-removed-backend-crypto.patch
Patch1002:        1002-vendor-use-pbkdf2-from-OpenSSL.patch
Patch1003:        1003-vendor-skip-goldenfiles-tests.patch
Patch1004:        1004-vendor-fix-idna-unicode-version-gate.patch

%if 0%{?fedora} >= 45 || 0%{?rhel} >= 10
ExcludeArch: %{ix86}
%endif

ExclusiveArch:    %{grafana_arches}

BuildRequires:    systemd
BuildRequires:    systemd-rpm-macros
BuildRequires:    golang >= 1.17
BuildRequires:    go-srpm-macros
BuildRequires:    go-rpm-macros

%if %{compile_frontend}
BuildRequires:    nodejs >= 1:16
BuildRequires:    yarnpkg
%endif

%if %{enable_fips_mode}
BuildRequires:    openssl-devel
%endif

%global           GRAFANA_USER %{name}
%global           GRAFANA_GROUP %{name}

%{?systemd_requires}
Requires(pre):    shadow-utils

BuildRequires:    shared-mime-info
Requires:         shared-mime-info

%if 0%{?fedora} >= 35 || 0%{?rhel} >= 8
Requires: (grafana-selinux = %{version}-%{release} if selinux-policy-any)
%else
Requires: grafana-selinux = %{version}-%{release}
%endif

%if 0%{?fedora} || 0%{?rhel} > 7
Recommends: grafana-pcp
%endif

Obsoletes:        grafana-cloudwatch < 7.3.6-1
Obsoletes:        grafana-elasticsearch < 7.3.6-1
Obsoletes:        grafana-azure-monitor < 7.3.6-1
Obsoletes:        grafana-graphite < 7.3.6-1
Obsoletes:        grafana-influxdb < 7.3.6-1
Obsoletes:        grafana-loki < 7.3.6-1
Obsoletes:        grafana-mssql < 7.3.6-1
Obsoletes:        grafana-mysql < 7.3.6-1
Obsoletes:        grafana-opentsdb < 7.3.6-1
Obsoletes:        grafana-postgres < 7.3.6-1
Obsoletes:        grafana-prometheus < 7.3.6-1
Obsoletes:        grafana-stackdriver < 7.3.6-1
Provides:         grafana-cloudwatch = 7.3.6-1
Provides:         grafana-elasticsearch = 7.3.6-1
Provides:         grafana-azure-monitor = 7.3.6-1
Provides:         grafana-graphite = 7.3.6-1
Provides:         grafana-influxdb = 7.3.6-1
Provides:         grafana-loki = 7.3.6-1
Provides:         grafana-mssql = 7.3.6-1
Provides:         grafana-mysql = 7.3.6-1
Provides:         grafana-opentsdb = 7.3.6-1
Provides:         grafana-postgres = 7.3.6-1
Provides:         grafana-prometheus = 7.3.6-1
Provides:         grafana-stackdriver = 7.3.6-1

Provides: bundled(golang(buf.build/gen/go/parca-dev/parca/connectrpc/go)) = 1.18.1-20250703125925.3f0fcf4bff96.1
Provides: bundled(golang(buf.build/gen/go/parca-dev/parca/protocolbuffers/go)) = 1.36.2-20250703125925.3f0fcf4bff96.1
Provides: bundled(golang(cloud.google.com/go/kms)) = 1.22.0
Provides: bundled(golang(cloud.google.com/go/storage)) = 1.55.0
Provides: bundled(golang(connectrpc.com/connect)) = 1.19.1
Provides: bundled(golang(cuelang.org/go)) = 0.11.1
Provides: bundled(golang(dario.cat/mergo)) = 1.0.2
Provides: bundled(golang(filippo.io/age)) = 1.2.1
Provides: bundled(golang(github.com/1NCE-GmbH/grpc-go-pool)) = 0.0.0-20231117122434.2a5bb974daa2
Provides: bundled(golang(github.com/Azure/azure-sdk-for-go)) = 68.0.0+incompatible
Provides: bundled(golang(github.com/Azure/azure-sdk-for-go/sdk/azcore)) = 1.19.1
Provides: bundled(golang(github.com/Azure/azure-sdk-for-go/sdk/azidentity)) = 1.12.0
Provides: bundled(golang(github.com/Azure/azure-sdk-for-go/sdk/keyvault/azkeys)) = 0.10.0
Provides: bundled(golang(github.com/Azure/azure-storage-blob-go)) = 0.15.0
Provides: bundled(golang(github.com/Azure/go-autorest/autorest)) = 0.11.29
Provides: bundled(golang(github.com/Azure/go-autorest/autorest/adal)) = 0.9.24
Provides: bundled(golang(github.com/Bose/minisentinel)) = 0.0.0-20200130220412.917c5a9223bb
Provides: bundled(golang(github.com/BurntSushi/toml)) = 1.5.0
Provides: bundled(golang(github.com/DATA-DOG/go-sqlmock)) = 1.5.2
Provides: bundled(golang(github.com/Masterminds/semver)) = 1.5.0
Provides: bundled(golang(github.com/Masterminds/semver/v3)) = 3.4.0
Provides: bundled(golang(github.com/Masterminds/sprig/v3)) = 3.3.0
Provides: bundled(golang(github.com/VividCortex/mysqlerr)) = 0.0.0-20170204212430.6c6b55f8796f
Provides: bundled(golang(github.com/alicebob/miniredis/v2)) = 2.34.0
Provides: bundled(golang(github.com/andybalholm/brotli)) = 1.2.0
Provides: bundled(golang(github.com/apache/arrow-go/v18)) = 18.5.1
Provides: bundled(golang(github.com/armon/go-radix)) = 1.0.0
Provides: bundled(golang(github.com/aws/aws-sdk-go)) = 1.55.7
Provides: bundled(golang(github.com/aws/aws-sdk-go-v2)) = 1.41.1
Provides: bundled(golang(github.com/aws/aws-sdk-go-v2/credentials)) = 1.19.7
Provides: bundled(golang(github.com/aws/aws-sdk-go-v2/service/cloudwatch)) = 1.45.3
Provides: bundled(golang(github.com/aws/aws-sdk-go-v2/service/cloudwatchlogs)) = 1.51.0
Provides: bundled(golang(github.com/aws/aws-sdk-go-v2/service/ec2)) = 1.225.2
Provides: bundled(golang(github.com/aws/aws-sdk-go-v2/service/oam)) = 1.18.3
Provides: bundled(golang(github.com/aws/aws-sdk-go-v2/service/resourcegroupstaggingapi)) = 1.26.6
Provides: bundled(golang(github.com/aws/aws-sdk-go-v2/service/secretsmanager)) = 1.40.1
Provides: bundled(golang(github.com/aws/aws-sdk-go-v2/service/sts)) = 1.41.6
Provides: bundled(golang(github.com/aws/smithy-go)) = 1.24.0
Provides: bundled(golang(github.com/beevik/etree)) = 1.6.0
Provides: bundled(golang(github.com/benbjohnson/clock)) = 1.3.5
Provides: bundled(golang(github.com/blang/semver/v4)) = 4.0.0
Provides: bundled(golang(github.com/blevesearch/bleve/v2)) = 2.5.7
Provides: bundled(golang(github.com/blevesearch/bleve_index_api)) = 1.3.0
Provides: bundled(golang(github.com/bradfitz/gomemcache)) = 0.0.0-20250403215159.8d39553ac7cf
Provides: bundled(golang(github.com/bwmarrin/snowflake)) = 0.3.0
Provides: bundled(golang(github.com/centrifugal/centrifuge)) = 0.38.0
Provides: bundled(golang(github.com/crewjam/saml)) = 0.4.14
Provides: bundled(golang(github.com/dgraph-io/badger/v4)) = 4.7.0
Provides: bundled(golang(github.com/dlmiddlecote/sqlstats)) = 1.0.2
Provides: bundled(golang(github.com/docker/go-connections)) = 0.6.0
Provides: bundled(golang(github.com/dolthub/go-mysql-server)) = 0.19.1-0.20250410182021.5632d67cd46e
Provides: bundled(golang(github.com/dolthub/vitess)) = 0.0.0-20260225173707.20566e4abe9e
Provides: bundled(golang(github.com/dustin/go-humanize)) = 1.0.1
Provides: bundled(golang(github.com/emicklei/go-restful/v3)) = 3.13.0
Provides: bundled(golang(github.com/fatih/color)) = 1.18.0
Provides: bundled(golang(github.com/fullstorydev/grpchan)) = 1.1.1
Provides: bundled(golang(github.com/gchaincl/sqlhooks)) = 1.3.0
Provides: bundled(golang(github.com/getkin/kin-openapi)) = 0.133.0
Provides: bundled(golang(github.com/go-jose/go-jose/v4)) = 4.1.3
Provides: bundled(golang(github.com/go-kit/log)) = 0.2.1
Provides: bundled(golang(github.com/go-ldap/ldap/v3)) = 3.4.4
Provides: bundled(golang(github.com/go-logfmt/logfmt)) = 0.6.1
Provides: bundled(golang(github.com/go-openapi/loads)) = 0.23.2
Provides: bundled(golang(github.com/go-openapi/runtime)) = 0.28.0
Provides: bundled(golang(github.com/go-openapi/strfmt)) = 0.25.0
Provides: bundled(golang(github.com/go-redis/redis/v8)) = 8.11.5
Provides: bundled(golang(github.com/go-sourcemap/sourcemap)) = 2.1.4+incompatible
Provides: bundled(golang(github.com/go-sql-driver/mysql)) = 1.9.3
Provides: bundled(golang(github.com/go-stack/stack)) = 1.8.1
Provides: bundled(golang(github.com/gobwas/glob)) = 0.2.3
Provides: bundled(golang(github.com/gogo/protobuf)) = 1.3.2
Provides: bundled(golang(github.com/golang-jwt/jwt/v4)) = 4.5.2
Provides: bundled(golang(github.com/golang-migrate/migrate/v4)) = 4.7.0
Provides: bundled(golang(github.com/golang/mock)) = 1.7.0-rc.1
Provides: bundled(golang(github.com/golang/protobuf)) = 1.5.4
Provides: bundled(golang(github.com/golang/snappy)) = 1.0.0
Provides: bundled(golang(github.com/google/go-cmp)) = 0.7.0
Provides: bundled(golang(github.com/google/go-github/v82)) = 82.0.0
Provides: bundled(golang(github.com/google/go-querystring)) = 1.2.0
Provides: bundled(golang(github.com/google/uuid)) = 1.6.0
Provides: bundled(golang(github.com/google/wire)) = 0.7.0
Provides: bundled(golang(github.com/googleapis/gax-go/v2)) = 2.15.0
Provides: bundled(golang(github.com/gorilla/mux)) = 1.8.1
Provides: bundled(golang(github.com/gorilla/websocket)) = 1.5.4-0.20250319132907.e064f32e3674
Provides: bundled(golang(github.com/grafana/alerting)) = 0.0.0-20260206150146.b5f69c55f91a
Provides: bundled(golang(github.com/grafana/authlib)) = 0.0.0-20260203153107.16a114a99f67
Provides: bundled(golang(github.com/grafana/authlib/types)) = 0.0.0-20260203131350.b83e80394acc
Provides: bundled(golang(github.com/grafana/dataplane/examples)) = 0.0.1
Provides: bundled(golang(github.com/grafana/dataplane/sdata)) = 0.0.9
Provides: bundled(golang(github.com/grafana/dskit)) = 0.0.0-20260108123158.1a1acfb6ef2e
Provides: bundled(golang(github.com/grafana/e2e)) = 0.1.1
Provides: bundled(golang(github.com/grafana/gofpdf)) = 0.0.0-20250307124105.3b9c5d35577f
Provides: bundled(golang(github.com/grafana/gomemcache)) = 0.0.0-20251127154401.74f93547077b
Provides: bundled(golang(github.com/grafana/grafana-api-golang-client)) = 0.27.0
Provides: bundled(golang(github.com/grafana/grafana-app-sdk)) = 0.50.2
Provides: bundled(golang(github.com/grafana/grafana-app-sdk/logging)) = 0.50.2
Provides: bundled(golang(github.com/grafana/grafana-aws-sdk)) = 1.4.3
Provides: bundled(golang(github.com/grafana/grafana-azure-sdk-go/v2)) = 2.3.1
Provides: bundled(golang(github.com/grafana/grafana-cloud-migration-snapshot)) = 1.9.0
Provides: bundled(golang(github.com/grafana/grafana-google-sdk-go)) = 0.4.2
Provides: bundled(golang(github.com/grafana/grafana-openapi-client-go)) = 0.0.0-20231213163343.bd475d63fb79
Provides: bundled(golang(github.com/grafana/grafana-plugin-sdk-go)) = 0.287.0
Provides: bundled(golang(github.com/grafana/loki/pkg/push)) = 0.0.0-20250823105456.332df2b20000
Provides: bundled(golang(github.com/grafana/loki/v3)) = 3.2.1
Provides: bundled(golang(github.com/grafana/nanogit)) = 0.3.0
Provides: bundled(golang(github.com/grafana/otel-profiling-go)) = 0.5.1
Provides: bundled(golang(github.com/grafana/pyroscope-go/godeltaprof)) = 0.1.9
Provides: bundled(golang(github.com/grafana/pyroscope/api)) = 1.2.1-0.20251118081820.ace37f973a0f
Provides: bundled(golang(github.com/grafana/tempo)) = 1.5.1-0.20250529124718.87c2dc380cec
Provides: bundled(golang(github.com/grpc-ecosystem/go-grpc-middleware)) = 1.4.0
Provides: bundled(golang(github.com/grpc-ecosystem/go-grpc-middleware/providers/prometheus)) = 1.1.0
Provides: bundled(golang(github.com/grpc-ecosystem/go-grpc-middleware/v2)) = 2.3.3
Provides: bundled(golang(github.com/grpc-ecosystem/grpc-gateway/v2)) = 2.27.7
Provides: bundled(golang(github.com/hashicorp/go-hclog)) = 1.6.3
Provides: bundled(golang(github.com/hashicorp/go-multierror)) = 1.1.1
Provides: bundled(golang(github.com/hashicorp/go-plugin)) = 1.7.0
Provides: bundled(golang(github.com/hashicorp/go-version)) = 1.7.0
Provides: bundled(golang(github.com/hashicorp/golang-lru/v2)) = 2.0.7
Provides: bundled(golang(github.com/hashicorp/hcl/v2)) = 2.24.0
Provides: bundled(golang(github.com/huandu/xstrings)) = 1.5.0
Provides: bundled(golang(github.com/influxdata/influxdb-client-go/v2)) = 2.13.0
Provides: bundled(golang(github.com/influxdata/influxql)) = 1.4.0
Provides: bundled(golang(github.com/influxdata/line-protocol)) = 0.0.0-20210922203350.b1ad95c89adf
Provides: bundled(golang(github.com/jackc/pgx/v5)) = 5.8.0
Provides: bundled(golang(github.com/jmespath-community/go-jmespath)) = 1.1.1
Provides: bundled(golang(github.com/jmespath/go-jmespath)) = 0.4.0
Provides: bundled(golang(github.com/jmoiron/sqlx)) = 1.4.0
Provides: bundled(golang(github.com/json-iterator/go)) = 1.1.12
Provides: bundled(golang(github.com/lib/pq)) = 1.10.9
Provides: bundled(golang(github.com/m3db/prometheus_remote_client_golang)) = 0.4.4
Provides: bundled(golang(github.com/madflojo/testcerts)) = 1.4.0
Provides: bundled(golang(github.com/mattn/go-isatty)) = 0.0.20
Provides: bundled(golang(github.com/mattn/go-sqlite3)) = 1.14.32
Provides: bundled(golang(github.com/matttproud/golang_protobuf_extensions)) = 1.0.4
Provides: bundled(golang(github.com/microsoft/go-mssqldb)) = 1.9.2
Provides: bundled(golang(github.com/migueleliasweb/go-github-mock)) = 1.5.0
Provides: bundled(golang(github.com/mitchellh/mapstructure)) = 1.5.1-0.20231216201459.8508981c8b6c
Provides: bundled(golang(github.com/mocktools/go-smtp-mock/v2)) = 2.5.1
Provides: bundled(golang(github.com/modern-go/reflect2)) = 1.0.3-0.20250322232337.35a7c28c31ee
Provides: bundled(golang(github.com/mwitkow/go-conntrack)) = 0.0.0-20190716064945.2f068394615f
Provides: bundled(golang(github.com/olekukonko/tablewriter)) = 0.0.5
Provides: bundled(golang(github.com/open-feature/go-sdk)) = 1.17.0
Provides: bundled(golang(github.com/open-feature/go-sdk-contrib/providers/go-feature-flag)) = 0.2.6
Provides: bundled(golang(github.com/open-feature/go-sdk-contrib/providers/ofrep)) = 0.1.7
Provides: bundled(golang(github.com/openfga/api/proto)) = 0.0.0-20260122164422.25e22cb1875b
Provides: bundled(golang(github.com/openfga/language/pkg/go)) = 0.2.0-beta.2.0.20251027165255.0f8f255e5f6c
Provides: bundled(golang(github.com/openfga/openfga)) = 1.11.3
Provides: bundled(golang(github.com/opentracing-contrib/go-grpc)) = 0.1.2
Provides: bundled(golang(github.com/opentracing/opentracing-go)) = 1.2.0
Provides: bundled(golang(github.com/openzipkin/zipkin-go)) = 0.4.3
Provides: bundled(golang(github.com/patrickmn/go-cache)) = 2.1.0+incompatible
Provides: bundled(golang(github.com/phpdave11/gofpdi)) = 1.0.14
Provides: bundled(golang(github.com/pressly/goose/v3)) = 3.26.0
Provides: bundled(golang(github.com/prometheus/alertmanager)) = 0.28.2
Provides: bundled(golang(github.com/prometheus/client_golang)) = 1.23.2
Provides: bundled(golang(github.com/prometheus/client_model)) = 0.6.2
Provides: bundled(golang(github.com/prometheus/common)) = 0.67.5
Provides: bundled(golang(github.com/prometheus/prometheus)) = 0.303.1
Provides: bundled(golang(github.com/prometheus/sigv4)) = 0.1.2
Provides: bundled(golang(github.com/puzpuzpuz/xsync/v4)) = 4.2.0
Provides: bundled(golang(github.com/redis/go-redis/v9)) = 9.14.0
Provides: bundled(golang(github.com/robfig/cron/v3)) = 3.0.1
Provides: bundled(golang(github.com/rs/cors)) = 1.11.1
Provides: bundled(golang(github.com/russellhaering/goxmldsig)) = 1.6.0
Provides: bundled(golang(github.com/shopspring/decimal)) = 1.4.0
Provides: bundled(golang(github.com/spf13/cobra)) = 1.10.2
Provides: bundled(golang(github.com/spf13/pflag)) = 1.0.10
Provides: bundled(golang(github.com/spyzhov/ajson)) = 0.9.6
Provides: bundled(golang(github.com/stretchr/testify)) = 1.11.1
Provides: bundled(golang(github.com/testcontainers/testcontainers-go)) = 0.36.0
Provides: bundled(golang(github.com/thomaspoignant/go-feature-flag)) = 1.42.0
Provides: bundled(golang(github.com/tjhop/slog-gokit)) = 0.1.5
Provides: bundled(golang(github.com/ua-parser/uap-go)) = 0.0.0-20250213224047.9c035f085b90
Provides: bundled(golang(github.com/urfave/cli)) = 1.22.17
Provides: bundled(golang(github.com/urfave/cli/v2)) = 2.27.7
Provides: bundled(golang(github.com/urfave/cli/v3)) = 3.5.0
Provides: bundled(golang(github.com/wk8/go-ordered-map)) = 1.0.0
Provides: bundled(golang(github.com/xlab/treeprint)) = 1.2.0
Provides: bundled(golang(github.com/youmark/pkcs8)) = 0.0.0-20240726163527.a2c0da244d78
Provides: bundled(golang(github.com/yudai/gojsondiff)) = 1.0.0
Provides: bundled(golang(go.etcd.io/bbolt)) = 1.4.3
Provides: bundled(golang(go.opentelemetry.io/collector/pdata)) = 1.44.0
Provides: bundled(golang(go.opentelemetry.io/contrib/instrumentation/google.golang.org/grpc/otelgrpc)) = 0.64.0
Provides: bundled(golang(go.opentelemetry.io/contrib/instrumentation/net/http/httptrace/otelhttptrace)) = 0.64.0
Provides: bundled(golang(go.opentelemetry.io/contrib/instrumentation/net/http/otelhttp)) = 0.64.0
Provides: bundled(golang(go.opentelemetry.io/contrib/propagators/jaeger)) = 1.39.0
Provides: bundled(golang(go.opentelemetry.io/contrib/samplers/jaegerremote)) = 0.33.0
Provides: bundled(golang(go.opentelemetry.io/otel)) = 1.39.0
Provides: bundled(golang(go.opentelemetry.io/otel/exporters/jaeger)) = 1.17.0
Provides: bundled(golang(go.opentelemetry.io/otel/exporters/otlp/otlplog/otlploggrpc)) = 0.15.0
Provides: bundled(golang(go.opentelemetry.io/otel/exporters/otlp/otlptrace)) = 1.39.0
Provides: bundled(golang(go.opentelemetry.io/otel/exporters/otlp/otlptrace/otlptracegrpc)) = 1.39.0
Provides: bundled(golang(go.opentelemetry.io/otel/log)) = 0.15.0
Provides: bundled(golang(go.opentelemetry.io/otel/sdk)) = 1.39.0
Provides: bundled(golang(go.opentelemetry.io/otel/sdk/log)) = 0.15.0
Provides: bundled(golang(go.opentelemetry.io/otel/trace)) = 1.39.0
Provides: bundled(golang(go.opentelemetry.io/proto/otlp)) = 1.9.0
Provides: bundled(golang(go.uber.org/atomic)) = 1.11.0
Provides: bundled(golang(go.uber.org/goleak)) = 1.3.0
Provides: bundled(golang(go.uber.org/mock)) = 0.6.0
Provides: bundled(golang(go.uber.org/multierr)) = 1.11.0
Provides: bundled(golang(go.uber.org/zap)) = 1.27.1
Provides: bundled(golang(go.yaml.in/yaml/v3)) = 3.0.4
Provides: bundled(golang(gocloud.dev)) = 0.43.0
Provides: bundled(golang(gocloud.dev/secrets/hashivault)) = 0.43.0
Provides: bundled(golang(golang.org/x/crypto)) = 0.53.0
Provides: bundled(golang(golang.org/x/exp)) = 0.0.0-20260112195511.716be5621a96
Provides: bundled(golang(golang.org/x/mod)) = 0.36.0
Provides: bundled(golang(golang.org/x/net)) = 0.56.0
Provides: bundled(golang(golang.org/x/oauth2)) = 0.34.0
Provides: bundled(golang(golang.org/x/sync)) = 0.21.0
Provides: bundled(golang(golang.org/x/text)) = 0.38.0
Provides: bundled(golang(golang.org/x/time)) = 0.14.0
Provides: bundled(golang(golang.org/x/tools)) = 0.45.0
Provides: bundled(golang(gonum.org/v1/gonum)) = 0.17.0
Provides: bundled(golang(google.golang.org/api)) = 0.242.0
Provides: bundled(golang(google.golang.org/grpc)) = 1.79.3
Provides: bundled(golang(google.golang.org/protobuf)) = 1.36.11
Provides: bundled(golang(gopkg.in/ini.v1)) = 1.67.0
Provides: bundled(golang(gopkg.in/mail.v2)) = 2.3.1
Provides: bundled(golang(k8s.io/api)) = 0.35.0
Provides: bundled(golang(k8s.io/apiextensions-apiserver)) = 0.35.0
Provides: bundled(golang(k8s.io/apimachinery)) = 0.35.0
Provides: bundled(golang(k8s.io/apiserver)) = 0.35.0
Provides: bundled(golang(k8s.io/client-go)) = 0.35.0
Provides: bundled(golang(k8s.io/component-base)) = 0.35.0
Provides: bundled(golang(k8s.io/klog/v2)) = 2.130.1
Provides: bundled(golang(k8s.io/kube-aggregator)) = 0.35.0
Provides: bundled(golang(k8s.io/kube-openapi)) = 0.0.0-20260127142750.a19766b6e2d4
Provides: bundled(golang(k8s.io/utils)) = 0.0.0-20251002143259.bc988d571ff4
Provides: bundled(golang(modernc.org/sqlite)) = 1.44.3
Provides: bundled(golang(pgregory.net/rapid)) = 1.2.0
Provides: bundled(golang(sigs.k8s.io/randfill)) = 1.0.0
Provides: bundled(golang(sigs.k8s.io/structured-merge-diff/v6)) = 6.3.1
Provides: bundled(golang(xorm.io/builder)) = 0.3.13
Provides: bundled(golang(github.com/grafana/grafana/apps/example)) = 0.0.0-20260119093047.426e55f358f5
Provides: bundled(golang(github.com/grafana/grafana/apps/quotas)) = 0.0.0-20251209183543.1013d74f13f2
Provides: bundled(golang(github.com/grafana/grafana/apps/scope)) = 0.0.0
Provides: bundled(golang(github.com/grafana/grafana/pkg/aggregator)) = 0.0.0
Provides: bundled(golang(github.com/grafana/grafana/pkg/apimachinery)) = 0.0.0
Provides: bundled(golang(github.com/grafana/grafana/pkg/apiserver)) = 0.0.0
Provides: bundled(golang(github.com/grafana/grafana/pkg/plugins)) = 0.0.0
Provides: bundled(golang(github.com/grafana/grafana/pkg/promlib)) = 0.0.8
Provides: bundled(golang(github.com/grafana/grafana/pkg/semconv)) = 0.0.0
Provides: bundled(golang(github.com/grafana/grafana/pkg/storage/unified/resource/kv)) = 0.0.0
Provides: bundled(golang(github.com/cenkalti/backoff/v4)) = 4.3.0
Provides: bundled(golang(github.com/grafana/grafana/apps/advisor)) = 0.0.0
Provides: bundled(golang(github.com/grafana/grafana/apps/alerting/alertenrichment)) = 0.0.0-00010101000000.000000000000
Provides: bundled(golang(github.com/grafana/grafana/apps/alerting/historian)) = 0.0.0
Provides: bundled(golang(github.com/grafana/grafana/apps/alerting/notifications)) = 0.0.0
Provides: bundled(golang(github.com/grafana/grafana/apps/alerting/rules)) = 0.0.0
Provides: bundled(golang(github.com/grafana/grafana/apps/annotation)) = 0.0.0
Provides: bundled(golang(github.com/grafana/grafana/apps/collections)) = 0.0.0
Provides: bundled(golang(github.com/grafana/grafana/apps/correlations)) = 0.0.0
Provides: bundled(golang(github.com/grafana/grafana/apps/dashboard)) = 0.0.0
Provides: bundled(golang(github.com/grafana/grafana/apps/dashvalidator)) = 0.0.0-20260127080522.461c3f3f9fb6
Provides: bundled(golang(github.com/grafana/grafana/apps/folder)) = 0.0.0
Provides: bundled(golang(github.com/grafana/grafana/apps/iam)) = 0.0.0-00010101000000.000000000000
Provides: bundled(golang(github.com/grafana/grafana/apps/live)) = 0.0.0
Provides: bundled(golang(github.com/grafana/grafana/apps/logsdrilldown)) = 0.0.0
Provides: bundled(golang(github.com/grafana/grafana/apps/playlist)) = 0.0.0
Provides: bundled(golang(github.com/grafana/grafana/apps/plugins)) = 0.0.0
Provides: bundled(golang(github.com/grafana/grafana/apps/preferences)) = 0.0.0
Provides: bundled(golang(github.com/grafana/grafana/apps/provisioning)) = 0.0.0
Provides: bundled(golang(github.com/grafana/grafana/apps/secret)) = 0.0.0
Provides: bundled(golang(github.com/grafana/grafana/apps/shorturl)) = 0.0.0
Provides: bundled(golang(github.com/RoaringBitmap/real-roaring-datasets)) = 0.0.0-20190726190000.eb7c87156f76
Provides: bundled(golang(github.com/grafana/gomemcache)) = 0.0.0-20250828162811.a96f6acee2fe
Provides: bundled(golang(github.com/mattn/go-sqlite3)) = 2.0.3+incompatible
Provides: bundled(golang(github.com/prometheus/prometheus)) = 1.8.2-0.20221021121301.51a44e6657c3
Provides: bundled(golang(github.com/testcontainers/testcontainers-go)) = 0.38.0
Provides: bundled(golang(k8s.io/client-go)) = 12.0.0+incompatible
Provides: bundled(npm(@arethetypeswrong/cli)) = 0.18.2
Provides: bundled(npm(@babel/core)) = 7.28.0
Provides: bundled(npm(@babel/preset-env)) = 7.28.0
Provides: bundled(npm(@babel/preset-react)) = 7.27.1
Provides: bundled(npm(@babel/runtime)) = 7.28.2
Provides: bundled(npm(@braintree/sanitize-url)) = 7.0.1
Provides: bundled(npm(@bsull/augurs)) = 0.10.1
Provides: bundled(npm(@crowdin/crowdin-api-client)) = 1.46.0
Provides: bundled(npm(@cypress/webpack-preprocessor)) = 6.0.4
Provides: bundled(npm(@emotion/css)) = 11.11.2
Provides: bundled(npm(@emotion/eslint-plugin)) = 11.12.0
Provides: bundled(npm(@emotion/react)) = 11.14.0
Provides: bundled(npm(@emotion/serialize)) = 1.3.3
Provides: bundled(npm(@faker-js/faker)) = 9.9.0
Provides: bundled(npm(@fingerprintjs/fingerprintjs)) = 3.4.2
Provides: bundled(npm(@floating-ui/react)) = 0.26.28
Provides: bundled(npm(@formatjs/intl-durationformat)) = 0.7.6
Provides: bundled(npm(@glideapps/glide-data-grid)) = 6.0.3
Provides: bundled(npm(@grafana/assistant)) = 0.1.13
Provides: bundled(npm(@grafana/aws-sdk)) = 0.8.3
Provides: bundled(npm(@grafana/azure-sdk)) = 0.0.8
Provides: bundled(npm(@grafana/eslint-config)) = 8.2.0
Provides: bundled(npm(@grafana/faro-core)) = 1.19.0
Provides: bundled(npm(@grafana/faro-instrumentation-replay)) = 2.2.3
Provides: bundled(npm(@grafana/faro-web-sdk)) = 1.19.0
Provides: bundled(npm(@grafana/faro-web-tracing)) = 2.2.3
Provides: bundled(npm(@grafana/google-sdk)) = 0.3.5
Provides: bundled(npm(@grafana/lezer-logql)) = 0.2.9
Provides: bundled(npm(@grafana/lezer-traceql)) = 0.0.25
Provides: bundled(npm(@grafana/llm)) = 1.0.3
Provides: bundled(npm(@grafana/monaco-logql)) = 0.0.8
Provides: bundled(npm(@grafana/plugin-e2e)) = 3.2.0
Provides: bundled(npm(@grafana/plugin-ui)) = 0.11.1
Provides: bundled(npm(@grafana/scenes)) = 6.38.0
Provides: bundled(npm(@grafana/scenes-react)) = 6.52.13
Provides: bundled(npm(@grafana/tsconfig)) = 2.0.0
Provides: bundled(npm(@hello-pangea/dnd)) = 17.0.0
Provides: bundled(npm(@kusto/monaco-kusto)) = 10.0.22
Provides: bundled(npm(@leeoniya/ufuzzy)) = 1.0.19
Provides: bundled(npm(@lezer/common)) = 1.3.0
Provides: bundled(npm(@lezer/highlight)) = 1.2.3
Provides: bundled(npm(@lezer/lr)) = 1.4.3
Provides: bundled(npm(@locker/near-membrane-dom)) = 0.14.0
Provides: bundled(npm(@locker/near-membrane-shared)) = 0.14.0
Provides: bundled(npm(@locker/near-membrane-shared-dom)) = 0.14.0
Provides: bundled(npm(@manypkg/get-packages)) = 3.1.0
Provides: bundled(npm(@monaco-editor/react)) = 4.7.0
Provides: bundled(npm(@msagl/core)) = 1.1.23
Provides: bundled(npm(@msagl/parser)) = 1.1.23
Provides: bundled(npm(@npmcli/package-json)) = 6.2.0
Provides: bundled(npm(@openfeature/core)) = 1.9.1
Provides: bundled(npm(@openfeature/ofrep-web-provider)) = 0.3.5
Provides: bundled(npm(@openfeature/react-sdk)) = 1.2.0
Provides: bundled(npm(@openfeature/web-sdk)) = 1.7.2
Provides: bundled(npm(@opentelemetry/api)) = 1.9.0
Provides: bundled(npm(@opentelemetry/exporter-collector)) = 0.25.0
Provides: bundled(npm(@opentelemetry/semantic-conventions)) = 0.25.0
Provides: bundled(npm(@playwright/test)) = 1.56.1
Provides: bundled(npm(@pmmmwh/react-refresh-webpack-plugin)) = 0.6.1
Provides: bundled(npm(@popperjs/core)) = 2.11.8
Provides: bundled(npm(@prometheus-io/lezer-promql)) = 0.307.3
Provides: bundled(npm(@rc-component/cascader)) = 1.9.0
Provides: bundled(npm(@rc-component/drawer)) = 1.3.0
Provides: bundled(npm(@rc-component/picker)) = 1.7.1
Provides: bundled(npm(@rc-component/slider)) = 1.0.1
Provides: bundled(npm(@rc-component/tooltip)) = 1.4.0
Provides: bundled(npm(@rc-component/tree)) = 1.1.0
Provides: bundled(npm(@react-aria/dialog)) = 3.5.31
Provides: bundled(npm(@react-aria/focus)) = 3.21.2
Provides: bundled(npm(@react-aria/overlays)) = 3.30.0
Provides: bundled(npm(@react-aria/utils)) = 3.31.0
Provides: bundled(npm(@react-awesome-query-builder/ui)) = 6.6.15
Provides: bundled(npm(@react-types/button)) = 3.13.0
Provides: bundled(npm(@react-types/menu)) = 3.10.3
Provides: bundled(npm(@react-types/overlays)) = 3.9.0
Provides: bundled(npm(@react-types/shared)) = 3.31.0
Provides: bundled(npm(@reduxjs/toolkit)) = 2.10.1
Provides: bundled(npm(@rollup/plugin-dynamic-import-vars)) = 2.1.5
Provides: bundled(npm(@rollup/plugin-image)) = 3.0.3
Provides: bundled(npm(@rollup/plugin-json)) = 6.1.0
Provides: bundled(npm(@rollup/plugin-node-resolve)) = 16.0.1
Provides: bundled(npm(@rollup/plugin-terser)) = 1.0.0
Provides: bundled(npm(@rsdoctor/webpack-plugin)) = 1.1.10
Provides: bundled(npm(@rtk-query/codegen-openapi)) = 2.0.0
Provides: bundled(npm(@storybook/addon-a11y)) = 8.6.18
Provides: bundled(npm(@storybook/addon-actions)) = 8.6.18
Provides: bundled(npm(@storybook/addon-docs)) = 8.6.18
Provides: bundled(npm(@storybook/addon-essentials)) = 8.6.18
Provides: bundled(npm(@storybook/addon-storysource)) = 8.6.18
Provides: bundled(npm(@storybook/addon-webpack5-compiler-swc)) = 2.1.0
Provides: bundled(npm(@storybook/blocks)) = 8.6.18
Provides: bundled(npm(@storybook/components)) = 8.6.18
Provides: bundled(npm(@storybook/core-events)) = 8.6.18
Provides: bundled(npm(@storybook/manager-api)) = 8.6.18
Provides: bundled(npm(@storybook/mdx2-csf)) = 1.1.0
Provides: bundled(npm(@storybook/preset-scss)) = 1.0.3
Provides: bundled(npm(@storybook/preview-api)) = 8.6.18
Provides: bundled(npm(@storybook/react)) = 8.6.18
Provides: bundled(npm(@storybook/react-webpack5)) = 8.6.18
Provides: bundled(npm(@storybook/test-runner)) = 0.23.0
Provides: bundled(npm(@storybook/theming)) = 8.6.18
Provides: bundled(npm(@stylistic/eslint-plugin-ts)) = 4.4.1
Provides: bundled(npm(@swc/core)) = 1.13.3
Provides: bundled(npm(@swc/helpers)) = 0.5.17
Provides: bundled(npm(@swc/jest)) = 0.2.39
Provides: bundled(npm(@tanstack/react-virtual)) = 3.10.9
Provides: bundled(npm(@testing-library/dom)) = 10.4.0
Provides: bundled(npm(@testing-library/jest-dom)) = 6.5.0
Provides: bundled(npm(@testing-library/react)) = 16.3.0
Provides: bundled(npm(@testing-library/user-event)) = 14.5.2
Provides: bundled(npm(@types/babel__core)) = 7.20.5
Provides: bundled(npm(@types/babel__preset-env)) = 7.10.0
Provides: bundled(npm(@types/chance)) = 1.1.7
Provides: bundled(npm(@types/common-tags)) = 1.8.4
Provides: bundled(npm(@types/confusing-browser-globals)) = 1.0.3
Provides: bundled(npm(@types/d3)) = 7.4.3
Provides: bundled(npm(@types/d3-force)) = 3.0.10
Provides: bundled(npm(@types/d3-interpolate)) = 3.0.1
Provides: bundled(npm(@types/d3-random)) = 3.0.3
Provides: bundled(npm(@types/d3-scale-chromatic)) = 3.1.0
Provides: bundled(npm(@types/debounce-promise)) = 3.1.9
Provides: bundled(npm(@types/eslint)) = 9.6.1
Provides: bundled(npm(@types/eslint-scope)) = 3.7.7
Provides: bundled(npm(@types/file-saver)) = 2.0.7
Provides: bundled(npm(@types/fs-extra)) = 8.1.3
Provides: bundled(npm(@types/google.analytics)) = 0.0.46
Provides: bundled(npm(@types/gtag.js)) = 0.0.20
Provides: bundled(npm(@types/history)) = 4.7.11
Provides: bundled(npm(@types/hoist-non-react-statics)) = 3.3.7
Provides: bundled(npm(@types/ini)) = 4.1.1
Provides: bundled(npm(@types/is-hotkey)) = 0.1.10
Provides: bundled(npm(@types/jest)) = 29.5.14
Provides: bundled(npm(@types/jquery)) = 3.5.33
Provides: bundled(npm(@types/js-yaml)) = 4.0.9
Provides: bundled(npm(@types/jsurl)) = 1.2.30
Provides: bundled(npm(@types/lodash)) = 4.17.7
Provides: bundled(npm(@types/logfmt)) = 1.2.6
Provides: bundled(npm(@types/lucene)) = 2.1.7
Provides: bundled(npm(@types/mock-raf)) = 1.0.6
Provides: bundled(npm(@types/node)) = 16.9.1
Provides: bundled(npm(@types/node-forge)) = 1.3.13
Provides: bundled(npm(@types/ol-ext)) = 3.3.0
Provides: bundled(npm(@types/papaparse)) = 5.3.16
Provides: bundled(npm(@types/pluralize)) = 0.0.33
Provides: bundled(npm(@types/prismjs)) = 1.26.4
Provides: bundled(npm(@types/react)) = 18.3.18
Provides: bundled(npm(@types/react-color)) = 3.0.13
Provides: bundled(npm(@types/react-dom)) = 18.3.5
Provides: bundled(npm(@types/react-grid-layout)) = 1.3.5
Provides: bundled(npm(@types/react-highlight-words)) = 0.20.0
Provides: bundled(npm(@types/react-resizable)) = 3.0.8
Provides: bundled(npm(@types/react-router)) = 5.1.20
Provides: bundled(npm(@types/react-router-dom)) = 5.3.3
Provides: bundled(npm(@types/react-table)) = 7.7.20
Provides: bundled(npm(@types/react-transition-group)) = 4.4.12
Provides: bundled(npm(@types/react-virtualized-auto-sizer)) = 1.0.8
Provides: bundled(npm(@types/react-window)) = 1.8.8
Provides: bundled(npm(@types/react-window-infinite-loader)) = 1.0.9
Provides: bundled(npm(@types/redux-mock-store)) = 1.5.0
Provides: bundled(npm(@types/semver)) = 7.5.8
Provides: bundled(npm(@types/slate)) = 0.47.11
Provides: bundled(npm(@types/slate-plain-serializer)) = 0.7.5
Provides: bundled(npm(@types/slate-react)) = 0.22.9
Provides: bundled(npm(@types/string-hash)) = 1.1.3
Provides: bundled(npm(@types/swagger-ui-react)) = 5.18.0
Provides: bundled(npm(@types/systemjs)) = 6.15.3
Provides: bundled(npm(@types/tinycolor2)) = 1.4.6
Provides: bundled(npm(@types/uuid)) = 9.0.8
Provides: bundled(npm(@types/webpack-assets-manifest)) = 5.1.4
Provides: bundled(npm(@types/webpack-bundle-analyzer)) = 4.7.0
Provides: bundled(npm(@types/webpack-env)) = 1.18.8
Provides: bundled(npm(@types/yargs)) = 17.0.33
Provides: bundled(npm(@typescript-eslint/eslint-plugin)) = 8.38.0
Provides: bundled(npm(@typescript-eslint/parser)) = 8.38.0
Provides: bundled(npm(@typescript-eslint/types)) = 5.62.0
Provides: bundled(npm(@typescript-eslint/utils)) = 5.62.0
Provides: bundled(npm(@visx/event)) = 3.12.0
Provides: bundled(npm(@visx/gradient)) = 3.12.0
Provides: bundled(npm(@visx/group)) = 3.12.0
Provides: bundled(npm(@visx/shape)) = 3.12.0
Provides: bundled(npm(@visx/tooltip)) = 3.12.0
Provides: bundled(npm(@welldone-software/why-did-you-render)) = 8.0.3
Provides: bundled(npm(ansicolor)) = 2.0.3
Provides: bundled(npm(autoprefixer)) = 10.4.21
Provides: bundled(npm(babel-jest)) = 29.7.0
Provides: bundled(npm(babel-loader)) = 10.0.0
Provides: bundled(npm(baron)) = 3.0.3
Provides: bundled(npm(blob-polyfill)) = 9.0.20240710
Provides: bundled(npm(brace)) = 0.11.1
Provides: bundled(npm(browserslist)) = 4.25.1
Provides: bundled(npm(buffer)) = 5.7.1
Provides: bundled(npm(calculate-size)) = 1.1.1
Provides: bundled(npm(centrifuge)) = 5.5.2
Provides: bundled(npm(chance)) = 1.1.13
Provides: bundled(npm(chrome-remote-interface)) = 0.33.3
Provides: bundled(npm(classnames)) = 2.5.1
Provides: bundled(npm(clsx)) = 2.1.1
Provides: bundled(npm(codeowners)) = 5.1.1
Provides: bundled(npm(combokeys)) = 3.0.1
Provides: bundled(npm(comlink)) = 4.4.2
Provides: bundled(npm(common-tags)) = 1.8.2
Provides: bundled(npm(confusing-browser-globals)) = 1.0.11
Provides: bundled(npm(copy-webpack-plugin)) = 14.0.0
Provides: bundled(npm(core-js)) = 2.6.12
Provides: bundled(npm(crashme)) = 0.0.15
Provides: bundled(npm(croner)) = 9.1.0
Provides: bundled(npm(css-loader)) = 6.10.0
Provides: bundled(npm(css-minimizer-webpack-plugin)) = 8.0.0
Provides: bundled(npm(csstype)) = 3.1.3
Provides: bundled(npm(cypress)) = 14.3.2
Provides: bundled(npm(cypress-file-upload)) = 5.0.8
Provides: bundled(npm(cypress-recurse)) = 1.37.1
Provides: bundled(npm(d3)) = 7.9.0
Provides: bundled(npm(d3-force)) = 3.0.0
Provides: bundled(npm(d3-interpolate)) = 3.0.1
Provides: bundled(npm(d3-random)) = 3.0.1
Provides: bundled(npm(d3-scale-chromatic)) = 3.1.0
Provides: bundled(npm(dangerously-set-html-content)) = 1.1.0
Provides: bundled(npm(date-fns)) = 4.1.0
Provides: bundled(npm(debounce-promise)) = 3.1.2
Provides: bundled(npm(diff)) = 4.0.4
Provides: bundled(npm(dompurify)) = 3.3.0
Provides: bundled(npm(downsample)) = 1.4.0
Provides: bundled(npm(downshift)) = 9.0.13
Provides: bundled(npm(enquirer)) = 2.3.6
Provides: bundled(npm(esbuild)) = 0.25.8
Provides: bundled(npm(esbuild-loader)) = 4.3.0
Provides: bundled(npm(esbuild-plugin-browserslist)) = 1.0.1
Provides: bundled(npm(eslint)) = 9.32.0
Provides: bundled(npm(eslint-config-prettier)) = 10.1.8
Provides: bundled(npm(eslint-plugin-import)) = 2.32.0
Provides: bundled(npm(eslint-plugin-jest)) = 29.0.1
Provides: bundled(npm(eslint-plugin-jest-dom)) = 5.5.0
Provides: bundled(npm(eslint-plugin-jsdoc)) = 52.0.2
Provides: bundled(npm(eslint-plugin-jsx-a11y)) = 6.10.2
Provides: bundled(npm(eslint-plugin-lodash)) = 8.0.0
Provides: bundled(npm(eslint-plugin-no-barrel-files)) = 1.2.2
Provides: bundled(npm(eslint-plugin-react)) = 7.37.5
Provides: bundled(npm(eslint-plugin-react-hooks)) = 5.2.0
Provides: bundled(npm(eslint-plugin-react-prefer-function-component)) = 4.0.1
Provides: bundled(npm(eslint-plugin-testing-library)) = 7.1.1
Provides: bundled(npm(eslint-plugin-unicorn)) = 56.0.1
Provides: bundled(npm(eslint-scope)) = 5.1.1
Provides: bundled(npm(eslint-webpack-plugin)) = 5.0.2
Provides: bundled(npm(eventemitter3)) = 4.0.7
Provides: bundled(npm(events)) = 3.3.0
Provides: bundled(npm(expose-loader)) = 5.0.1
Provides: bundled(npm(fast-deep-equal)) = 3.1.3
Provides: bundled(npm(fast-json-patch)) = 3.1.1
Provides: bundled(npm(fast_array_intersect)) = 1.1.0
Provides: bundled(npm(file-saver)) = 2.0.5
Provides: bundled(npm(fishery)) = 2.3.1
Provides: bundled(npm(fork-ts-checker-webpack-plugin)) = 8.0.0
Provides: bundled(npm(fs-extra)) = 8.1.0
Provides: bundled(npm(github-codeowners)) = 0.2.1
Provides: bundled(npm(glob)) = 7.2.3
Provides: bundled(npm(history)) = 4.10.1
Provides: bundled(npm(hoist-non-react-statics)) = 3.3.2
Provides: bundled(npm(html-loader)) = 5.1.0
Provides: bundled(npm(html-webpack-plugin)) = 5.6.3
Provides: bundled(npm(http-server)) = 14.1.1
Provides: bundled(npm(i18next)) = 19.9.2
Provides: bundled(npm(i18next-browser-languagedetector)) = 8.2.0
Provides: bundled(npm(i18next-cli)) = 1.24.22
Provides: bundled(npm(i18next-pseudo)) = 2.2.1
Provides: bundled(npm(identity-obj-proxy)) = 3.0.0
Provides: bundled(npm(immer)) = 10.2.0
Provides: bundled(npm(immutable)) = 3.8.2
Provides: bundled(npm(imports-loader)) = 5.0.0
Provides: bundled(npm(infinite-viewer)) = 0.29.1
Provides: bundled(npm(ini)) = 1.3.8
Provides: bundled(npm(is-hotkey)) = 0.1.4
Provides: bundled(npm(ix)) = 7.0.0
Provides: bundled(npm(jest)) = 29.7.0
Provides: bundled(npm(jest-canvas-mock)) = 2.5.2
Provides: bundled(npm(jest-date-mock)) = 1.0.10
Provides: bundled(npm(jest-environment-jsdom)) = 29.7.0
Provides: bundled(npm(jest-fail-on-console)) = 3.3.1
Provides: bundled(npm(jest-junit)) = 16.0.0
Provides: bundled(npm(jest-matcher-utils)) = 29.7.0
Provides: bundled(npm(jest-monocart-coverage)) = 1.1.1
Provides: bundled(npm(jest-watch-typeahead)) = 2.2.2
Provides: bundled(npm(jimp)) = 1.6.0
Provides: bundled(npm(jquery)) = 3.7.1
Provides: bundled(npm(js-yaml)) = 3.14.2
Provides: bundled(npm(jsdom-testing-mocks)) = 1.15.2
Provides: bundled(npm(json-markup)) = 1.1.4
Provides: bundled(npm(json-source-map)) = 0.6.1
Provides: bundled(npm(jsurl)) = 0.1.5
Provides: bundled(npm(kbar)) = 0.1.0b48
Provides: bundled(npm(lerna)) = 9.0.3
Provides: bundled(npm(leven)) = 3.1.0
Provides: bundled(npm(lodash)) = 4.17.23
Provides: bundled(npm(logfmt)) = 1.4.0
Provides: bundled(npm(lossless-json)) = 4.3.0
Provides: bundled(npm(lru-cache)) = 5.1.1
Provides: bundled(npm(lru-memoize)) = 1.1.0
Provides: bundled(npm(lucene)) = 2.1.1
Provides: bundled(npm(madge)) = 8.0.0
Provides: bundled(npm(marked)) = 9.1.6
Provides: bundled(npm(marked-mangle)) = 1.1.12
Provides: bundled(npm(memoize-one)) = 4.0.3
Provides: bundled(npm(micro-memoize)) = 4.2.0
Provides: bundled(npm(mini-css-extract-plugin)) = 2.9.2
Provides: bundled(npm(ml-regression-polynomial)) = 3.0.2
Provides: bundled(npm(ml-regression-simple-linear)) = 3.0.1
Provides: bundled(npm(mock-raf)) = 1.0.1
Provides: bundled(npm(moment)) = 2.30.1
Provides: bundled(npm(moment-timezone)) = 0.5.47
Provides: bundled(npm(monaco-editor)) = 0.34.1
Provides: bundled(npm(monaco-promql)) = 1.8.0
Provides: bundled(npm(moveable)) = 0.53.0
Provides: bundled(npm(msw)) = 2.10.4
Provides: bundled(npm(msw-storybook-addon)) = 2.0.5
Provides: bundled(npm(mutationobserver-shim)) = 0.3.7
Provides: bundled(npm(nanoid)) = 3.3.11
Provides: bundled(npm(node-forge)) = 1.3.3
Provides: bundled(npm(node-notifier)) = 10.0.1
Provides: bundled(npm(nx)) = 21.3.11
Provides: bundled(npm(ol)) = 10.7.0
Provides: bundled(npm(ol-ext)) = 4.0.36
Provides: bundled(npm(ol-mapbox-style)) = 13.1.1
Provides: bundled(npm(open)) = 8.4.2
Provides: bundled(npm(openapi-types)) = 12.1.3
Provides: bundled(npm(ora)) = 5.3.0
Provides: bundled(npm(pa11y-ci)) = 4.0.0
Provides: bundled(npm(papaparse)) = 5.5.3
Provides: bundled(npm(pdf-parse)) = 1.1.1
Provides: bundled(npm(plop)) = 4.0.1
Provides: bundled(npm(pluralize)) = 8.0.0
Provides: bundled(npm(postcss)) = 8.5.6
Provides: bundled(npm(postcss-loader)) = 8.1.1
Provides: bundled(npm(postcss-reporter)) = 7.1.0
Provides: bundled(npm(postcss-scss)) = 4.0.9
Provides: bundled(npm(prettier)) = 3.6.2
Provides: bundled(npm(prismjs)) = 1.30.0
Provides: bundled(npm(process)) = 0.11.10
Provides: bundled(npm(prom-client)) = 15.1.3
Provides: bundled(npm(publint)) = 0.3.12
Provides: bundled(npm(re-resizable)) = 6.11.2
Provides: bundled(npm(react)) = 18.3.1
Provides: bundled(npm(react-calendar)) = 4.8.0
Provides: bundled(npm(react-colorful)) = 5.6.1
Provides: bundled(npm(react-custom-scrollbars-2)) = 4.5.0
Provides: bundled(npm(react-diff-viewer-continued)) = 3.4.0
Provides: bundled(npm(react-dom)) = 18.3.1
Provides: bundled(npm(react-draggable)) = 4.5.0
Provides: bundled(npm(react-dropzone)) = 14.3.8
Provides: bundled(npm(react-grid-layout)) = 1.4.4
Provides: bundled(npm(react-highlight-words)) = 0.21.0
Provides: bundled(npm(react-hook-form)) = 7.62.0
Provides: bundled(npm(react-i18next)) = 15.6.1
Provides: bundled(npm(react-inlinesvg)) = 4.2.0
Provides: bundled(npm(react-loading-skeleton)) = 3.5.0
Provides: bundled(npm(react-moveable)) = 0.56.0
Provides: bundled(npm(react-redux)) = 8.1.3
Provides: bundled(npm(react-refresh)) = 0.14.0
Provides: bundled(npm(react-resizable)) = 3.0.5
Provides: bundled(npm(react-responsive-carousel)) = 3.2.23
Provides: bundled(npm(react-router)) = 5.3.4
Provides: bundled(npm(react-router-dom)) = 5.3.4
Provides: bundled(npm(react-router-dom-v5-compat)) = 6.30.3
Provides: bundled(npm(react-select)) = 5.10.2
Provides: bundled(npm(react-select-event)) = 5.5.1
Provides: bundled(npm(react-split-pane)) = 0.1.92
Provides: bundled(npm(react-table)) = 7.8.0
Provides: bundled(npm(react-transition-group)) = 4.4.5
Provides: bundled(npm(react-use)) = 17.5.0
Provides: bundled(npm(react-virtual)) = 2.10.4
Provides: bundled(npm(react-virtualized-auto-sizer)) = 1.0.24
Provides: bundled(npm(react-window)) = 1.8.11
Provides: bundled(npm(react-window-infinite-loader)) = 1.0.10
Provides: bundled(npm(reduce-reducers)) = 1.0.4
Provides: bundled(npm(redux)) = 5.0.1
Provides: bundled(npm(redux-mock-store)) = 1.5.5
Provides: bundled(npm(redux-thunk)) = 3.1.0
Provides: bundled(npm(regenerator-runtime)) = 0.13.11
Provides: bundled(npm(replace-in-file-webpack-plugin)) = 1.0.6
Provides: bundled(npm(reselect)) = 5.1.1
Provides: bundled(npm(rimraf)) = 2.7.1
Provides: bundled(npm(rollup)) = 4.46.1
Provides: bundled(npm(rollup-plugin-copy)) = 3.5.0
Provides: bundled(npm(rollup-plugin-esbuild)) = 6.2.1
Provides: bundled(npm(rollup-plugin-node-externals)) = 8.0.1
Provides: bundled(npm(rollup-plugin-sourcemaps)) = 0.6.3
Provides: bundled(npm(rollup-plugin-svg-import)) = 3.0.0
Provides: bundled(npm(rxjs)) = 7.8.1
Provides: bundled(npm(sass)) = 1.89.2
Provides: bundled(npm(sass-loader)) = 16.0.5
Provides: bundled(npm(selecto)) = 1.26.3
Provides: bundled(npm(semver)) = 5.7.2
Provides: bundled(npm(slate)) = 0.47.9
Provides: bundled(npm(slate-plain-serializer)) = 0.7.13
Provides: bundled(npm(slate-react)) = 0.22.10
Provides: bundled(npm(smtp-tester)) = 2.1.0
Provides: bundled(npm(sql-formatter-plus)) = 1.3.6
Provides: bundled(npm(storybook)) = 8.6.18
Provides: bundled(npm(stream-browserify)) = 3.0.0
Provides: bundled(npm(string-hash)) = 1.1.3
Provides: bundled(npm(string_decoder)) = 0.10.31
Provides: bundled(npm(style-loader)) = 3.3.4
Provides: bundled(npm(stylelint)) = 16.23.0
Provides: bundled(npm(stylelint-config-sass-guidelines)) = 12.1.0
Provides: bundled(npm(swagger-ui-react)) = 5.30.3
Provides: bundled(npm(swc-loader)) = 0.2.6
Provides: bundled(npm(symbol-observable)) = 4.0.0
Provides: bundled(npm(systemjs)) = 6.15.1
Provides: bundled(npm(terser-webpack-plugin)) = 5.4.0
Provides: bundled(npm(testing-library-selector)) = 0.3.1
Provides: bundled(npm(tinycolor2)) = 1.6.0
Provides: bundled(npm(tracelib)) = 1.0.1
Provides: bundled(npm(ts-jest)) = 29.4.0
Provides: bundled(npm(ts-node)) = 10.9.2
Provides: bundled(npm(tslib)) = 1.14.1
Provides: bundled(npm(tsx)) = 4.21.0
Provides: bundled(npm(tween-functions)) = 1.2.0
Provides: bundled(npm(type-fest)) = 0.4.1
Provides: bundled(npm(typescript)) = 5.5.4
Provides: bundled(npm(uplot)) = 1.6.32
Provides: bundled(npm(uuid)) = 8.3.2
Provides: bundled(npm(uwrap)) = 0.1.2
Provides: bundled(npm(vis-data)) = 8.0.3
Provides: bundled(npm(vis-network)) = 10.0.2
Provides: bundled(npm(webpack)) = 5.101.0
Provides: bundled(npm(webpack-assets-manifest)) = 5.2.1
Provides: bundled(npm(webpack-bundle-analyzer)) = 4.10.2
Provides: bundled(npm(webpack-cli)) = 6.0.1
Provides: bundled(npm(webpack-livereload-plugin)) = 3.0.2
Provides: bundled(npm(webpack-manifest-plugin)) = 5.0.1
Provides: bundled(npm(webpack-merge)) = 5.10.0
Provides: bundled(npm(webpack-subresource-integrity)) = 5.2.0rc1
Provides: bundled(npm(webpack-virtual-modules)) = 0.5.0
Provides: bundled(npm(webpackbar)) = 7.0.0
Provides: bundled(npm(whatwg-fetch)) = 3.6.20
Provides: bundled(npm(xss)) = 1.0.15
Provides: bundled(npm(yaml)) = 1.10.2
Provides: bundled(npm(yargs)) = 15.4.1
Provides: bundled(npm(zod)) = 3.25.76

%description
Grafana is an open source, feature rich metrics dashboard and graph editor for
Graphite, InfluxDB & OpenTSDB.

%package selinux
Summary:             SELinux policy module supporting grafana
Requires:	           selinux-policy-any
Requires(post):      selinux-policy-any, /usr/sbin/semanage
Requires(postun):    /usr/sbin/semanage
BuildRequires:       selinux-policy-devel
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%description selinux
SELinux policy module supporting grafana

%prep
%setup -q -T -D -b 0
%setup -q -T -D -b 1
%if %{compile_frontend} == 0
%setup -q -T -D -b 2
%endif

%patch -P 1 -p1
%patch -P 2 -p1
%patch -P 3 -p1
%patch -P 4 -p1
%patch -P 5 -p1
%patch -P 6 -p1
%patch -P 7 -p1
%patch -P 8 -p1
%patch -P 9 -p1
%patch -P 10 -p1

%patch -P 1001 -p1
%if %{enable_fips_mode}
%patch -P 1002 -p1
%endif
%ifarch s390x i686 armv7hl
%patch -P 1003 -p1
%endif
%patch -P 1004 -p1

%build
%if %{compile_frontend}
%{SOURCE5}
%endif

export LDFLAGS="-X main.version=%{version} -X main.buildstamp=${SOURCE_DATE_EPOCH}"
%if %{enable_fips_mode}
export GOEXPERIMENT=boringcrypto
%endif
for cmd in grafana grafana-cli grafana-server; do
    %gobuild -o %{_builddir}/bin/${cmd} ./pkg/cmd/${cmd}
done

mkdir selinux
cp -p %{SOURCE8} %{SOURCE9} %{SOURCE10} selinux

make -f %{_datadir}/selinux/devel/Makefile grafana.pp
bzip2 -9 grafana.pp

%install
install -d %{buildroot}%{_sbindir}
install -d %{buildroot}%{_datadir}/%{name}
install -d %{buildroot}%{_libexecdir}/%{name}
cp -a conf public %{buildroot}%{_datadir}/%{name}
rm -f %{buildroot}%{_datadir}/%{name}/public/img/icons/.gitignore
rm -f %{buildroot}%{_datadir}/%{name}/public/lib/.gitignore
find %{buildroot}%{_datadir}/%{name}/public -name "*.svg" -exec chmod 0644 {} +

install -p -m 755 packaging/wrappers/grafana-cli %{buildroot}%{_sbindir}/%{name}-cli
install -p -m 755 packaging/wrappers/grafana %{buildroot}%{_sbindir}/%{name}
install -p -m 755 packaging/wrappers/grafana-server %{buildroot}%{_sbindir}/%{name}-server

install -p -m 755 %{_builddir}/bin/%{name}-server %{buildroot}%{_sbindir}
install -p -m 755 %{_builddir}/bin/%{name}-cli %{buildroot}%{_libexecdir}/%{name}
install -p -m 755 %{_builddir}/bin/%{name} %{buildroot}%{_sbindir}
install -p -m 755 %{_builddir}/bin/%{name} %{buildroot}%{_libexecdir}/%{name}

install -d %{buildroot}%{_mandir}/man1
install -p -m 644 docs/man/man1/* %{buildroot}%{_mandir}/man1

install -d %{buildroot}%{_sysconfdir}/%{name}
install -d %{buildroot}%{_sysconfdir}/%{name}/provisioning
install -d %{buildroot}%{_sysconfdir}/%{name}/provisioning/access-control
install -d %{buildroot}%{_sysconfdir}/%{name}/provisioning/dashboards
install -d %{buildroot}%{_sysconfdir}/%{name}/provisioning/datasources
install -d %{buildroot}%{_sysconfdir}/%{name}/provisioning/notifiers
install -d %{buildroot}%{_sysconfdir}/%{name}/provisioning/plugins
install -d %{buildroot}%{_sysconfdir}/sysconfig

install -p -m 640 conf/sample.ini %{buildroot}%{_sysconfdir}/%{name}/grafana.ini
install -p -m 640 conf/ldap.toml %{buildroot}%{_sysconfdir}/%{name}/ldap.toml
install -p -m 644 conf/defaults.ini %{buildroot}%{_datadir}/%{name}/conf/defaults.ini
install -p -m 644 conf/sample.ini %{buildroot}%{_datadir}/%{name}/conf/sample.ini
install -p -m 644 packaging/rpm/sysconfig/grafana-server \
    %{buildroot}%{_sysconfdir}/sysconfig/grafana-server

install -d -m 750 %{buildroot}%{_sharedstatedir}/%{name}
install -d -m 755 %{buildroot}%{_sharedstatedir}/%{name}/plugins

install -d %{buildroot}%{_localstatedir}/log/%{name}

install -d %{buildroot}%{_unitdir} # only needed for manual rpmbuilds
install -p -m 644 packaging/rpm/systemd/grafana-server.service \
    %{buildroot}%{_unitdir}

install -d %{buildroot}%{_tmpfilesdir}
echo "d %{_rundir}/%{name} 0755 %{GRAFANA_USER} %{GRAFANA_GROUP} -" \
    > %{buildroot}%{_tmpfilesdir}/%{name}.conf

install -p -m 644 -D %{SOURCE3} %{buildroot}%{_sysusersdir}/%{name}.conf

for selinuxvariant in %{selinux_variants}
do
  install -D -m 0644 grafana.pp.bz2 %{buildroot}%{_datadir}/selinux/packages/${selinuxvariant}/grafana.pp.bz2
  install -D -p -m 0644 selinux/grafana.if \
    %{buildroot}%{_datadir}/selinux/devel/include/distributed/grafana.if
done

%pre
%sysusers_create_compat %{SOURCE3}

%preun
%systemd_preun grafana-server.service

%post
%systemd_post grafana-server.service

if [ "$1" = 1 ] && [ ! -f %{_sharedstatedir}/%{name}/grafana.db ]; then
    touch %{_sharedstatedir}/%{name}/grafana.db
fi

if [ -f %{_sharedstatedir}/%{name}/grafana.db ]; then
    chown %{GRAFANA_USER}:%{GRAFANA_GROUP} %{_sharedstatedir}/%{name}/grafana.db
    chmod 640 %{_sharedstatedir}/%{name}/grafana.db
fi

chmod 640 %{_sysconfdir}/%{name}/grafana.ini
chmod 640 %{_sysconfdir}/%{name}/ldap.toml

%postun
%systemd_postun_with_restart grafana-server.service

%check
%if %{compile_frontend}
yarn run jest
%endif

export TZ=GMT
%if %{enable_fips_mode}
export GOEXPERIMENT=boringcrypto
%endif

%files
%{_sbindir}/%{name}-server
%{_sbindir}/%{name}-cli
%{_sbindir}/%{name}
%{_libexecdir}/%{name}

%config(noreplace) %{_sysconfdir}/sysconfig/grafana-server
%dir %{_sysconfdir}/%{name}
%attr(0755, root, %{GRAFANA_GROUP}) %dir %{_sysconfdir}/%{name}/provisioning
%attr(0755, root, %{GRAFANA_GROUP}) %dir %{_sysconfdir}/%{name}/provisioning/access-control
%attr(0755, root, %{GRAFANA_GROUP}) %dir %{_sysconfdir}/%{name}/provisioning/dashboards
%attr(0750, root, %{GRAFANA_GROUP}) %dir %{_sysconfdir}/%{name}/provisioning/datasources
%attr(0755, root, %{GRAFANA_GROUP}) %dir %{_sysconfdir}/%{name}/provisioning/notifiers
%attr(0755, root, %{GRAFANA_GROUP}) %dir %{_sysconfdir}/%{name}/provisioning/plugins
%attr(0640, root, %{GRAFANA_GROUP}) %config(noreplace) %{_sysconfdir}/%{name}/grafana.ini
%attr(0640, root, %{GRAFANA_GROUP}) %config(noreplace) %{_sysconfdir}/%{name}/ldap.toml

%attr(0750, %{GRAFANA_USER}, %{GRAFANA_GROUP}) %dir %{_sharedstatedir}/%{name}
%attr(-,    %{GRAFANA_USER}, %{GRAFANA_GROUP}) %dir %{_sharedstatedir}/%{name}/plugins

%{_datadir}/%{name}

%{_unitdir}/grafana-server.service

%{_tmpfilesdir}/%{name}.conf
%ghost %attr(0755, %{GRAFANA_USER}, %{GRAFANA_GROUP}) %dir /run/grafana

%{_sysusersdir}/%{name}.conf

%attr(0755, %{GRAFANA_USER}, %{GRAFANA_GROUP}) %dir %{_localstatedir}/log/%{name}

%{_mandir}/man1/%{name}.1*
%{_mandir}/man1/%{name}-server.1*
%{_mandir}/man1/%{name}-cli.1*

%license LICENSE LICENSING.md NOTICE.md
%doc AGENTS.md CHANGELOG.md CODE_OF_CONDUCT.md CONTRIBUTING.md GOVERNANCE.md HALL_OF_FAME.md MAINTAINERS.md
%doc README.md ROADMAP.md SUPPORT.md WORKFLOW.md

%pre selinux
%selinux_relabel_pre

%post selinux
for selinuxvariant in %{selinux_variants}
do
  %selinux_modules_install -s ${selinuxvariant} %{_datadir}/selinux/packages/${selinuxvariant}/grafana.pp.bz2 &>/dev/null
  /usr/sbin/semanage port -a -t grafana_port_t -p tcp 3000 &> /dev/null || :
  semodule -X400 -r grafana &>/dev/null || true
done
%selinux_relabel_post

if [ "$1" -le "1" ]; then # First install
   %systemd_postun_with_restart grafana.service &> /dev/null || :
fi

%postun selinux
for selinuxvariant in %{selinux_variants}
do
  if [ $1 -eq 0 ]; then
    /usr/sbin/semanage port -d -p tcp 3000 &> /dev/null || :
    %selinux_modules_uninstall -s ${selinuxvariant} grafana
    %selinux_relabel_post -s ${selinuxvariant}
  fi
done

%files selinux
%{_datadir}/selinux/packages/*/grafana.pp.*
%{_datadir}/selinux/devel/include/distributed/grafana.if
%ghost %verify(not md5 size mode mtime) %{_sharedstatedir}/selinux/*/active/modules/200/grafana
