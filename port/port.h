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

/*
 * void functions that are also called without a prototype. Native code
 * tolerates the int/void mismatch, but WebAssembly checks call signatures,
 * and wasm-ld turns a mismatched call into a trap. The signatures match the
 * declarations in the kg-*.h headers.
 */
struct node_t;
void GetAuxlPhrase(int nFeature, char *pszPhrase);
void GetCasePhrase(int nFeature, char *pszPhrase, int bFinal);
void GetEEowPhrase(struct node_t *pSyn, char *pszPhrase, int nMood);
void GetNEowPhrase(int nFeature, char *pszPhrase, int nTense);
void NodeCopy(struct node_t *pDest, struct node_t *pSource);
void ReadAuxlTable(char *pszFileName, int bView);
void ReadCaseTable(char *pszFileName, int bView);
void ReadEEndOfWordTable(char *pszFileName, int bView);
void ReadNEndOfWordTable(char *pszFileName, int bView);
void ReadResultNode(char *pszFileName, struct node_t *pResultNode, int bView);
void SortSemNode(struct node_t *pNode);
void GenerateKoreanSentence(struct node_t *pSemNode, struct node_t *pRootNode,
                            char *pszResultStr);

#endif
