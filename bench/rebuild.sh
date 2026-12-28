#!/bin/bash
# Compile the changed backend and install the C and C++ compilers in toolchain/
cd "$(dirname "$0")/.."; export PATH=$PWD/toolchain/bin:$PATH
make -C build/gcc/gcc -j10 cc1 cc1plus CFLAGS=-O2 CXXFLAGS=-O2 MAKEINFO=true > logs/opt.log 2>&1 || { grep -E ' error: |undefined ref|: \*\*\* ' logs/opt.log | head -20; exit 1; }
for c in cc1 cc1plus; do strip -o toolchain/libexec/gcc/m68k-linux-gnu/16.2.0/$c build/gcc/gcc/$c; done
touch toolchain/bin/m68k-linux-gnu-gcc toolchain/bin/m68k-linux-gnu-g++  # ccache only looks at these to see that the compiler changed
