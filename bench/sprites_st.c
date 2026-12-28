/* Ready made pictures of the shapes in the vector ROM: the asteroids, the saucer, the letters and the digits.

   Most of the time went to working out the same short lines again and again. Now a shape is made once, the first time
   it is needed, for one scale and one of the 16 positions in a word. advg_draw_fast in atari_st/advg_st.s draws it.

   The lines were rounded to the screen one by one, so a shape could change by a pixel when it moved. Now it is always
   the same. */

#include "sprites_st.h"

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

extern void *memset(void *s, int c, size_t n);

#define ROM_START 0x800 // In words, from the start of the vector RAM
#define ROM_WORDS 1024
#define SCALES 16
#define SHIFTS 16
#define MAX_LINES 20
#define MAX_ROWS 40 // The same as SPRITE_MAX_ROWS in atari_st/advg_st.s
#define MAX_WORDS 3
#define SCREEN_STRIDE 80
#define POOL_WORDS 65000
#define LINK_WORDS 14000

// The start of the lists in sprite_links, see there. So a4 in advg_st.s can stay the same
#define LINK_BIAS (ROM_START * 2)

typedef struct
{
    int16_t x1, y1, x2, y2;
} line_t;

typedef struct
{
    line_t lines[MAX_LINES];
    uint16_t count;
    int16_t x, y; // Where the beam ends
} shape_t;

// advg_st.s knows this layout
typedef struct
{
    int16_t left, right, bottom, top; // In vector units from the start. The lines are drawn if this is not all visible
    int16_t offset;                   // In bytes from the word of the start
    const uint8_t *erase;             // The routines in advg_st.s, at the right number of rows
    const uint8_t *draw;
    int16_t x, y;    // Where the beam ends
    uint16_t data[]; // The last row first
} sprite_t;

// In atari_st/advg_st.s, the code to draw and to erase 1, 2 and 3 words in a row
typedef struct
{
    const uint8_t *end;
    uint16_t row_size; // Bytes of code for a row
    const uint8_t *erase_end;
    uint16_t erase_row_size;
} sprite_code_t;
extern const sprite_code_t sprite_code[MAX_WORDS];

// The first ROM_WORDS are for every address in the vector ROM and lead to a list for every scale, that leads to a list
// of pointers for every shift. All in bytes from the start, plus LINK_BIAS. 0 = not made yet
uint16_t sprite_links[LINK_WORDS];
static uint16_t links_used;
static uint16_t pool[POOL_WORDS];
static uint16_t pool_used;

// Never completely visible, so advg_draw_fast always draws the lines
static const sprite_t no_sprite = {.left = 0x4000};

static int16_t scaled(uint16_t value, bool negative, int16_t scale)
{
    if (scale >= 0 && scale <= 9)
    {
        value >>= 9 - scale;
    }
    return negative ? -(int16_t)value : (int16_t)value;
}

static uint16_t read_word(const uint8_t *vectors, uint16_t word)
{
    vectors += (uint32_t)word * 2;
    return (uint16_t)(vectors[0] | (vectors[1] << 8));
}

// False when there is more in it than some lines
static bool read_shape(shape_t *shape, const uint8_t *vectors, uint16_t word, int16_t scale)
{
    int16_t x = 0;
    int16_t y = 0;

    shape->count = 0;
    while (word < ROM_START + ROM_WORDS)
    {
        const uint16_t first = read_word(vectors, word++);
        const uint8_t opcode = first >> 12;
        int16_t dx;
        int16_t dy;
        bool visible;

        if (opcode == 0xd) // RTSL
        {
            shape->x = x;
            shape->y = y;
            return true;
        }
        if (opcode == 0xf) // SVEC
        {
            const int16_t size = scale + ((first >> 11) & 1) + ((first >> 2) & 2) + 2;

            dx = scaled((first & 3) << 8, first & 4, size);
            dy = scaled(first & 0x300, first & 0x400, size);
            visible = first & 0xf0;
        }
        else if (opcode < 0xa) // VCTR
        {
            const uint16_t second = read_word(vectors, word++);

            dx = scaled(second & 0x3ff, second & 0x400, scale + opcode);
            dy = scaled(first & 0x3ff, first & 0x400, scale + opcode);
            visible = second & 0xf000;
        }
        else
        {
            return false;
        }

        if (visible)
        {
            line_t *const line = &shape->lines[shape->count];

            if (shape->count++ == MAX_LINES)
            {
                return false;
            }
            line->x1 = x;
            line->y1 = y;
            line->x2 = x + dx;
            line->y2 = y + dy;
        }
        x += dx;
        y += dy;
    }
    return false;
}

// From vector units to pixels, 384 for 1024, to the nearest one
static int16_t to_pixels(int16_t value)
{
    return (value * 3 + 4) >> 3;
}

static void plot(uint16_t *rows, uint16_t words, int16_t x, int16_t y)
{
    rows[(uint16_t)y * words + (x >> 4)] |= 0x8000 >> (x & 15);
}

