/*
 * Portability shim for building the 1993 Borland C++ 3.1 sources of the
 * Rock-II Korean sentence generator with a modern C compiler.
 *
 * It is force-included into every translation unit (-include port.h).
 * The original sources call these functions without a prototype in scope.
 * On a 64-bit target an implicit declaration returns int and truncates
 * the returned pointer, so the pointer-returning ones must be declared.
 */
#ifndef PORT_H
#define PORT_H

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <stdarg.h>

char *GetTenseMorph(char *pszStr);
char *MergeHangulStr(char *pszStr1, char *pszStr2);
char *AttachHangulStr(char *pszStr1, char *pszStr2);
void DispError(char *pszMsg, int bCritical);
void DispErrorF(int bCritical, char *pszFormat, ...);

#endif
