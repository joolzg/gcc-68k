#pragma once

#include <stdint.h>

#define ERASE_COUNT 128 // The same as in atari_st/advg_st.s

// What was drawn on a screen, so only that has to be erased
typedef struct
{
    uint16_t everything; // Do not look at the list, erase it all
    struct
    {
        void *screen; // NULL at the end
        const void *code;
    } entries[ERASE_COUNT + 1];
} erase_list_t;

// For atari_st/advg_st.s only
const void *make_sprite(const uint8_t *vectors, uint32_t address, int32_t scale, uint32_t shift);
