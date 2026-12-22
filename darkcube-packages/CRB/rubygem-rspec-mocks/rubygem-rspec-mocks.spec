%global	majorver	3.13.0
%global	rpmminorver	.%(echo %preminorver | sed -e 's|^\\.\\.*||')
%global	fullver	%{majorver}%{?preminorver}

%global	baserelease	3

%global	gem_name	rspec-mocks

%bcond_with bootstrap

%undefine __brp_mangle_shebangs

Summary:	RSpec's 'test double' framework (mocks and stubs)
Name:		rubygem-%{gem_name}
Version:	%{majorver}
Release:	%{?preminorver:0.}%{baserelease}%{?preminorver:%{rpmminorver}}%{?dist}

License:	MIT
URL:		http://github.com/rspec/rspec-mocks
Source0:	https://rubygems.org/gems/%{gem_name}-%{fullver}.gem
Source1:	rubygem-%{gem_name}-%{version}-full.tar.gz
Source2:	rspec-related-create-full-tarball.sh
Patch1:    rubygem-rspec-mocks-3.12.0-display_keyword_hashes.patch
Patch2:    rubygem-rspec-mocks-3.12.0-display_keyword_hashes-additional.patch

BuildRequires:	rubygems-devel
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
%if %{without bootstrap}
BuildRequires:	rubygem(rspec)
BuildRequires:	rubygem(thread_order)
BuildRequires:	rubygem(rake)
%if %{undefined rhel}
BuildRequires:	rubygem(aruba)
BuildRequires:	rubygem(cucumber)
BuildRequires:	rubygem(minitest)
%endif
BuildRequires:	git
%endif
BuildArch:	noarch

%description
rspec-mocks provides a test-double framework for rspec including support
for method stubs, fakes, and message expectations.

%package	doc
Summary:	Documentation for %{name}
Requires:	%{name} = %{version}-%{release}

%description	doc
This package contains documentation for %{name}.

%prep
gem unpack %{SOURCE0}

%setup -q -D -T -n  %{gem_name}-%{version} -b 1
%if 0%{?fedora} && 0%{?fedora} <= 37
%patch1 -p1 -R
%patch2 -p1 -R
%endif

sed -i cucumber.yml -e "s|~@wip|not @wip|"
sed -i features/support/disallow_certain_apis.rb -e "s|~@allow-old-syntax|not @allow-old-syntax|"

gem specification %{SOURCE0} -l --ruby > %{gem_name}.gemspec

%build
gem build %{gem_name}.gemspec
%gem_install

%install
mkdir -p %{buildroot}%{gem_dir}
cp -a .%{gem_dir}/* \
	%{buildroot}%{gem_dir}/

rm -f %{buildroot}%{gem_instdir}/{.document,.yardopts}

%check
%if %{with bootstrap}
exit 0
%endif

%if %{defined rhel}
echo -n > spec/integration/rails_support_spec.rb
echo -n > spec/support/aruba.rb
%else
sed -i spec/integration/rails_support_spec.rb \
	-e 's|bundle exec rspec|rspec|'
%endif

LANG=C.UTF-8
export RUBYLIB=$(pwd)/lib
rspec spec/

%if 0%{?rhel}
exit 0
%endif
export CUCUMBER_PUBLISH_QUIET=true
cucumber

%files
%dir	%{gem_instdir}

%license	%{gem_instdir}/LICENSE.md
%doc	%{gem_instdir}/Changelog.md
%doc	%{gem_instdir}/README.md

%{gem_instdir}/lib/

%exclude	%{gem_cache}
%{gem_spec}

%files	doc
%{gem_docdir}
