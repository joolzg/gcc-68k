#!/bin/bash
# Linux for the Atari ST as a test of the compiler: https://github.com/udoschneider/stlx
#
#   bench/linux.sh <name> <gcc prefix> [boot|test|test2] [Os|O2] ["extra gcc flags"]
#
#   boot   the kernel for 4 MB, boots in Hatari up to the first program
#   test   a kernel for 14 MB that runs Linux's own tests: numbers, bitmaps, trees, checksums (30 minutes)
#   test2  the same with printf, scanf, strings, memory, sorting, and no checksums
#
# For example, to compare the installed compiler with the original one (both can run at the same time):
#   bench/linux.sh new  $PWD/toolchain/bin/m68k-linux-gnu- test2 O2
#   bench/linux.sh orig $PWD/build/baseline/bin/m68k-linux-gnu- test2 O2
#   bench/linux-log.py build/linux/new-test2-O2/boot.log build/linux/orig-test2-O2/boot.log
#
# Needs flex, bison, bc, Hatari and 3 GB.  Downloads the sources the first time.  JOBS: how many files at a time (4).
set -eu
HERE=$(cd "$(dirname "$0")" && pwd); D=${LINUX_TEST_DIR:-$HERE/../build/linux}; mkdir -p "$D"; D=$(cd "$D" && pwd)
[ $# -ge 2 ] || { sed -n '2,/^set /p' "$0" | sed 's/^# \{0,1\}//;$d'; exit 2; }
name=$1 X=$2 what=${3:-boot} opt=${4:-Os} flags=${5:-}
P=$D/stlx L=$D/stlx/build/linux O=$D/$name-$what-$opt
[ -d "$P" ] || { git clone -q https://github.com/udoschneider/stlx "$P"; git -C "$P" checkout -q ${STLX:-faa7066}; }
[ -f "$P/build/emutos/etos256uk.img" ] || "$P/tools/fetch-emutos.sh"
[ -d "$L/arch/m68k" ] || "$P/tools/fetch-kernel.sh"
mkdir -p "$O"
sed "s|@OUT@|$O|g" "$P/initramfs/initramfs.list.in" > "$O/initramfs.list"
"${X}gcc" -m68000 -c -o "$O/init.o" "$P/initramfs/init.S"
"${X}objcopy" -O binary -j .text "$O/init.o" "$O/init.bin"
python3 -I "$P/tools/mkbflt.py" "$O/init.bin" "$O/init.bflt"

cfg=(--disable NET --set-str INITRAMFS_SOURCE "$O/initramfs.list")
[ "$opt" = Os ] || cfg+=(--disable CC_OPTIMIZE_FOR_SIZE --enable CC_OPTIMIZE_FOR_PERFORMANCE)
ram=4 frames=6000 tests=
if [ "$what" != boot ]; then
  ram=14 frames=${FRAMES:-1500000}
  cfg+=(--set-val RAMSIZE 0xDF8000 --enable MODULES --disable SLUB_TINY --enable CRYPTO --enable CRC_ENABLE_ALL_FOR_KUNIT
    --enable CRYPTO_LIB_ENABLE_ALL_FOR_KUNIT --enable KUNIT --enable RUNTIME_TESTING_MENU --enable DEBUG_KERNEL --enable PACKING
    --set-val LOG_BUF_SHIFT 17 --set-val KUNIT_DEFAULT_TIMEOUT 30000 --set-str KUNIT_DEFAULT_FILTER 'speed>slow')
  tests="KUNIT_TEST BASE64_KUNIT BITFIELD_KUNIT BITOPS_KUNIT CHECKSUM_KUNIT CMDLINE_KUNIT_TEST CPUMASK_KUNIT_TEST FAT_KUNIT_TEST
    GCD_KUNIT_TEST GLOB_KUNIT_TEST HASH_KUNIT_TEST HASHTABLE_KUNIT_TEST INPUT_KUNIT_TEST INT_LOG_KUNIT_TEST INT_POW_KUNIT_TEST
    INT_SQRT_KUNIT_TEST IS_SIGNED_TYPE_KUNIT_TEST KFIFO_KUNIT_TEST LIST_KUNIT_TEST LIST_PRIVATE_KUNIT_TEST MEMCPY_KUNIT_TEST
    MIN_HEAP_KUNIT_TEST OVERFLOW_KUNIT_TEST PACKING_KUNIT_TEST POLYNOMIAL_KUNIT_TEST PRANDOM_KUNIT_TEST PRIME_NUMBERS_KUNIT_TEST
    PRINTF_KUNIT_TEST RATELIMIT_KUNIT_TEST RATIONAL_KUNIT_TEST RESOURCE_KUNIT_TEST SCANF_KUNIT_TEST SEQ_BUF_KUNIT_TEST
    SIPHASH_KUNIT_TEST SLUB_KUNIT_TEST STACKINIT_KUNIT_TEST STRING_HELPERS_KUNIT_TEST STRING_KUNIT_TEST UTIL_MACROS_KUNIT
    UUID_KUNIT_TEST XOR_KUNIT_TEST RAID6_PQ_KUNIT_TEST EXEC_KUNIT_TEST USERCOPY_KUNIT_TEST LONGEST_SYM_KUNIT_TEST DIMLIB_KUNIT_TEST
    ATOMIC64_SELFTEST TEST_HEXDUMP TEST_KSTRTOX TEST_LIST_SORT TEST_SORT TEST_MULDIV64 TEST_UUID TEST_MEMCAT_P TEST_PARMAN
    TEST_OBJAGG TEST_REF_TRACKER TEST_STATIC_KEYS"
  [ "$what" = test2 ] || tests+=" CRC_KUNIT_TEST CRYPTO_LIB_AES_CBC_MACS_KUNIT_TEST TEST_BITMAP TEST_DIV64 TEST_IDA TEST_XARRAY
    TEST_MAPLE_TREE TEST_RHASHTABLE"
  for t in $tests; do cfg+=(--enable $t); done
fi
cd "$L"
K="make O=$O ARCH=m68k CROSS_COMPILE=$X"
if [ ! -f "$O/.config" ]; then
  $K atarist_defconfig > /dev/null; scripts/config --file "$O/.config" "${cfg[@]}"; $K olddefconfig > /dev/null
fi
$K -j"${JOBS:-4}" KCFLAGS="$flags" vmlinux > "$O/make.log" 2>&1 || { grep -m9 -E 'error|undefined|\*\*\*' "$O/make.log"; exit 1; }
"${X}objcopy" -O binary "$O/vmlinux" "$O/vmlinux.bin"; "${X}size" "$O/vmlinux"
s=0; "$P/tools/hatari-boot.sh" -k "$O/vmlinux.bin" -r $ram -n $frames -l "$O/boot.log" > "$O/result" 2>&1 || s=$?
cat "$O/result" | cut -c1-160
echo "$name $what $opt: exit $s, $(grep -caE '^ *ok ' "$O/boot.log") ok, $(grep -caE '^ *not ok ' "$O/boot.log") not ok. Log: $O/boot.log"
exit $s
