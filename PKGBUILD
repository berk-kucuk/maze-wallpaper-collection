# Maintainer: Berk Küçük <dev.berkkucukk@gmail.com>
#
# maze-wallpaper-collection — the Maze Linux wallpaper set: stills, animated GIFs and
# (live) video loops, as KPackage folders under /usr/share/wallpapers.
#
# Split out of maze-branding in 2.4.0. That package also carries the Plymouth
# themes, and maze-secureboot rebuilds the Unified Kernel Images whenever
# anything under usr/share/plymouth/themes/ is upgraded — so every new wallpaper
# cost each machine a UKI rebuild. Nothing here may touch a path in those hooks.
#
# maze-wallpaper is the app and Plasma plugin that shows these.
#
# Payload lives verbatim under ./maze-wallpaper-collection/ (a mirror of the target
# filesystem); package() copies it into $pkgdir.

pkgname=maze-wallpaper-collection
pkgver=1.0.0
pkgrel=3
pkgdesc="Maze Linux wallpapers — stills, animations and live video loops"
arch=('any')
url="https://mazelinux.com.tr"
license=('CC-BY-SA-4.0')
optdepends=('maze-wallpaper: play the live (video) wallpapers on the desktop')
# These files belonged to maze-branding before 2.4.0. pacman hands them over
# when both packages change in one transaction; this makes sure they do.
conflicts=('maze-branding<2.4.0')
options=('!strip')
source=()

package() {
  cp -a "${startdir}/maze-wallpaper-collection/usr" "${pkgdir}/usr"
}
