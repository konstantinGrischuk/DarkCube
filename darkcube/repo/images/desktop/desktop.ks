# DarkCube OS 10 — kickstart для десктопной редакции (ISO, GUI-установка)
# livemedia-creator --make-iso --ks desktop.ks
lang en_US.UTF-8
keyboard us
timezone UTC --utc
rootpw --plaintext darkcube

network --bootproto=dhcp --device=link --activate --onboot=on
firewall --enabled --service=ssh
selinux --enforcing
services --enabled=sshd,chronyd,NetworkManager,gdm
bootloader --append="console=tty0" --location=mbr --timeout=5

zerombr
clearpart --all --initlabel
part /boot --fstype=ext4 --size=1024
part / --fstype=xfs --size=8192 --grow
part swap --size=2048

url --url="file:///home/user/PycharmProjects/DarkCube/storage/dcrepo-data/trees/rpm/10/composite"

%packages
kernel
openssh-server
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
NetworkManager
vim-minimal
sudo
tmux
gnome-shell
gnome-session
gdm
nautilus
gnome-control-center
grub2-efi-x64
grub2-efi-x64-cdboot
grub2-pc
grub2-pc-modules
grub2-efi-x64-modules
shim-x64
grub2-tools
efibootmgr
e2fsprogs
xfsprogs
parted
lvm2
darkcube-release
darkcube-logos
%end

%post --erroronfail
echo "darkcube" > /etc/hostname
systemctl set-default graphical.target
%end
