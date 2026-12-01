/*
 * Entry points for the JavaScript host of the WebAssembly build.
 *
 * Host protocol, one fresh instance per run:
 *   1. write the KS C 5601 input into rock_input_buffer()
 *   2. call rock_run(length, verbose); a fatal error throws from js_exit()
 *   3. read rock_stdout()/rock_stdout_len() and rock_stderr()/...
 */
#include "wasm.h"

int main(int nArgc, char *pszArgv[]);

char rock_input[ROCK_INPUT_MAX];
size_t rock_input_len;

char *rock_input_buffer(void) { return rock_input; }
size_t rock_input_capacity(void) { return ROCK_INPUT_MAX; }

int rock_run(size_t len, int verbose)
{
  static char prog[] = "kg-rock", file[] = ROCK_INPUT_NAME, view[] = "v";
  char *argv[4];
  int argc = 2;

  rock_input_len = len < ROCK_INPUT_MAX ? len : ROCK_INPUT_MAX;
  argv[0] = prog;
  argv[1] = file;
  if (verbose)
    argv[argc++] = view;
  argv[argc] = 0;
  return main(argc, argv);
}
