#!/bin/sh
# Inside an isolated Linux environment with dpkg-dev, debhelper, rpm and Python.
set -eu
mkdir -p /tmp/rpmbuild/SOURCES /tmp/deb
cd /tmp/deb
cp /out/tempo-tables-1.0.0.tar.gz tempo-tables_1.0.0.orig.tar.gz
cp /out/tempo-tables-1.0.0.tar.gz /tmp/rpmbuild/SOURCES/
tar -xzf tempo-tables_1.0.0.orig.tar.gz
cd tempo-tables-1.0.0
cp -R packaging/debian .
dpkg-buildpackage -us -uc
dpkg -i ../*.deb
tempo-tables chess e5 e4 e7 | grep '"white_first": "draw"'
tempo-tables batch < examples/races.csv | grep '"mean_a": 7.59'
python3 -c 'import sys; assert sys.version_info >= (3,10)'
# Debian records Python in dpkg, outside the local RPM database.
rpmbuild --nodeps --define '_topdir /tmp/rpmbuild' -ba packaging/tempo-tables.spec
cp ../*.deb ../*.dsc ../*.tar.* /tmp/rpmbuild/RPMS/noarch/*.rpm /tmp/rpmbuild/SRPMS/*.rpm /out/
