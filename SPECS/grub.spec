%global package_speccommit 41135ff309bc7091fd8f335637427dc79395b6a6
%global usver 2.06
%global xsver 4.0.5
%global xsrel %{xsver}%{?xscount}%{?xshash}
# This package calls binutils components directly and would need to pass
# in flags to enable the LTO plugins
# Disable LTO
%global _lto_cflags %{nil}

%undefine _hardened_build

%global package_srccommit grub-2.06

# Modules always contain just 32-bit code
%define _libdir %{_exec_prefix}/lib

# 64bit intel machines use 32bit boot loader
# (We cannot just redefine _target_cpu, as we'd get i386.rpm packages then)
%ifarch x86_64
%define _target_platform i386-%{_vendor}-%{_target_os}%{?_gnu}
%endif
# sparc is always compiled 64 bit
%ifarch %{sparc}
%define _target_platform sparc64-%{_vendor}-%{_target_os}%{?_gnu}
%endif

%if ! 0%{?efi:1}

%global efiarchs x86_64

%ifarch %{ix86}
%global grubefiarch i386-efi
%global grubefiname grubia32.efi
%global grubeficdname gcdia32.efi
%endif
%ifarch x86_64
%global grubefiarch %{_arch}-efi
%global grubefiname grubx64.efi
%global grubeficdname gcdx64.efi
%endif

%global grubefibootname BOOTX64.EFI

%global efidir xenserver
%global efibootdir BOOT

%endif

%undefine _missing_build_ids_terminate_build

# submodule gnulib
%define gnulib_cset d271f868a8df9bbec29049d01e056481b7a1a263
%define gnulib_path gnulib

Name:           grub
Epoch:          1
Version:        2.06
Release: %{?xsrel}.2.0.XCPNG3576.2%{?dist}
Summary:        Bootloader with support for Linux, Multiboot and more

Group:          System Environment/Base
License:        GPLv3+
URL:            http://www.gnu.org/software/grub/
Obsoletes:      grub < 1:0.98
Source0: grub-2.06.tar.gz
Source1: gnulib.tar.gz
Source2: grub-xen-host-bootstrap.cfg
Source3: grub-xen-host.cfg
Patch0: 0001-mm-Document-GRUB-internal-memory-management-structur.patch
Patch1: 0002-mm-Clarify-grub_real_malloc.patch
Patch2: 0003-mm-grub_real_malloc-Make-small-allocs-comment-match-.patch
Patch3: 0004-mm-Document-grub_free.patch
Patch4: 0005-mm-Document-grub_mm_init_region.patch
Patch5: 0001-mm-Assert-that-we-preserve-header-vs-region-alignmen.patch
Patch6: 0002-mm-When-adding-a-region-merge-with-region-after-as-w.patch
Patch7: 0003-mm-Debug-support-for-region-operations.patch
Patch8: 0004-mm-Drop-unused-unloading-of-modules-on-OOM.patch
Patch9: 0005-mm-Allow-dynamically-requesting-additional-memory-re.patch
Patch10: 0006-kern-efi-mm-Always-request-a-fixed-number-of-pages-o.patch
Patch11: 0007-kern-efi-mm-Extract-function-to-add-memory-regions.patch
Patch12: 0008-kern-efi-mm-Pass-up-errors-from-add_memory_regions.patch
Patch13: 0009-kern-efi-mm-Implement-runtime-addition-of-pages.patch
Patch14: 0001-efi-Increase-default-memory-allocation-to-32-MiB.patch
Patch15: 0001-kern-efi-mm-Detect-calls-to-grub_efi_drop_alloc-with.patch
Patch16: 0001-lib-relocator-Always-enforce-the-requested-alignment.patch
Patch17: 0001-kern-efi-mm-Fix-use-after-free-in-finish-boot-servic.patch
Patch18: 0002-kern-efi-mm-Change-grub_efi_mm_add_regions-to-keep-t.patch
Patch19: 0003-kern-efi-mm-Change-grub_efi_allocate_pages_real-to-c.patch
Patch20: 0005-kern-efi-mm-Reset-grub_mm_add_region_fn-after-ExitBo.patch
Patch21: wait-before-drain.patch

