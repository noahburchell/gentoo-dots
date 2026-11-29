# gentoo-dots

configuration for lychee, a gentoo amd64 desktop on ninit, sway and btrfs

## layout

- `gentoo/portage` is `/etc/portage` without `gnupg`
- `gentoo/world` is `/var/lib/portage/world`
- `gentoo/kernel` holds the kernel config, built with clang
- `gentoo/selections` lists the profile, the eselect choices and the timezone
- `gentoo/flatpak` and `gentoo/cargo` list the packages installed outside portage
- `home` maps to `/home/noah`, `home/.mozilla/firefox/PROFILE` is the firefox profile directory
- `system` maps to `/`

the files carry no comments. kconfig files write `# CONFIG_X is not set` as `CONFIG_X=n`, which kconfig reads the same way
`#%` lines in `system/etc/ninit.d` are ninit directives, and the `#define` lines in the ipxe savedconfig are preprocessor directives

## restore

1. boot an install medium, create the btrfs subvolumes `@` and `@home` and the esp as in `system/etc/fstab`, unpack a hardened stage3
2. copy `gentoo/portage` to `/etc/portage` with its `make.profile` link
3. `emerge-webrsync`, `emerge -1 dev-vcs/git`, `emerge --sync`, `getuto`
4. copy `gentoo/world` to `/var/lib/portage/world`, then `emerge -uDN @world`
5. copy `system` to `/` as root, then `locale-gen` and `env-update`
6. apply the eselect choices in `gentoo/selections`
7. `useradd -m -s /usr/bin/bash -G wheel,audio,render,kvm,usb,seat,portage,plugdev,pipewire,power noah`, copy `home` to `/home/noah`
8. unpack linux 7.3.6 to `/usr/src/linux-7.3.6`, copy `gentoo/kernel/config-7.3.6-lychee` to `.config`, then
   `make LLVM=1 olddefconfig all modules_install install`
9. install systemd-boot to the esp with `bootctl install` from the install medium, set the root partuuid in `system/boot/loader/entries/gentoo.conf`
10. `flatpak install` each line of `gentoo/flatpak`, `cargo install --git` each line of `gentoo/cargo`

`/etc/kernel/postinst.d/95-switch-kernel.install` points the loader entry at the new kernel, removes the old kernels from `/boot` and `/lib/modules`,
and repoints `/usr/src/linux`

## not included

- secrets: `~/.ssh`, `~/.keys`, `~/.config/otp`, `~/.gnupg`, `~/.authinfo.gpg`, `/etc/portage/gnupg`, the `/etc/ssh` host keys, `/etc/shadow`, `/boot/loader/keys`
- builds in `/usr/local`: whisper.cpp with parakeet, stockfish, lavat, genpass, the whisper models in `/usr/local/share/whisper`
- fonts: adwaita, anthropic, cascadia, ibm vga, iosevka and liberation in `~/.local/share/fonts`, apple color emoji in `/usr/local/share/fonts/a`
- emacs packages, which package.el installs from `package-selected-packages` in `custom.el`
- application state: steam, waydroid, games, discord, proton mail bridge, the quod libet library, darktable

## license

cc0 1.0, see `LICENSE`

exceptions:

- `system/etc/zsh/zshrc` is from grml-zsh-config, gpl v2
- `home/Scripts/bemoji` is bemoji 0.4.0 under its upstream license
- `home/.config/emacs/lisp/simpc-mode.el` is simpc-mode by alexey kutepov, mit, with the indent step set to `tab-width`
- `home/.local/share/themes/dark-plus/gtk-3.0` derives from the gtk adwaita stylesheet, lgpl 2.1 or later
