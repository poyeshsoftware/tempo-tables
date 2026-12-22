Name: tempo-tables
Version: 1.0.0
Release: 1%{?dist}
Summary: Compare move order in bear-off races and chess pawn endings
License: MIT
URL: https://github.com/poyeshsoftware/tempo-tables
Source0: https://github.com/poyeshsoftware/tempo-tables/releases/download/v%{version}/%{name}-%{version}.tar.gz
BuildArch: noarch
BuildRequires: python3 >= 3.10
Requires: python3 >= 3.10

%description
Offline race calculator and king-and-pawn tablebase with JSON results,
a streaming CSV interface and worked examples. All inputs are local.

%prep
%setup -q

%build
# Tables are architecture-independent, precomputed data.

%install
install -Dm755 packaging/tempo-tables %{buildroot}%{_bindir}/tempo-tables
install -Dm644 packaging/tempo-tables.1 %{buildroot}%{_mandir}/man1/tempo-tables.1
install -Dm644 tempo.py %{buildroot}%{_datadir}/tempo-tables/tempo.py
install -d %{buildroot}%{_datadir}/tempo-tables/site
install -m644 site/*.bin %{buildroot}%{_datadir}/tempo-tables/site/

%check
python3 -B -m unittest discover -s tests

%files
%license LICENSE
%doc README.md examples/races.csv
%{_bindir}/tempo-tables
%{_datadir}/tempo-tables/
%{_mandir}/man1/tempo-tables.1*
