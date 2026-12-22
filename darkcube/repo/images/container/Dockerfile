# DarkCube OS 10 — контейнерный образ.
# Собирается: dnf --installroot (пакеты из editions.json) -> rootfs.tar.gz
# -> podman build (FROM scratch + ADD rootfs) -> podman save (OCI tar).
FROM scratch
ADD rootfs.tar.gz /
ENV LANG=C.UTF-8
ENV DISTRO=DarkCube
LABEL org.opencontainers.image.title="DarkCube OS" \
      org.opencontainers.image.version="10" \
      org.opencontainers.image.vendor="DarkCube Project"
CMD ["/bin/bash"]
