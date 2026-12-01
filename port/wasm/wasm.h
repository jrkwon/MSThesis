/* Interface between the WebAssembly libc, the glue code and embedded data. */
#ifndef WASM_H
#define WASM_H
#include <stddef.h>

/* Data tables compiled into the module (generated data.c). */
struct wasm_blob {
  const char *name;
  const unsigned char *data;
  size_t len;
};
extern const struct wasm_blob wasm_blobs[];

/* The feature structure to generate from, written by the host. */
#define ROCK_INPUT_NAME "input.rck"
#define ROCK_INPUT_MAX  (64 * 1024)
extern char rock_input[ROCK_INPUT_MAX];
extern size_t rock_input_len;

#endif
