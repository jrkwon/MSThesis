/* Minimal stdio for the WebAssembly build of Rock-II (see ../libc.c). */
#ifndef WASM_STDIO_H
#define WASM_STDIO_H
#include <stddef.h>
#include <stdarg.h>

typedef struct wasm_file FILE;
extern FILE *stdout;
extern FILE *stderr;
#define EOF (-1)

FILE *fopen(const char *name, const char *mode);
int fclose(FILE *fp);
char *fgets(char *buf, int size, FILE *fp);
int printf(const char *fmt, ...);
int fprintf(FILE *fp, const char *fmt, ...);
int sprintf(char *buf, const char *fmt, ...);
int vsprintf(char *buf, const char *fmt, va_list ap);
int puts(const char *s);
int putchar(int c);
#endif