# XCP-ng patches
Patch1001: 0001-net-ethernet-Fix-VLAN-networking-on-little-endian-sy.patch
Patch1002: 0002-net-net-Add-vlan-information-to-net_ls_addr-output.patch
Patch1003: 0003-net-net-Add-net_set_vlan-command.patch
Patch1004: 0004-kern-efi-efi-Print-VLAN-info-in-EFI-device-path.patch
Patch1005: 0005-net-drivers-efi-efinet-Configure-VLAN-from-UEFI-devi.patch
# Backports from upstream GRUB 2.14+: zstd io filter, so the x86_64-xen
# image can load zstd-compressed kernels (e.g. Debian 13)
Patch1006: io-zstdio-Implement-zstdio-decompression.patch
Patch1007: io-Fix-filename-leak-in-the-decompressor-close-funct.patch
Patch1008: io-zstdio-Fix-heap-overrun-of-the-decompression-buff.patch
# Backports from upstream GRUB 2.12: let the ext2 driver read ext4 filesystems
# made by recent mkfs (e.g. Debian 13 enables metadata_csum_seed)
Patch1009: fs-ext2-Ignore-checksum-seed-incompat-feature.patch
Patch1010: fs-ext2-Ignore-the-large_dir-incompat-feature.patch

BuildRequires:  devtoolset-10-gcc
BuildRequires:  flex bison binutils python
BuildRequires:  ncurses-devel xz-devel
BuildRequires:  libusb-devel
%ifarch %{sparc} x86_64
# sparc builds need 64 bit glibc-devel - also for 32 bit userland
BuildRequires:  %{_exec_prefix}/lib64/crt1.o glibc-static
%else
# ppc64 builds need the ppc crt1.o
BuildRequires:  %{_exec_prefix}/lib/crt1.o glibc-static
%endif
BuildRequires:  autoconf automake device-mapper-devel
BuildRequires:  gettext-devel git
BuildRequires:  texinfo
BuildRequires:  help2man
%{?_cov_buildrequires}

Requires:       gettext os-prober which file
Requires:       %{name}-tools = %{epoch}:%{version}-%{release}
Requires(pre):  dracut
Requires(post): dracut

ExcludeArch:    s390 s390x %{arm}
Obsoletes:      grub2 <= 2.00-20%{?dist}

%description
The GRand Unified Bootloader (GRUB) is a highly configurable and customizable
bootloader with modular architecture.  It support rich varietyof kernel formats,
file systems, computer architectures and hardware devices.  This subpackage
provides support for PC BIOS systems.

%ifarch %{efiarchs}
%package efi
Summary:        GRUB for EFI systems.
Group:          System Environment/Base
Requires:       %{name}-tools = %{epoch}:%{version}-%{release}
Obsoletes:      grub2-efi <= 2.00-20%{?dist}

%description efi
The GRand Unified Bootloader (GRUB) is a highly configurable and customizable
bootloader with modular architecture.  It support rich varietyof kernel formats,
file systems, computer architectures and hardware devices.  This subpackage
provides support for EFI systems.
%endif

%package xen-host
Summary:        GRUB image booted as PV-kernel by PV and pv-in-pvh guests
Group:          System Environment/Base

%description xen-host
GRUB built for the Xen PV platform (x86_64-xen), installed in dom0 as
/var/lib/xcp/guest/grub-x86_64-xen.bin. Set it as a VM's PV-kernel (with an
empty PV-bootloader) to boot a PV or pv-in-pvh guest: it runs inside the
guest, chainloads /boot/xen/pvboot-x86_64.elf if the guest has one, else
reads the guest's grub.cfg (grub/ or grub2/) or GRUB legacy menu.lst.
Unlike pygrub, dom0 never parses the guest's disk.

