#!/bin/bash
# Compile the changed backend and install the C and C++ compilers and libgcc in toolchain/
cd "$(dirname "$0")/.."; export PATH=$PWD/toolchain/bin:$PATH
make -C build/gcc/gcc -j"${JOBS:-4}" cc1 cc1plus lto1 xgcc xg++ CFLAGS=-O2 CXXFLAGS=-O2 MAKEINFO=true > logs/opt.log 2>&1 || { grep -E ' error: |undefined ref|: \*\*\* ' logs/opt.log | head -20; exit 1; }
make -C build/gcc/m68k-linux-gnu/libgcc clean >> logs/opt.log 2>&1  # it is compiled with the new compiler
make -C build/gcc/m68k-linux-gnu/libgcc -j"${JOBS:-4}" MAKEINFO=true >> logs/opt.log 2>&1 || { tail -5 logs/opt.log; exit 1; }
for c in cc1 cc1plus lto1; do strip -o toolchain/libexec/gcc/m68k-linux-gnu/16.2.0/$c build/gcc/gcc/$c; done
toolchain/bin/m68k-linux-gnu-strip -g -o toolchain/lib/gcc/m68k-linux-gnu/16.2.0/libgcc.a build/gcc/m68k-linux-gnu/libgcc/libgcc.a
cd toolchain/bin  # the drivers know the options too
strip -o m68k-linux-gnu-gcc ../../build/gcc/gcc/xgcc && ln -f m68k-linux-gnu-gcc m68k-linux-gnu-gcc-16.2.0
strip -o m68k-linux-gnu-g++ ../../build/gcc/gcc/xg++ && ln -f m68k-linux-gnu-g++ m68k-linux-gnu-c++
cd ../..
touch toolchain/bin/m68k-linux-gnu-gcc toolchain/bin/m68k-linux-gnu-g++  # ccache only looks at these to see that the compiler changed
