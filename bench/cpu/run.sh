#!/bin/bash
# run.sh <cpu of qemu> <elf>: run it, print its output. The last line is "rc <n>": 0 is right, 134 abort, 99 a trap, "rc stuck" no end
o=$(timeout "${LIMIT:-10}" qemu-system-m68k -M virt -cpu "$1" -m 8 -display none -monitor none -serial stdio -kernel "$2" </dev/null 2>&1 | tr -d '\r')
case $o in *"rc "*) echo "$o";; *) echo "$o"; echo "rc stuck";; esac