%package tools
Summary:        Support tools for GRUB.
Group:          System Environment/Base
Requires:       gettext os-prober which file system-logos

%description tools
The GRand Unified Bootloader (GRUB) is a highly configurable and customizable
bootloader with modular architecture.  It support rich varietyof kernel formats,
file systems, computer architectures and hardware devices.  This subpackage
provides tools for support of all platforms.

%prep
%autosetup -p1
tar -zxf %{SOURCE1}
mkdir ../%{name}-efi-%{version}
cp -a . ../%{name}-efi-%{version}
%{?_cov_prepare}

%build
. /opt/rh/devtoolset-10/enable

%ifarch %{efiarchs}
pushd ../%{name}-efi-%{version}
./bootstrap
%configure \
    CFLAGS="$(echo $RPM_OPT_FLAGS | sed \
        -e 's/-O. /-Os /g' \
        -e 's/-fstack-protector[[:alpha:]-]\+//g' \
        -e 's/-fstack-protector//g' \
        -e 's/--param=ssp-buffer-size=4//g' \
        -e 's/-mregparm=3/-mregparm=4/g' \
        -e 's/-fexceptions//g' \
        -e 's/-fasynchronous-unwind-tables//g' \
        -e 's/-m64//g' \
        -e 's/-fcf-protection//g' \
        -e 's/^/ -fno-strict-aliasing /' \
        -e 's/^/ -fno-stack-protector /' \
                )"                                              \
    TARGET_LDFLAGS=-static \
        --with-platform=efi \
    --with-grubdir=%{name} \
        --program-transform-name=s,grub,%{name}, \
    --disable-grub-mount \
    --disable-werror
%{?_cov_wrap} make %{?_smp_mflags}

GRUB_MODULES="all_video boot btrfs cat chain configfile echo efifwsetup \
        efinet ext2 fat font gfxmenu gfxterm gzio halt hfsplus http iso9660 \
        jpeg linux loadenv lsefimmap lsmmap lvm minicmd normal part_apple part_msdos \
        part_gpt password_pbkdf2 png reboot search search_fs_uuid \
        search_fs_file search_label serial sleep test video xfs \
        mdraid09 mdraid1x multiboot2 multiboot tftp"
./grub-mkimage -O %{grubefiarch} -o %{grubeficdname} -p /EFI/BOOT \
        -d grub-core ${GRUB_MODULES}
./grub-mkimage -O %{grubefiarch} -o %{grubefiname} -p /EFI/%{efidir} \
        -d grub-core ${GRUB_MODULES}
popd
%endif

./bootstrap

# Xen PV platform, built out of tree. Must run before the in-tree configure:
# GRUB refuses out-of-tree builds once the source tree is configured.
mkdir build-xen
pushd build-xen
# rpm's LDFLAGS would be appended to the xen kernel.exec link, and a
# build-id note lands inside .bss ("section .note.gnu.build-id ... overlaps
# section .bss"): drop them for this build.
../configure \
    CFLAGS="$(echo $RPM_OPT_FLAGS | sed \
        -e 's/-O. /-Os /g' \
        -e 's/-fstack-protector[[:alpha:]-]\+//g' \
        -e 's/-fstack-protector//g' \
        -e 's/--param=ssp-buffer-size=4//g' \
        -e 's/-mregparm=3/-mregparm=4/g' \
        -e 's/-fexceptions//g' \
        -e 's/-fasynchronous-unwind-tables//g' \
        -e 's/-m64//g' \
        -e 's/-fcf-protection//g' \
        -e 's/^/ -fno-strict-aliasing /' \
        -e 's/^/ -fno-stack-protector /' \
                )" \
    LDFLAGS= \
    TARGET_LDFLAGS="-static -Wl,--build-id=none" \
    --target=x86_64 \
    --with-platform=xen \
    --disable-grub-mount \
    --disable-werror
