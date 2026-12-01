/*
 * Minimal C library for the WebAssembly build of the Rock-II generator.
 *
 * It provides only what the 1993 sources use: a bump allocator, string
 * functions, qsort/bsearch, a printf subset (%s, %-Ns, %d, %c, %%), and
 * read-only in-memory files. Standard output and standard error are
 * collected in buffers that the JavaScript side reads after a run. exit()
 * calls the imported js_exit(), which throws, so a run that hits a fatal
 * error unwinds back to JavaScript. Each run uses a fresh instance, so
 * nothing is ever freed.
 */
#include <stdarg.h>
#include <stddef.h>
#include "include/stdio.h"
#include "include/stdlib.h"
#include "include/string.h"
#include "include/ctype.h"
#include "wasm.h"

/* Provided by the JavaScript host; throws to abort the run. */
void js_exit(int code);

/* ---------------------------------------------------------------- memory */

extern unsigned char __heap_base;
static unsigned char *heap_top = &__heap_base;

void *malloc(size_t n)
{
  unsigned char *p;
  size_t need, have;

  n = (n + 7) & ~(size_t)7;
  p = heap_top;
  need = (size_t)(p + n);
  have = __builtin_wasm_memory_size(0) * 65536;
  if (need > have) {
    size_t pages = (need - have + 65535) / 65536;
    if (__builtin_wasm_memory_grow(0, pages) == (size_t)-1)
      js_exit(-2);
  }
  heap_top = p + n;
  return p;
}

void *calloc(size_t n, size_t size)
{
  void *p = malloc(n * size);
  memset(p, 0, n * size);
  return p;
}

void free(void *p) { (void)p; }

/* --------------------------------------------------------------- strings */

size_t strlen(const char *s) { const char *p = s; while (*p) p++; return p - s; }
char *strcpy(char *d, const char *s) { char *r = d; while ((*d++ = *s++)) ; return r; }
char *strcat(char *d, const char *s) { strcpy(d + strlen(d), s); return d; }

char *strncpy(char *d, const char *s, size_t n)
{
  size_t i = 0;
  for (; i < n && s[i]; i++) d[i] = s[i];
  for (; i < n; i++) d[i] = 0;
  return d;
}

int strcmp(const char *a, const char *b)
{
  while (*a && *a == *b) a++, b++;
  return (unsigned char)*a - (unsigned char)*b;
}

int strncmp(const char *a, const char *b, size_t n)
{
  for (; n; n--, a++, b++) {
    if (*a != *b) return (unsigned char)*a - (unsigned char)*b;
    if (!*a) return 0;
  }
  return 0;
}

char *strchr(const char *s, int c)
{
  for (;; s++) {
    if (*s == (char)c) return (char *)s;
    if (!*s) return NULL;
  }
}

void *memset(void *d, int c, size_t n)
{
  unsigned char *p = d;
  while (n--) *p++ = (unsigned char)c;
  return d;
}

void *memcpy(void *d, const void *s, size_t n)
{
  unsigned char *p = d;
  const unsigned char *q = s;
  while (n--) *p++ = *q++;
  return d;
}

int memcmp(const void *a, const void *b, size_t n)
{
  const unsigned char *p = a, *q = b;
  for (; n; n--, p++, q++)
    if (*p != *q) return *p - *q;
  return 0;
}

void *memmove(void *d, const void *s, size_t n)
{
  unsigned char *p = d;
  const unsigned char *q = s;
  if (p < q) while (n--) *p++ = *q++;
  else { p += n; q += n; while (n--) *--p = *--q; }
  return d;
}

int isspace(int c) { return c == ' ' || (c >= '\t' && c <= '\r'); }
int isdigit(int c) { return c >= '0' && c <= '9'; }
int isalpha(int c) { return (c | 32) >= 'a' && (c | 32) <= 'z'; }

int atoi(const char *s)
{
  int n = 0, neg = 0;
  while (isspace((unsigned char)*s)) s++;
  if (*s == '-' || *s == '+') neg = (*s++ == '-');
  while (isdigit((unsigned char)*s)) n = n * 10 + (*s++ - '0');
  return neg ? -n : n;
}

/* ------------------------------------------------------- sort and search */

static void swap_bytes(unsigned char *a, unsigned char *b, size_t size)
{
  while (size--) { unsigned char t = *a; *a++ = *b; *b++ = t; }
}

/* Insertion sort: stable, and the generator sorts at most 8 arcs. */
void qsort(void *base, size_t n, size_t size,
           int (*cmp)(const void *, const void *))
{
  unsigned char *b = base;
  size_t i, j;
  for (i = 1; i < n; i++)
    for (j = i; j > 0 && cmp(b + (j - 1) * size, b + j * size) > 0; j--)
      swap_bytes(b + (j - 1) * size, b + j * size, size);
}

void *bsearch(const void *key, const void *base, size_t n, size_t size,
              int (*cmp)(const void *, const void *))
{
  const unsigned char *b = base;
  size_t lo = 0, hi = n;
  while (lo < hi) {
    size_t mid = (lo + hi) / 2;
    int r = cmp(key, b + mid * size);
    if (r == 0) return (void *)(b + mid * size);
    if (r < 0) hi = mid; else lo = mid + 1;
  }
  return NULL;
}

