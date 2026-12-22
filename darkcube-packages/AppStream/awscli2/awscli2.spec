
%global pkgname aws-cli
 
Name:               awscli2
Version:            2.33.0
Release:        1%{?dist}
Summary:            Universal Command Line Environment for AWS, version 2
License:            Apache-2.0 AND MIT
URL:                https://github.com/aws/aws-cli/tree/v2
 
Source0:            https://github.com/aws/aws-cli/archive/%{version}/%{pkgname}-%{version}.tar.gz
 
Patch0:             ruamel-yaml-0.17.32.patch
Patch1:             python312.patch
Patch2:             assertions.patch
Patch3:             0001-Bump-the-ceiling-for-botocore-memory-leak-tests-to-1.patch
Patch4:             urllib3-v2.patch
Patch5:             python314.patch
Patch6:             prompt-toolkit-3.0.52.patch

BuildArch:          noarch
 
BuildRequires:      python%{python3_pkgversion}-devel
BuildRequires:      python-unversioned-command
BuildRequires:      procps-ng
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
 
Recommends:         groff
 
Provides:           bundled(python3dist(botocore)) = 2.0.0
Provides:           bundled(python3dist(s3transfer)) = 0.5.1
 
Provides:           awscli = %{version}-%{release}
Obsoletes:          awscli < 2
 
Provides:           awscli-2 = %{version}-%{release}
Obsoletes:          awscli-2 < %{version}-%{release}
 
ExcludeArch:        %{ix86}
 
 
%description
This package provides version 2 of the unified command line
interface to Amazon Web Services.
 
 
%prep
%autosetup -p1 -n %{pkgname}-%{version}
 
find awscli/examples/ -type f -name '*.rst' -executable -exec chmod -x '{}' +
 
sed -i 's/,<=\?[^"]*"/"/' pyproject.toml
 
sed -i 's/awscrt==/awscrt>=/' pyproject.toml
 
sed -i "/zipp<3.21.0/d" pyproject.toml
 
find -type f -name '*.py' -exec sed \
    -e 's/^\( *\)import mock$/\1from unittest import mock/' \
    -e 's/^\( *\)from mock import mock/\1from unittest import mock/' \
    -e 's/^\( *\)from mock import/\1from unittest.mock import/' \
    -i '{}' +

sed \
    -e 's|==.*||' \
    -e '/coverage/d' \
    -e '/mock/d' \
    -e '/pip-tools/d' \
    -e '/pytest-cov/d' \
    %{?rhel:-e '/pytest-xdist/d'} \
    requirements-test.txt > _requirements-test.txt
 
 
%generate_buildrequires
%pyproject_buildrequires _requirements-test.txt
 
 
%build
%pyproject_wheel
 
 
%install
%pyproject_install
%pyproject_save_files awscli
 
rm -vf %{buildroot}%{_bindir}/{aws_bash_completer,aws_zsh_completer.sh,aws.cmd}
 
install -Dpm0644 bin/aws_bash_completer \
  %{buildroot}%{bash_completions_dir}/aws
install -Dpm0644 bin/aws_zsh_completer.sh \
  %{buildroot}%{zsh_completions_dir}/_awscli
 
 
%check
sed -i '/self.driver.start(env=env)/i \ \ \ \ \ \ \ \ env["PYTHONPATH"] = "%{buildroot}%{python3_sitelib}"' \
    tests/utils/botocore/__init__.py
 
export TESTS_REMOVE_REPO_ROOT_FROM_PATH=1 TZ=UTC
export OPENSSL_ENABLE_SHA1_SIGNATURES=yes
%pytest --verbose %{!?rhel:--numprocesses=auto --dist=loadfile --maxprocesses=4 -k 'not test_which'} -k \
  'not test_error_with_case_conflicts_in_s3 and not test_return_focus_on_input_buffer and not test_multiple_connection_mode and not test_input_buffer_initialization' \
  tests/unit tests/functional

 
%files -f %{pyproject_files}
%license LICENSE.txt
%doc README.rst
%{_bindir}/aws
%{_bindir}/aws_completer
%{bash_completions_dir}/aws
%{zsh_completions_dir}/_awscli