make %{?_smp_mflags}
mkdir memdisk
install -m 644 %{SOURCE3} memdisk/grub.cfg
tar -cf memdisk.tar -C memdisk grub.cfg
# Embed every module, like Debian's grub-xen-host: the image has no /boot to
# load modules from.
./grub-mkimage -O x86_64-xen -d grub-core -o grub-x86_64-xen.bin \
    -c %{SOURCE2} -m memdisk.tar -p '(memdisk)' \
    $(cd grub-core && ls *.mod | sed 's/\.mod$//')
popd

# -static is needed so that autoconf script is able to link
# test that looks for _start symbol on 64 bit platforms
%ifarch %{sparc} ppc ppc64
%define platform ieee1275
%else
%define platform pc
%endif
%configure \
    CFLAGS="$(echo $RPM_OPT_FLAGS | sed \
        -e 's/-O. /-Os /g' \
        -e 's/-fstack-protector[[:alpha:]-]\+//g' \
        -e 's/-fstack-protector//g' \
        -e 's/--param=ssp-buffer-size=4//g' \
        -e 's/-mregparm=3/-mregparm=4/g' \
        -e 's/-fexceptions//g' \
        -e 's/-m64//g' \
        -e 's/-fasynchronous-unwind-tables//g' \
        -e 's/-mcpu=power7/-mcpu=power6/g' \
        -e 's/-fcf-protection//g' \
        -e 's/^/ -fno-strict-aliasing /' )" \
    TARGET_LDFLAGS=-static \
        --with-platform=%{platform} \
    --with-grubdir=%{name} \
        --program-transform-name=s,grub,%{name}, \
    --enable-man-pages \
    --disable-grub-mount \
    --disable-werror
%{?_cov_wrap} make %{?_smp_mflags}

sed -i -e 's,(grub),(%{name}),g' \
    -e 's,grub.info,%{name}.info,g' \
    -e 's,\* GRUB:,* GRUB2:,g' \
    -e 's,/boot/grub/,/boot/%{name}/,g' \
    -e 's,\([^-]\)grub-\([a-z]\),\1%{name}-\2,g' \
    docs/grub.info
sed -i -e 's,grub-dev,%{name}-dev,g' docs/grub-dev.info

/usr/bin/makeinfo --html --no-split -I docs -o grub-dev.html docs/grub-dev.texi
/usr/bin/makeinfo --html --no-split -I docs -o grub.html docs/grub.texi
sed -i    -e 's,/boot/grub/,/boot/%{name}/,g' \
    -e 's,\([^-]\)grub-\([a-z]\),\1%{name}-\2,g' \
    grub.html

%install
set -e
rm -fr $RPM_BUILD_ROOT

%ifarch %{efiarchs}
pushd ../%{name}-efi-%{version}
make DESTDIR=$RPM_BUILD_ROOT install
find $RPM_BUILD_ROOT -iname "*.module" -exec chmod a-x {} \;

# Ghost config file
install -m 755 -d $RPM_BUILD_ROOT/boot/efi/EFI/%{efidir}/
touch $RPM_BUILD_ROOT/boot/efi/EFI/%{efidir}/grub.cfg
ln -s ../boot/efi/EFI/%{efidir}/grub.cfg $RPM_BUILD_ROOT%{_sysconfdir}/%{name}-efi.cfg

# Install ELF files modules and images were created from into
# the shadow root, where debuginfo generator will grab them from
find $RPM_BUILD_ROOT -name '*.mod' -o -name '*.img' |
while read MODULE
do
        BASE=$(echo $MODULE |sed -r "s,.*/([^/]*)\.(mod|img),\1,")
        # Symbols from .img files are in .exec files, while .mod
        # modules store symbols in .elf. This is just because we
        # have both boot.img and boot.mod ...
        EXT=$(echo $MODULE |grep -q '.mod' && echo '.elf' || echo '.exec')
        TGT=$(echo $MODULE |sed "s,$RPM_BUILD_ROOT,.debugroot,")