/* ---------------------------------------------------------------- output */

struct wasm_file {
  const unsigned char *data;  /* read-only file contents (NULL for output) */
  size_t len, pos;
  char *out;                  /* output buffer for stdout and stderr */
  size_t out_len, out_cap;
};

static struct wasm_file out_file, err_file;
FILE *stdout = &out_file;
FILE *stderr = &err_file;

static void put_char(FILE *fp, char c)
{
  if (fp->out_len + 1 >= fp->out_cap) {
    size_t cap = fp->out_cap ? fp->out_cap * 2 : 4096;
    char *p = malloc(cap);
    if (fp->out_len) memcpy(p, fp->out, fp->out_len);
    fp->out = p;
    fp->out_cap = cap;
  }
  fp->out[fp->out_len++] = c;
  fp->out[fp->out_len] = 0;
}

typedef void (*emit_fn)(void *ctx, char c);

static void emit_file(void *ctx, char c) { put_char((FILE *)ctx, c); }
static void emit_buf(void *ctx, char c) { char **p = ctx; *(*p)++ = c; }

static int format(emit_fn emit, void *ctx, const char *fmt, va_list ap)
{
  int count = 0;
  for (; *fmt; fmt++) {
    int left = 0, width = 0, len, pad;
    char num[12];
    const char *s;

    if (*fmt != '%') { emit(ctx, *fmt); count++; continue; }
    fmt++;
    if (*fmt == '-') { left = 1; fmt++; }
    while (isdigit((unsigned char)*fmt)) width = width * 10 + (*fmt++ - '0');
    switch (*fmt) {
    case 's':
      s = va_arg(ap, const char *);
      if (!s) s = "(null)";
      break;
    case 'd': {
      int v = va_arg(ap, int), i = sizeof(num) - 1;
      unsigned u = v < 0 ? -(unsigned)v : (unsigned)v;
      num[i] = 0;
      do { num[--i] = '0' + u % 10; u /= 10; } while (u);
      if (v < 0) num[--i] = '-';
      s = num + i;
      break;
    }
    case 'c':
      num[0] = (char)va_arg(ap, int); num[1] = 0; s = num;
      break;
    case '%':
      s = "%";
      break;
    default:  /* unsupported conversion: print it literally */
      emit(ctx, '%'); emit(ctx, *fmt); count += 2;
      if (!*fmt) return count;
      continue;
    }
    len = (int)strlen(s);
    pad = width > len ? width - len : 0;
    if (!left) while (pad-- > 0) { emit(ctx, ' '); count++; }
    while (*s) { emit(ctx, *s++); count++; }
    if (left) while (pad-- > 0) { emit(ctx, ' '); count++; }
  }
  return count;
}

int vsprintf(char *buf, const char *fmt, va_list ap)
{
  char *p = buf;
  int n = format(emit_buf, &p, fmt, ap);
  *p = 0;
  return n;
}

int sprintf(char *buf, const char *fmt, ...)
{
  va_list ap; int n;
  va_start(ap, fmt); n = vsprintf(buf, fmt, ap); va_end(ap);
  return n;
}

int fprintf(FILE *fp, const char *fmt, ...)
{
  va_list ap; int n;
  va_start(ap, fmt); n = format(emit_file, fp, fmt, ap); va_end(ap);
  return n;
}

int printf(const char *fmt, ...)
{
  va_list ap; int n;
  va_start(ap, fmt); n = format(emit_file, stdout, fmt, ap); va_end(ap);
  return n;
}

int puts(const char *s) { while (*s) put_char(stdout, *s++); put_char(stdout, '\n'); return 0; }
int putchar(int c) { put_char(stdout, (char)c); return c; }

void exit(int code)
{
  js_exit(code);
  __builtin_unreachable();
}

/* ----------------------------------------------------------------- files */

FILE *fopen(const char *name, const char *mode)
{
  const struct wasm_blob *b;
  FILE *fp;
  (void)mode;
  if (!strcmp(name, ROCK_INPUT_NAME)) {
    fp = calloc(1, sizeof(FILE));
    fp->data = (const unsigned char *)rock_input;
    fp->len = rock_input_len;
    return fp;
  }
  for (b = wasm_blobs; b->name; b++) {
    if (!strcmp(name, b->name)) {
      fp = calloc(1, sizeof(FILE));
      fp->data = b->data;
      fp->len = b->len;
      return fp;
    }
  }
  return NULL;
}

int fclose(FILE *fp) { (void)fp; return 0; }

char *fgets(char *buf, int size, FILE *fp)
{
  int i = 0;
  if (!fp || fp->pos >= fp->len) return NULL;
  while (i < size - 1 && fp->pos < fp->len) {
    char c = (char)fp->data[fp->pos++];
    buf[i++] = c;
    if (c == '\n') break;
  }
  buf[i] = 0;
  return buf;
}

/* ------------------------------------------------------- host interface */

const char *rock_stdout(void) { return out_file.out ? out_file.out : ""; }
size_t rock_stdout_len(void) { return out_file.out_len; }
const char *rock_stderr(void) { return err_file.out ? err_file.out : ""; }
size_t rock_stderr_len(void) { return err_file.out_len; }
