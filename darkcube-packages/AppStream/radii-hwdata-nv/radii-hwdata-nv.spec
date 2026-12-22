
Name:           radii-hwdata-nv
Version:        0.62.71.10
Release:        1%{?dist}
Summary:        Hardware database for NVIDIA GPU chips
License:        MIT
URL:            https://github.com/mizdebsk/radii-hwdata-nv
BuildArch:      noarch

Source:         https://github.com/mizdebsk/radii-hwdata-nv/releases/download/%{version}/radii-hwdata-nv-%{version}.tar.gz

BuildRequires:  jq
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%description
Hardware database for NVIDIA GPU chips.

%prep
%autosetup -p1

%install
install -d -m 755 %{buildroot}%{_datadir}/%{name}/
install -p -m 644 hwdata-nv.json %{buildroot}%{_datadir}/%{name}/hwdata-nv.json

%check
jq empty %{buildroot}%{_datadir}/%{name}/hwdata-nv.json

%files
%{_datadir}/%{name}
%license LICENSE
%doc README.md
