ENTRY(_start)
SECTIONS
{
  . = 0x10000;
  .text : { *(.text .text.*) *(.rodata .rodata.*) *(.eh_frame) . = ALIGN(16); }
  .data : { *(.data .data.*) . = ALIGN(16); }
  .bss : { *(.bss .bss.*) *(COMMON) . = ALIGN(16); }
  __stack = 0x400000;
}
