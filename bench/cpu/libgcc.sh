#!/bin/bash
# libgcc.sh <m68k-gcc> <build folder>: libgcc.a for every kind of 68k CPU, with this compiler, in <build folder>/m/<name>/
# Names and flags are in cpus.txt. It takes about a minute with JOBS=4.
HERE=$(cd "$(dirname "$0")" && pwd); R=$HERE/../..; CC=$(readlink -f "$1"); mkdir -p "$2/m"; D=$(cd "$2" && pwd)
[ -e "$D/gcc" ] || ln -s "$R/build/gcc/gcc" "$D/gcc"
one() { n=$1; shift 2; d=$D/m/$n; mkdir -p "$d"; cd "$d" || exit
  t=$R/toolchain/bin/m68k-linux-gnu-
  [ -f Makefile ] || env CC="$CC $*" AR=${t}ar AS=${t}as LD=${t}ld NM=${t}nm RANLIB=${t}ranlib OBJCOPY=${t}objcopy STRIP=${t}strip READELF=${t}readelf \
    "$R/src/gcc-16.2.0/libgcc/configure" --srcdir="$R/src/gcc-16.2.0/libgcc" --host=m68k-linux-gnu --build=x86_64-pc-linux-gnu --target=m68k-linux-gnu --with-target-subdir=. \
    --with-cross-host=x86_64-pc-linux-gnu --disable-multilib --disable-nls --disable-shared --disable-threads > conf.log 2>&1 || { echo "$n: configure failed"; exit; }
  sed -i "s/^PICFLAG = .*/PICFLAG =/" Makefile
  make -j1 MULTIDIR=. libgcc.a > make.log 2>&1 && echo "$n: ok" || { echo "$n: FAILED"; grep -m4 -iE 'error|internal' make.log; }; }
export -f one; export HERE R CC D
grep -v '^#' "$HERE/cpus.txt" | tr '\n' '\0' | xargs -0 -P "${JOBS:-4}" -I{} bash -c 'one {}'
