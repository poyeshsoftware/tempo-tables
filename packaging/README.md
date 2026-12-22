# Linux builds

The portable command needs Python 3.10 or later. These packages contain the CLI, manual and data files. They use no background process, remote updates or post-install network requests. Direct release downloads are independent builds. No distribution endorsement is implied.

From a clean source checkout, generate a source archive and build in a disposable Debian 12 container. Install python3, dpkg-dev, debhelper, fakeroot and rpm in the image first.

```sh
docker build -t tempo-package-tools - < packaging/Dockerfile
mkdir -p build
git archive --prefix=tempo-tables-1.0.0/ --format=tar.gz HEAD > build/tempo-tables-1.0.0.tar.gz
docker run --rm --network none -v "$PWD/build:/out" -v "$PWD/packaging:/scripts:ro" tempo-package-tools sh /scripts/build-linux.sh
```

Install the downloaded .deb with apt or the noarch RPM with your distribution's package manager after reviewing the source and comparing checksums. These standalone artifacts are unsigned. For local testing, use a temporary container. Run `tempo-tables chess e5 e4 e7` and expect draw, win in that order. Run `man tempo-tables` for the batch format.
