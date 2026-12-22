%define compile_frontend 0

%global grafanapcp_arches %{go_arches}

%global gomodulesmode GO111MODULE=auto

Name:           grafana-pcp
Version:        6.1.0
Release:        1%{?dist}
Summary:        Performance Co-Pilot Grafana Plugin
License:        Apache-2.0
URL:            https://github.com/performancecopilot/grafana-pcp

Source0:        https://github.com/performancecopilot/grafana-pcp/archive/v%{version}/%{name}-%{version}.tar.gz
Source1:        grafana-pcp-vendor-%{version}-1.tar.xz
%if %{compile_frontend} == 0
Source2:        grafana-pcp-webpack-%{version}-1.tar.gz
%endif
Source3:        create_bundles.sh
Source4:        build_frontend.sh
Source5:        list_bundled_nodejs_packages.py
Source6:        create_bundles_in_container.sh

%if 0%{?fedora} >= 45 || 0%{?rhel} >= 10
ExcludeArch: %{ix86}
%endif

Patch1:         0001-remove-faulty-metrics-table.patch

Patch1001:      1001-vendor-fix-idna-unicode-version-gate.patch

ExclusiveArch:  %{grafanapcp_arches}

BuildRequires:  systemd-rpm-macros
BuildRequires:  golang
BuildRequires:  go-srpm-macros
BuildRequires:  go-rpm-macros
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%if %{compile_frontend}
BuildRequires:  make, nodejs >= 1:14, yarnpkg, golang-github-google-jsonnet
%endif

%global         plugin_dir  %{_sharedstatedir}/grafana/plugins/performancecopilot-pcp-app
%global         install_dir %{_libexecdir}/grafana-pcp

%{?systemd_requires}
Requires:       grafana >= 9.0.9
Suggests:       pcp >= 5.2.2
%if 0%{?rhel} > 9 || 0%{?fedora} > 39
Suggests:       valkey
%else
Suggests:       redis >= 5.0.0
%endif
Suggests:       bpftrace >= 0.9.2

Obsoletes: pcp-webjs <= 4.3.4
Obsoletes: pcp-webapp-blinkenlights <= 4.3.4
Obsoletes: pcp-webapp-grafana <= 4.3.4
Obsoletes: pcp-webapp-graphite <= 4.3.4
Obsoletes: pcp-webapp-vector <= 4.3.4

