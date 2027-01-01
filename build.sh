#!/usr/bin/env bash
# Build m68k-linux-gnu-gcc for bare-metal Atari ST (68000) programs.
# C and C++ compilers, binutils, libgcc for the 68000, and the glibc headers.
# There is no libc or libstdc++ to link with: glibc does not support the 68000,
# and ST programs link with -nostdlib (add -lgcc for 32-bit multiply/divide).
# Finished steps are recorded in build/.stamps, so a rerun resumes.
# Override with environment variables, e.g. PREFIX=... JOBS=4 ./build.sh
set -euo pipefail

TOP=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
TARGET=m68k-linux-gnu
PREFIX=${PREFIX:-$TOP/toolchain}
SYSROOT=$PREFIX/$TARGET/sysroot
CPU=m68000
JOBS=${JOBS:-$(nproc)}

BINUTILS=2.47
GCC=16.2.0
GLIBC=2.44
LINUX=6.18.71

DL=$TOP/downloads SRC=$TOP/src BUILD=$TOP/build LOGS=$TOP/logs
STAMPS=$BUILD/.stamps
mkdir -p "$DL" "$SRC" "$STAMPS" "$LOGS" "$SYSROOT/usr"
# Our tools must win over any distro m68k-linux-gnu-* in /usr/bin.
export PATH="$PREFIX/bin:$PATH"
unset CC CXX CFLAGS CXXFLAGS CPPFLAGS LDFLAGS LD_LIBRARY_PATH C_INCLUDE_PATH CPLUS_INCLUDE_PATH LIBRARY_PATH

step() { # step <name>: run function do_<name> once, logging its output
  local name=$1
  [[ -e $STAMPS/$name ]] && { echo "[skip] $name"; return; }
  echo "[$(date +%T)] $name"
  # A separate shell keeps 'set -e' effective inside the step.
  ( set -euo pipefail; "do_$name" ) >"$LOGS/$name.log" 2>&1 &
  if ! wait $!; then
    echo "FAILED: $name (see $LOGS/$name.log)"; tail -30 "$LOGS/$name.log"; exit 1
  fi
  touch "$STAMPS/$name"
}
fetch() { [[ -s $DL/${1##*/} ]] || { curl -fL --retry 3 -o "$DL/${1##*/}.part" "$1"; mv "$DL/${1##*/}.part" "$DL/${1##*/}"; }; }
fresh() { rm -rf "${BUILD:?}/$1"; mkdir -p "$BUILD/$1"; cd "$BUILD/$1"; }

do_download() {
  local gnu=https://ftp.gnu.org/gnu k=https://cdn.kernel.org/pub/linux/kernel/v6.x f
  fetch $gnu/gnu-keyring.gpg
  for f in binutils/binutils-$BINUTILS.tar.xz gcc/gcc-$GCC/gcc-$GCC.tar.xz glibc/glibc-$GLIBC.tar.xz; do
    fetch $gnu/$f; fetch $gnu/$f.sig
    gpgv --keyring "$DL/gnu-keyring.gpg" "$DL/${f##*/}.sig" "$DL/${f##*/}"
  done
  fetch $k/linux-$LINUX.tar.xz
  curl -fsSL $k/sha256sums.asc -o "$DL/linux-sha256sums.asc"
  (cd "$DL" && grep " linux-$LINUX.tar.xz\$" linux-sha256sums.asc | sha256sum -c -)
}
do_extract() {
  local p
  for p in binutils-$BINUTILS gcc-$GCC glibc-$GLIBC linux-$LINUX; do
    rm -rf "${SRC:?}/$p"; tar -xf "$DL/$p.tar.xz" -C "$SRC"
  done
  cd "$SRC/gcc-$GCC"
  for p in "$TOP"/patches/*.patch; do patch -p1 < "$p"; done
  ./contrib/download_prerequisites   # GMP/MPFR/MPC/ISL, checksummed
}
do_binutils() {
  fresh binutils
  "$SRC/binutils-$BINUTILS/configure" --target=$TARGET --prefix="$PREFIX" \
    --with-sysroot="$SYSROOT" --disable-multilib --disable-nls --disable-werror --disable-gdb --disable-gprofng
  make -j"$JOBS" MAKEINFO=true && make install MAKEINFO=true
}
do_linux_headers() {
  make -C "$SRC/linux-$LINUX" ARCH=m68k O="$BUILD/linux" INSTALL_HDR_PATH="$SYSROOT/usr" headers_install
}
do_gcc() {
  fresh gcc
  "$SRC/gcc-$GCC/configure" --target=$TARGET --prefix="$PREFIX" --with-sysroot="$SYSROOT" \
    --with-cpu=$CPU --enable-languages=c,c++ --enable-multilib --disable-nls \
    --disable-shared --disable-threads --disable-bootstrap CFLAGS=-O2 CXXFLAGS=-O2
  make -j"$JOBS" all-gcc MAKEINFO=true && make install-gcc MAKEINFO=true
}
do_glibc_headers() {
  fresh glibc
  # The headers are the same for all 680x0; configure itself needs a 68020
  "$SRC/glibc-$GLIBC/configure" --host=$TARGET --build="$("$SRC/glibc-$GLIBC/scripts/config.guess")" \
    --prefix=/usr --with-headers="$SYSROOT/usr/include" --disable-werror --disable-nscd \
    CC="$TARGET-gcc -mcpu=68020" CXX= libc_cv_forced_unwind=yes libc_cv_c_cleanup=yes
  make install-headers install-bootstrap-headers=yes DESTDIR="$SYSROOT"
  touch "$SYSROOT/usr/include/gnu/stubs.h"
}
do_libgcc() {
  cd "$BUILD/gcc"
  rm -f gcc/stmp-int-hdrs   # GCC's limits.h must now include the libc one
  # Not position independent: that needs a GOT, and the linker scripts of ST programs have none
  make -j"$JOBS" all-gcc MAKEINFO=true
  make configure-target-libgcc
  # One for the 68000, and with and without FPU for the 68020 to 68040 and for the 68020 to 68060
  find $TARGET -path '*/libgcc/Makefile' -exec sed -i "s/^PICFLAG = .*/PICFLAG =/" {} +
  make -j"$JOBS" all-target-libgcc MAKEINFO=true
  make install-strip-gcc install-target-libgcc MAKEINFO=true
}

for s in download extract binutils linux_headers gcc glibc_headers libgcc; do step $s; done
echo "Done. Add to PATH: export PATH=\"$PREFIX/bin:\$PATH\""
