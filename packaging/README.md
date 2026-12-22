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

## Signed Debian feed

For Debian 12 with Python 3.11, curl, GnuPG and CA certificates installed. This independent repository publishes an architecture-independent package. The signing key is scoped to this feed. Check the fingerprint before adding the source. Stop if it does not match.

```sh
(
set -eu
base=https://poyeshsoftware.github.io/tempo-tables/apt/
key=$(mktemp)
trap 'rm -f "$key"' EXIT
curl -fsSL "${base}tempo.gpg" -o "$key"
test "$(gpg --show-keys --with-colons "$key" | awk -F: '/^fpr:/{print $10;exit}')" = 482C4C0B564A883731BA0E36EF94CA03807A9132
sudo install -Dm644 "$key" /etc/apt/keyrings/tempo.gpg
echo "deb [signed-by=/etc/apt/keyrings/tempo.gpg] $base ./" | sudo tee /etc/apt/sources.list.d/tempo-tables.list
sudo apt-get update
sudo apt-get install tempo-tables
tempo-tables chess e5 e4 e7
)
```

Expected result is a draw when White starts and a win for White when Black starts. To undo, remove the package with apt, then remove the tempo-tables.list and tempo.gpg files above. Run apt-get update again.

## Containers and RPMs

[Docker Hub](https://hub.docker.com/r/payamprivate/tempo-tables) offers ARM64 and AMD64. The image runs as UID 65534. No inbound port, writable volume or network is required. Pass a CSV on stdin to process an entire list without mounting your working directory.

```sh
docker run --rm --network none --read-only payamprivate/tempo-tables:1.0.0 chess e5 e4 e7
docker run --rm --network none --read-only -i payamprivate/tempo-tables:1.0.0 batch < examples/races.csv
```

For reproducible runs replace the version tag with `@sha256:20e8b22693ac08ed61697ace1131611852f3a25d73d3a0667415ce48c69ebe30` after the image name. For Tumbleweed see the [source and build logs](https://build.opensuse.org/package/show/home:poyeshsoftware/tempo-tables) and the [noarch packages](https://download.opensuse.org/repositories/home:/poyeshsoftware/openSUSE_Tumbleweed/noarch/). This is a personal build project. Check the source before trusting any third-party RPM repository.

## Fedora downloads

The personal Open Build Service project publishes separate repositories for [Fedora 44](https://download.opensuse.org/repositories/home:/poyeshsoftware/Fedora_44/noarch/) and [Fedora 45](https://download.opensuse.org/repositories/home:/poyeshsoftware/Fedora_45/noarch/). Select the noarch RPM for your release. Check the [project and signing keys](https://build.opensuse.org/project/show/home:poyeshsoftware) before trusting a package. Once you trust the project key, verify the downloaded RPM with `rpm -K` and install the local file with DNF. No COPR subscription is needed.

After installation, run `tempo-tables race 3,0,0,0,0,0 3,0,0,0,0,0`. The two probabilities should be approximately 0.8611 and 0.1389. Both refer to the first board. The order of play decides ties.

## Ubuntu 24.04

Follow [the Noble build](https://launchpad.net/~poyeshsoftware/+archive/ubuntu/tempo-tables/+build/34744314) and check the [personal archive package list](https://launchpad.net/~poyeshsoftware/+archive/ubuntu/tempo-tables/+packages) for a published binary before adding the PPA. Use only one package source for Tempo Tables to keep upgrades predictable.