Provides: bundled(golang(github.com/grafana/grafana-plugin-sdk-go)) = 0.292.0
Provides: bundled(golang(github.com/hashicorp/golang-lru)) = 1.0.2
Provides: bundled(golang(github.com/stretchr/testify)) = 1.11.1
Provides: bundled(npm(@axe-core/playwright)) = 4.11.1
Provides: bundled(npm(@emotion/css)) = 11.13.5
Provides: bundled(npm(@grafana/data)) = 12.4.2
Provides: bundled(npm(@grafana/eslint-config)) = 9.0.0
Provides: bundled(npm(@grafana/i18n)) = 12.4.2
Provides: bundled(npm(@grafana/plugin-e2e)) = 3.9.2
Provides: bundled(npm(@grafana/runtime)) = 12.4.2
Provides: bundled(npm(@grafana/schema)) = 12.4.2
Provides: bundled(npm(@grafana/tsconfig)) = 2.0.1
Provides: bundled(npm(@grafana/ui)) = 12.4.2
Provides: bundled(npm(@openfeature/web-sdk)) = 1.7.3
Provides: bundled(npm(@playwright/test)) = 1.60.0
Provides: bundled(npm(@stylistic/eslint-plugin-ts)) = 4.4.1
Provides: bundled(npm(@swc/core)) = 1.15.18
Provides: bundled(npm(@swc/helpers)) = 0.5.19
Provides: bundled(npm(@swc/jest)) = 0.2.39
Provides: bundled(npm(@testing-library/dom)) = 10.4.1
Provides: bundled(npm(@testing-library/jest-dom)) = 6.9.1
Provides: bundled(npm(@testing-library/react)) = 16.3.2
Provides: bundled(npm(@testing-library/user-event)) = 14.6.1
Provides: bundled(npm(@types/blueimp-md5)) = 2.18.2
Provides: bundled(npm(@types/d3-selection)) = 2.0.5
Provides: bundled(npm(@types/dompurify)) = 3.2.0
Provides: bundled(npm(@types/jest)) = 29.5.14
Provides: bundled(npm(@types/lodash)) = 4.17.20
Provides: bundled(npm(@types/memoize-one)) = 5.1.2
Provides: bundled(npm(@types/node)) = 24.12.0
Provides: bundled(npm(@types/react)) = 18.3.28
Provides: bundled(npm(@types/react-autosuggest)) = 10.1.11
Provides: bundled(npm(@types/react-dom)) = 18.3.7
Provides: bundled(npm(@types/react-redux)) = 7.1.34
Provides: bundled(npm(@types/redux)) = 3.6.0
Provides: bundled(npm(@types/redux-persist)) = 4.3.1
Provides: bundled(npm(@typescript-eslint/eslint-plugin)) = 8.57.0
Provides: bundled(npm(@typescript-eslint/parser)) = 8.57.0
Provides: bundled(npm(blueimp-md5)) = 2.19.0
Provides: bundled(npm(copy-webpack-plugin)) = 13.0.1
Provides: bundled(npm(core-js)) = 3.48.0
Provides: bundled(npm(css-loader)) = 7.1.4
Provides: bundled(npm(d3-flame-graph)) = 3.1.1
Provides: bundled(npm(d3-selection)) = 1.4.2
Provides: bundled(npm(dompurify)) = 3.4.13
Provides: bundled(npm(eslint)) = 9.39.4
Provides: bundled(npm(eslint-config-prettier)) = 10.1.8
Provides: bundled(npm(eslint-plugin-jsdoc)) = 52.0.4
Provides: bundled(npm(eslint-plugin-prettier)) = 5.5.5
Provides: bundled(npm(eslint-plugin-react)) = 7.37.5
Provides: bundled(npm(eslint-plugin-react-hooks)) = 7.0.1
Provides: bundled(npm(eslint-webpack-plugin)) = 5.0.3
Provides: bundled(npm(fork-ts-checker-webpack-plugin)) = 9.1.0
Provides: bundled(npm(glob)) = 7.2.3
Provides: bundled(npm(identity-obj-proxy)) = 3.0.0
Provides: bundled(npm(imports-loader)) = 5.0.0
Provides: bundled(npm(jest)) = 29.7.0
Provides: bundled(npm(jest-environment-jsdom)) = 29.7.0
Provides: bundled(npm(lodash)) = 4.18.1
Provides: bundled(npm(loglevel)) = 1.9.2
Provides: bundled(npm(loglevel-plugin-prefix)) = 0.8.4
Provides: bundled(npm(memoize-one)) = 4.1.0
Provides: bundled(npm(monaco-editor)) = 0.34.1
Provides: bundled(npm(monaco-editor-webpack-plugin)) = 7.1.1
Provides: bundled(npm(prettier)) = 3.8.1
Provides: bundled(npm(react)) = 18.3.1
Provides: bundled(npm(react-autosuggest)) = 10.1.0
Provides: bundled(npm(react-dom)) = 18.3.1
Provides: bundled(npm(react-monaco-editor)) = 0.59.0
Provides: bundled(npm(react-redux)) = 7.2.9
Provides: bundled(npm(react-router-dom)) = 5.3.4
Provides: bundled(npm(react-use)) = 17.6.0
Provides: bundled(npm(redux)) = 4.2.1
Provides: bundled(npm(redux-persist)) = 6.0.0
Provides: bundled(npm(redux-thunk)) = 2.4.2
Provides: bundled(npm(replace-in-file-webpack-plugin)) = 1.0.6
Provides: bundled(npm(rxjs)) = 7.8.2
Provides: bundled(npm(sass)) = 1.98.0
Provides: bundled(npm(sass-loader)) = 16.0.7
Provides: bundled(npm(semver)) = 6.3.1
Provides: bundled(npm(style-loader)) = 4.0.0
Provides: bundled(npm(swc-loader)) = 0.2.7
Provides: bundled(npm(terser-webpack-plugin)) = 5.4.0
Provides: bundled(npm(ts-node)) = 10.9.2
Provides: bundled(npm(typescript)) = 5.9.2
Provides: bundled(npm(utility-types)) = 3.11.0
Provides: bundled(npm(webpack)) = 5.105.4
Provides: bundled(npm(webpack-cli)) = 6.0.1
Provides: bundled(npm(webpack-livereload-plugin)) = 3.0.2
Provides: bundled(npm(webpack-subresource-integrity)) = 5.1.0
Provides: bundled(npm(webpack-virtual-modules)) = 0.6.2

%description
This Grafana plugin for Performance Co-Pilot includes data sources for
scalable time series from pmseries(1) and Valkey, live PCP metrics and
bpftrace scripts from pmdabpftrace(1), as well as several dashboards.

%prep
%setup -q -T -D -b 0
%setup -q -T -D -b 1
%if %{compile_frontend} == 0
%setup -q -T -D -b 2
%endif

%patch -P 1 -p1

%patch -P 1001 -p1

%build
%if %{compile_frontend}
%{SOURCE4}
%endif

%gobuild -o dist/datasources/valkey/pcp_valkey_datasource_$(go env GOOS)_$(go env GOARCH) ./pkg

%install
install -d -m 755 %{buildroot}/%{install_dir}
cp -a dist/* %{buildroot}/%{install_dir}

mkdir -p %{buildroot}%{_tmpfilesdir}
echo "L+ %{plugin_dir} - - - - %{install_dir}" > %{buildroot}%{_tmpfilesdir}/%{name}.conf

%postun
%systemd_postun_with_restart grafana-server.service

%posttrans

%tmpfiles_create %_tmpfilesdir/%{name}.conf

if [ -x /usr/bin/systemctl ]; then
  /usr/bin/systemctl try-restart grafana-server.service || :
fi

%check
%if %{compile_frontend}
yarn test
%endif

%gotest ./pkg/...

%files
%{install_dir}
%{_tmpfilesdir}/%{name}.conf
%ghost %{plugin_dir}

%license LICENSE NOTICE
%doc README.md