#        install -m 755 -D $BASE$EXT $TGT
done
install -m 755 %{grubefiname} $RPM_BUILD_ROOT/boot/efi/EFI/%{efidir}/%{grubefiname}
install -m 755 %{grubeficdname} $RPM_BUILD_ROOT/boot/efi/EFI/%{efidir}/%{grubeficdname}
# XCP-ng: Add fallback for when all boot entries fail
# (buggy UEFI implementation, NVRAM error, user error in configuring boot entries, etc... could all cause this)
# It's a copy of grubx64.efi so the binary will still look at its cfg file in `EFI/xenserver`
mkdir -p $RPM_BUILD_ROOT/boot/efi/EFI/%{efibootdir}/
install -m 755 %{grubefiname} $RPM_BUILD_ROOT/boot/efi/EFI/%{efibootdir}/%{grubefibootname}
popd
%endif

make DESTDIR=$RPM_BUILD_ROOT install

# Ghost config file
install -d $RPM_BUILD_ROOT/boot/%{name}
touch $RPM_BUILD_ROOT/boot/%{name}/grub.cfg
ln -s ../boot/%{name}/grub.cfg $RPM_BUILD_ROOT%{_sysconfdir}/%{name}.cfg

# Install ELF files modules and images were created from into
# the shadow root, where debuginfo generator will grab them from
find $RPM_BUILD_ROOT -name '*.mod' -o -name '*.img' |
while read MODULE
do
        BASE=$(echo $MODULE |sed -r "s,.*/([^/]*)\.(mod|img),\1,")
        # Symbols from .img files are in .exec files, while .mod
        # modules store symbols in .elf. This is just because we
        # have both boot.img and boot.mod ...
        EXT=$(echo $MODULE |grep -q '.mod' && echo '.elf' || echo '.exec')
        TGT=$(echo $MODULE |sed "s,$RPM_BUILD_ROOT,.debugroot,")
#        install -m 755 -D $BASE$EXT $TGT
done

rm $RPM_BUILD_ROOT%{_infodir}/dir

# Defaults
mkdir ${RPM_BUILD_ROOT}%{_sysconfdir}/default
touch ${RPM_BUILD_ROOT}%{_sysconfdir}/default/grub
mkdir ${RPM_BUILD_ROOT}%{_sysconfdir}/sysconfig
ln -sf %{_sysconfdir}/default/grub \
    ${RPM_BUILD_ROOT}%{_sysconfdir}/sysconfig/grub

# Make selinux happy with exec stack binaries.
mkdir ${RPM_BUILD_ROOT}%{_sysconfdir}/prelink.conf.d/
cat << EOF > ${RPM_BUILD_ROOT}%{_sysconfdir}/prelink.conf.d/grub2.conf
# these have execstack, and break under selinux
-b /usr/bin/grub2-script-check
-b /usr/bin/grub2-mkrelpath
-b /usr/bin/grub2-fstest
-b /usr/sbin/grub2-bios-setup
-b /usr/sbin/grub2-probe
-b /usr/sbin/grub2-sparc64-setup
EOF

# PV-GRUB2 image. xapi only accepts PV-kernel files whose real path is under
# /var/lib/xcp/guest/ (no symlink from elsewhere). Mode 0644 keeps brp-strip
# and find-debuginfo off it: a stripped image does not boot (Debian #1017944).
install -D -m 644 build-xen/grub-x86_64-xen.bin $RPM_BUILD_ROOT/var/lib/xcp/guest/grub-x86_64-xen.bin

%{?_cov_install}

%clean
rm -rf $RPM_BUILD_ROOT