// The same as plot_line() in asteroids_st.c
static void draw_line(uint16_t *rows, uint16_t words, int16_t x, int16_t y, int16_t x2, int16_t y2)
{
    const int16_t step_x = x2 < x ? -1 : 1;
    const int16_t step_y = y2 < y ? -1 : 1;
    const int16_t dx = x2 < x ? x - x2 : x2 - x;
    const int16_t dy = y2 < y ? y - y2 : y2 - y;
    const int16_t length = dx > dy ? dx : dy;
    int16_t error = length >> 1;
    int16_t i;

    for (i = 0; i <= length; i++)
    {
        plot(rows, words, x, y);
        if (dx > dy)
        {
            x += step_x;
            error -= dy;
            if (error < 0)
            {
                error += dx;
                y += step_y;
            }
        }
        else
        {
            y += step_y;
            error -= dx;
            if (error < 0)
            {
                error += dy;
                x += step_x;
            }
        }
    }
}

static const sprite_t *draw_sprite(const shape_t *shape, uint16_t shift)
{
    sprite_t *const sprite = (sprite_t *)&pool[pool_used];
    int16_t left = 0;
    int16_t right = 0;
    int16_t bottom = 0;
    int16_t top = 0;
    int16_t first_word;
    int16_t first_x;
    int16_t first_row;
    uint16_t words;
    uint16_t rows;
    uint16_t size;
    uint16_t i;

    for (i = 0; i < shape->count * 2; i++)
    {
        const line_t *const line = &shape->lines[i >> 1];
        const int16_t x = i & 1 ? line->x2 : line->x1;
        const int16_t y = i & 1 ? line->y2 : line->y1;

        left = x < left ? x : left;
        right = x > right ? x : right;
        bottom = y < bottom ? y : bottom;
        top = y > top ? y : top;
    }

    first_word = ((int16_t)shift + to_pixels(left)) >> 4;
    first_x = first_word * 16 - (int16_t)shift;
    first_row = to_pixels(top);
    words = ((to_pixels(right) - first_x) >> 4) + 1;
    rows = first_row - to_pixels(bottom) + 1;
    if (words > MAX_WORDS || rows > MAX_ROWS)
    {
        return &no_sprite;
    }

    // It can be one pixel further than the lines would be. Do not come so close to the edge that it is not erased
    sprite->left = left - 4;
    sprite->right = right + 4;
    sprite->bottom = bottom - 4;
    sprite->top = top + 4;
    sprite->offset = first_word * 2 - (first_row + 1) * SCREEN_STRIDE; // The code starts one row further
    sprite->x = shape->x;
    sprite->y = shape->y;
    sprite->erase = sprite_code[words - 1].erase_end - rows * sprite_code[words - 1].erase_row_size;
    sprite->draw = sprite_code[words - 1].end - rows * sprite_code[words - 1].row_size;

    size = rows * words;
    memset(sprite->data, 0, size * 2);
    for (i = 0; i < shape->count; i++)
    {
        const line_t *const line = &shape->lines[i];
        const int16_t last_row = to_pixels(bottom);

        // A higher y is a higher row on the screen, and the last row is the first one here
        draw_line(sprite->data, words, to_pixels(line->x1) - first_x, to_pixels(line->y1) - last_row,
                  to_pixels(line->x2) - first_x, to_pixels(line->y2) - last_row);
    }
    pool_used += sizeof(sprite_t) / 2 + size;
    return sprite;
}

static uint16_t new_links(uint16_t words)
{
    const uint16_t start = links_used;

    links_used += words;
    return start * 2 + LINK_BIAS;
}

static uint16_t *link_at(uint16_t position)
{
    return &sprite_links[(position - LINK_BIAS) >> 1];
}

// advg_draw_fast calls this when it needs a sprite that is not there yet
const void *make_sprite(const uint8_t *vectors, uint32_t address, int32_t scale, uint32_t shift)
{
    const uint16_t word = (uint16_t)address >> 1;
    static shape_t shape;
    const sprite_t *sprite;
    uint16_t *link;

    if (!links_used || links_used + SCALES + SHIFTS * 2 > LINK_WORDS ||
        pool_used + sizeof(sprite_t) / 2 + MAX_ROWS * MAX_WORDS > POOL_WORDS)
    {
        // Full, start again. The game does not need this much
        memset(sprite_links, 0, sizeof(sprite_links));
        links_used = ROM_WORDS;
        pool_used = 0;
    }

    link = &sprite_links[word - ROM_START];
    if (!*link)
    {
        *link = new_links(SCALES) + SCALES; // To scale 0, they go from -8 to 7
    }
    link = link_at(*link) + scale;
    if (!*link)
    {
        *link = new_links(SHIFTS * 2);
    }
    link = link_at(*link) + shift * 2;

    sprite = read_shape(&shape, vectors, word, (int16_t)scale) ? draw_sprite(&shape, (uint16_t)shift) : &no_sprite;
    *(const sprite_t **)link = sprite;
    return sprite;
}
