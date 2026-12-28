SECTIONS
{
  . = 0;
  .text : { *start*(.text) . = 0x400; *(.text .text.*) *(.rodata .rodata.*) . = ALIGN(4); }
  .data : { *(.data .data.*) . = ALIGN(4); }
  .bss : { *(.bss .bss.*) *(COMMON) . = ALIGN(4); }
}
