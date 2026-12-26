FROM ubuntu:26.04
ENV DEBIAN_FRONTEND=noninteractive
RUN sed -i 's/^Types: deb$/Types: deb deb-src/' /etc/apt/sources.list.d/ubuntu.sources \
 && apt-get update \
 && apt-get install -y --no-install-recommends build-essential cmake ninja-build git pkg-config ccache \
 && apt-get build-dep -y kicad \
 && apt-get install -y --no-install-recommends libprotobuf-dev protobuf-compiler libnng-dev \
    libgit2-dev libsecret-1-dev libzstd-dev libpoppler-glib-dev libboost-test-dev \
    libcurl4-openssl-dev libspnav-dev libgtk-3-dev libglm-dev libngspice0-dev \
    libocct-data-exchange-dev libocct-draw-dev libharfbuzz-dev libfontconfig-dev \
    unixodbc-dev libwxgtk3.2-dev libwxgtk-webview3.2-dev swig python3-dev \
    python3-wxgtk4.0 xvfb \
 && rm -rf /var/lib/apt/lists/*
