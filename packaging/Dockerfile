FROM debian:bookworm-slim
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends python3 rpm dpkg-dev fakeroot debhelper build-essential && rm -rf /var/lib/apt/lists/*
