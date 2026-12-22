# DarkCube OS 10 — kickstart для ВМ (qcow2, макс. совместимость)
# livemedia-creator --make-disk --ks vm.ks
# BIOS + UEFI, virtio, cloud-init, sshd
lang en_US.UTF-8
shutdown
keyboard us
timezone UTC --utc
# разметку делает anaconda (--image) — здесь не указываем
rootpw --plaintext darkcube

network --bootproto=dhcp --device=link --activate --onboot=on
firewall --enabled --service=ssh
selinux --enforcing
services --enabled=sshd,chronyd,NetworkManager


# в репозитории (BaseOS/AppStream)
zerombr
clearpart --all --initlabel --disklabel=gpt
part biosboot --fstype=biosboot --size=1
part /boot/efi --fstype=efi --size=512
part /boot --fstype=ext4 --size=1024
# swap убран (конфликт с --image install)
part / --fstype=xfs --size=6144 --grow

url --url="http://10.0.2.2:8000/rpm/10/composite/"

%packages
kernel
kernel-core
systemd
systemd-udev
dracut
dracut-live
dracut-config-generic
bash
coreutils
dnf
shadow-utils
ca-certificates
openssh-server
cloud-init
chrony
firewalld
tuned
grub2-efi-x64
shim-x64
grub2-tools
e2fsprogs
xfsprogs
parted
lvm2
NetworkManager
vim-minimal
sudo
darkcube-release
darkcube-logos
%end

# cloud-init: стандартный пользователь (пароль меняется при первом входе)
