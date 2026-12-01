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

# ---------------------------------------------------------------------------
# WebAssembly build for the standalone web page (web/rock-ii.html).
# Needs clang with the wasm32 target and wasm-ld (tested with LLVM 10); no
# Emscripten or WASI SDK. wasm/libc.c supplies the few C library functions
# the generator uses, and the data tables are compiled into the module.

comma    := ,
WASM_CC  ?= clang
LLVM_BIN ?= $(patsubst %/wasm-ld,%,$(firstword $(shell command -v wasm-ld 2>/dev/null) \
                                               $(wildcard /usr/lib/llvm-*/bin/wasm-ld)))
WASM_EXPORTS := rock_run rock_input_buffer rock_input_capacity \
                rock_stdout rock_stdout_len rock_stderr rock_stderr_len
WASM_FLAGS := --target=wasm32 -O2 -nostdlib -nostdinc \
              -isystem $(shell $(WASM_CC) -print-resource-dir 2>/dev/null)/include \
              -isystem wasm/include -Iwasm \
              -Wl,--no-entry -Wl,--allow-undefined-file=wasm/imports.txt \
              -Wl,--fatal-warnings -Wl,-z,stack-size=1048576 \
              $(addprefix -Wl$(comma)--export=,$(WASM_EXPORTS))
WASM_DEPS := wasm/libc.c wasm/glue.c wasm/wasm.h wasm/embed.py wasm/imports.txt \
             $(wildcard wasm/include/*.h)

.PHONY: wasm wasm-test web

wasm: $(foreach v,$(VARIANTS),$(BUILD)/wasm/rock-$(v).wasm)

$(BUILD)/wasm/rock-%.wasm: $(BUILD)/%/.prepared $(WASM_DEPS)
	mkdir -p $(BUILD)/wasm
	python3 wasm/embed.py $(BUILD)/$* $(BUILD)/wasm/data-$*.c
	PATH="$(LLVM_BIN):$$PATH" $(WASM_CC) $(PORT_CFLAGS) $(WARN) $(WASM_FLAGS) \
	  -o $@ $(addprefix $(BUILD)/$*/,$(SRCS)) wasm/libc.c wasm/glue.c \
	  $(BUILD)/wasm/data-$*.c

wasm-test: wasm
	node tests/run_wasm_tests.js

# Standalone page: one HTML file with both wasm builds and the examples.
web: web/rock-ii.html

web/rock-ii.html: wasm web/template.html web/rock-core.js web/build_page.py $(wildcard $(ORIG)/RESULT*.RCK)
	python3 web/build_page.py

clean:
	rm -rf $(BUILD)
