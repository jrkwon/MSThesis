# Build the Rock-II Korean sentence generator (1993) on a modern Unix system.
#
# The original sources in the repository root are never modified. They are
# normalized into a build directory (lower-case names, CRLF and DOS EOF bytes
# removed), patches are applied, and the result is compiled there. The data
# tables (kg-*.dat) are copied next to the binary because the generator opens
# them relative to the working directory.
#
# Two variants are built:
#   build/original  patches/*.patch only: portability and memory-safety fixes,
#                   generation behavior unchanged from 1993
#   build/fixed     also patches/fixes/*.patch: corrections to the generation
#                   logic (see README.md)

ORIG          := ..
BUILD         := build
PORT_PATCHES  := $(sort $(wildcard patches/*.patch))
FIX_PATCHES   := $(sort $(wildcard patches/fixes/*.patch))
VARIANTS      := original fixed
PATCHES_original := $(PORT_PATCHES)
PATCHES_fixed    := $(PORT_PATCHES) $(FIX_PATCHES)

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

all: $(foreach v,$(VARIANTS),$(BUILD)/$(v)/kg-rock)

define VARIANT_RULES
$(BUILD)/$(1)/.prepared: $(wildcard $(ORIG)/KG-*) $(PATCHES_$(1)) port.h
	rm -rf $(BUILD)/$(1)
	mkdir -p $(BUILD)/$(1)
	for f in $(ORIG)/KG-*.C $(ORIG)/KG-*.H $(ORIG)/KG-*.DAT; do \
	  name=$$$$(basename "$$$$f" | tr 'A-Z' 'a-z'); \
	  tr -d '\r\032' < "$$$$f" > $(BUILD)/$(1)/$$$$name; \
	done
	cp port.h $(BUILD)/$(1)/
	for p in $(PATCHES_$(1)); do patch -s -d $(BUILD)/$(1) -p1 < "$$$$p" || exit 1; done
	touch $$@

$(BUILD)/$(1)/kg-rock: $(BUILD)/$(1)/.prepared
	cd $(BUILD)/$(1) && $$(CC) $$(CFLAGS) $$(PORT_CFLAGS) $$(WARN) -o kg-rock $$(SRCS)
endef

$(foreach v,$(VARIANTS),$(eval $(call VARIANT_RULES,$(v))))

test: all
	python3 tests/run_tests.py

clean:
	rm -rf $(BUILD)