%post
if [ "$1" = 1 ]; then
    /sbin/install-info --info-dir=%{_infodir} %{_infodir}/%{name}.info.gz || :
    /sbin/install-info --info-dir=%{_infodir} %{_infodir}/%{name}-dev.info.gz || :
fi

%triggerun -- grub2 < 1:1.99-4
# grub2 < 1.99-4 removed a number of essential files in postun. To fix upgrades
# from the affected grub2 packages, we first back up the files in triggerun and
# later restore them in triggerpostun.
# https://bugzilla.redhat.com/show_bug.cgi?id=735259

# Back up the files before uninstalling old grub2
mkdir -p /boot/grub2.tmp &&
mv -f /boot/grub2/*.mod \
      /boot/grub2/*.img \
      /boot/grub2/*.lst \
      /boot/grub2/device.map \
      /boot/grub2.tmp/ || :

%triggerpostun -- grub2 < 1:1.99-4
# ... and restore the files.
test ! -f /boot/grub2/device.map &&
test -d /boot/grub2.tmp &&
mv -f /boot/grub2.tmp/*.mod \
      /boot/grub2.tmp/*.img \
      /boot/grub2.tmp/*.lst \
      /boot/grub2.tmp/device.map \
      /boot/grub2/ &&
rm -r /boot/grub2.tmp/ || :

%preun
if [ "$1" = 0 ]; then
    /sbin/install-info --delete --info-dir=%{_infodir} %{_infodir}/%{name}.info.gz || :
    /sbin/install-info --delete --info-dir=%{_infodir} %{_infodir}/%{name}-dev.info.gz || :
fi

%files
%defattr(-,root,root,-)
%{_libdir}/grub/*-%{platform}/
%config(noreplace) %{_sysconfdir}/%{name}.cfg
%ghost %config(noreplace) /boot/%{name}/grub.cfg
%doc COPYING

%ifarch %{efiarchs}
%files efi
%defattr(-,root,root,-)
%{_libdir}/grub/%{grubefiarch}
%config(noreplace) %{_sysconfdir}/%{name}-efi.cfg
%dir /boot/efi/EFI/%{efidir}
%attr(0755,root,root) /boot/efi/EFI/%{efidir}/*.efi
%dir /boot/efi/EFI/%{efibootdir}
%attr(0755,root,root) /boot/efi/EFI/%{efibootdir}/%{grubefibootname}
%ghost %config(noreplace) /boot/efi/EFI/%{efidir}/grub.cfg
%doc COPYING
%endif

%files xen-host
%defattr(-,root,root,-)
%dir /var/lib/xcp/guest
/var/lib/xcp/guest/grub-x86_64-xen.bin
%doc COPYING

%files tools
%defattr(-,root,root,-)
%dir %{_libdir}/grub/
%dir %{_datarootdir}/grub/
%{_datarootdir}/grub/*
%{_sbindir}/%{name}-bios-setup
%{_sbindir}/%{name}-install
%{_sbindir}/%{name}-macbless
%{_sbindir}/%{name}-mkconfig
%{_sbindir}/%{name}-ofpathname
%{_sbindir}/%{name}-probe
%{_sbindir}/%{name}-reboot
%{_sbindir}/%{name}-set-default
%{_sbindir}/%{name}-sparc64-setup
%{_bindir}/%{name}-editenv
%{_bindir}/%{name}-file
%{_bindir}/%{name}-fstest
%{_bindir}/%{name}-glue-efi
%{_bindir}/%{name}-kbdcomp
%{_bindir}/%{name}-menulst2cfg
%{_bindir}/%{name}-mkimage
%{_bindir}/%{name}-mklayout
%{_bindir}/%{name}-mknetdir
%{_bindir}/%{name}-mkpasswd-pbkdf2
%{_bindir}/%{name}-mkrelpath
%ifnarch %{sparc}
%{_bindir}/%{name}-mkrescue
%endif
%{_bindir}/%{name}-mkstandalone
%{_bindir}/%{name}-render-label
%{_bindir}/%{name}-script-check
%{_bindir}/%{name}-syslinux2cfg
%{_sysconfdir}/bash_completion.d/grub
%{_sysconfdir}/prelink.conf.d/grub2.conf
%attr(0700,root,root) %dir %{_sysconfdir}/grub.d
%config %{_sysconfdir}/grub.d/??_*
%{_sysconfdir}/grub.d/README
%attr(0644,root,root) %ghost %config(noreplace) %{_sysconfdir}/default/grub
%{_sysconfdir}/sysconfig/grub
%dir /boot/%{name}
%{_infodir}/%{name}*
%doc COPYING INSTALL
%doc NEWS README
%doc THANKS TODO
%doc grub.html
%doc grub-dev.html docs/font_char_metrics.png
%{_mandir}/man1/*
%exclude %{_mandir}/man1/*syslinux2cfg.1*
%{_mandir}/man8/*

%{?_cov_results_package}

%changelog
* Fri Dec 11 2026 Baptiste Le Duc <baptiste.le-duc@vates.tech> - 2.06-4.0.5.2
- Add grub-xen-host subpackage: x86_64-xen PV-GRUB2 image in
  /var/lib/xcp/guest/grub-x86_64-xen.bin, to boot PV / pv-in-pvh guests
  as PV-kernel instead of pygrub
- Backport the upstream zstdio io filter (and two follow-up fixes) so
  grub-xen-host loads zstd-compressed kernels
- grub-xen-host: alias linux16/initrd16 to linux/initrd so RHEL 7 guest
  configs boot, as they do with pygrub
- Backport the upstream ext2 fixes ignoring the metadata_csum_seed and
  large_dir incompat features, so GRUB reads ext4 filesystems created by
  recent mkfs, e.g. Debian 13 guests booted by grub-xen-host

* Thu May 28 2026 Philippe Coval <philippe.coval@vates.tech> - 2.06-4.0.5,1
- Rebase on 2.06-4.0.5
- *** Upstream changelog ***
  * Fri Apr 17 2026 Ross Lagerwall <ross.lagerwall@citrix.com> - 2.06-4.0.5
  - CA-424431: Fix a rare out-of-memory error

  * Thu May 30 2024 Deli Zhang <deli.zhang@cloud.com> - 2.06-4.0.4
  - CP-46111: Remove build require freetype-devel

  * Thu Apr 11 2024 Frediano Ziglio <frediano.ziglio@cloud.com> - 2.06-4.0.3
  - CP-47745: compatibilities for XS9, optimize back some code

* Wed Sep 25 2024 Thierry Escande <thierry.escande@vates.tech> - 2.06-4.0.2.1
- Backport VLAN networking support for UEFI PXE boot

* Wed May 17 2023 Ross Lagerwall <ross.lagerwall@citrix.com> - 2.06-4.0.2
- HP-1153: always enforce requested allocation alignment

* Mon Feb 21 2022 Ross Lagerwall <ross.lagerwall@citrix.com> - 2.06-4.0.1
- CP-38416: Enable static analysis

* Fri Jul 02 2021 Igor Druzhinin <igor.druzhinin@citrix.com> - 2.06-4.0.0
- CP-37232: Updated Grub to 2.06

* Tue Jun 29 2021 Benjamin Reis <benjamin.reis@vates.fr> - 2.02-3.0.2
- Add EFI fallback file (`EFI/BOOT/BOOTX64.EFI`) for when all boot entries fail

* Fri Dec 04 2020 Ross Lagerwall <ross.lagerwall@citrix.com> - 2.02-3.0.1
- CP-35517: Rebuild for koji

* Mon Sep 23 2019 Ross Lagerwall <ross.lagerwall@citrix.com> - 2.02-3.0.0
- CA-322681: ns8250: Wait a short while before draining the input buffer
