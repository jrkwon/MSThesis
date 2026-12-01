# Build the Rock-II Korean sentence generator (1993) on a modern Unix system.
#
# The original sources in the repository root are never modified. They are
# normalized into build/ (lower-case names, CRLF and DOS EOF bytes removed),
# then the patches in patches/ are applied and the result is compiled there.
# The data tables (kg-*.dat) are copied next to the binary because the
# generator opens them relative to the working directory.

ORIG    := ..
BUILD   := build
PATCHES := $(sort $(wildcard patches/*.patch))

SRCS := kg-main.c kg-korea.c kg-ftr.c kg-node.c kg-reslt.c kg-nend.c \
        kg-eend.c kg-case.c kg-auxl.c kg-util.c kg-file.c kg-merge.c kg-code.c

CC     ?= cc
CFLAGS ?= -O2
# Required for correctness:
#   -std=gnu89        K&R-style definitions, implicit int
#   -funsigned-char   Hangul byte arithmetic such as (psz[0] << 8) + psz[1]
#                     assumes unsigned char (Borland's -K option)
#   -D__LARGE__       satisfies the "large memory model" #error in kg-main.c
PORT_CFLAGS := -std=gnu89 -funsigned-char -D__LARGE__ -include port.h
# The 1993 sources produce many harmless warnings (e.g. NULL used as '\0').
# Run `make WARN=` to see them.
WARN ?= -w

.PHONY: all test clean

all: $(BUILD)/kg-rock

$(BUILD)/.prepared: $(wildcard $(ORIG)/KG-*) $(PATCHES) port.h
	rm -rf $(BUILD)
	mkdir -p $(BUILD)
	for f in $(ORIG)/KG-*.C $(ORIG)/KG-*.H $(ORIG)/KG-*.DAT; do \
	  name=$$(basename "$$f" | tr 'A-Z' 'a-z'); \
	  tr -d '\r\032' < "$$f" > $(BUILD)/$$name; \
	done
	cp port.h $(BUILD)/
	for p in $(PATCHES); do patch -s -d $(BUILD) -p1 < "$$p" || exit 1; done
	touch $@

$(BUILD)/kg-rock: $(BUILD)/.prepared
	cd $(BUILD) && $(CC) $(CFLAGS) $(PORT_CFLAGS) $(WARN) -o kg-rock $(SRCS)

test: $(BUILD)/kg-rock
	python3 tests/run_tests.py

clean:
	rm -rf $(BUILD)
