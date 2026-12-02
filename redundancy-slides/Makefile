# The deck is one file, so the targets are short.
#
# `preview` is first on purpose: with no argument, make runs the first target,
# so a bare `make` starts the live-reload server. That matches the NoSQL deck,
# where `make` does the same thing. It does mean `make` blocks until Ctrl-C.
#
# `check` is the target that matters for correctness: it proves the numbers on
# the slides still match figs/model.py.

# Quarto's sass cache lives under XDG_CACHE_HOME, and on some machines
# ~/.cache is not writable (a read-only home, a container with a mounted
# HOME). When it is not writable, `quarto render` fails with the unhelpful
# "unable to open database file". Pointing the cache at the deck directory
# makes the build self-contained; an existing XDG_CACHE_HOME still wins.
XDG_CACHE_HOME ?= $(CURDIR)/.cache
export XDG_CACHE_HOME

preview: | $(XDG_CACHE_HOME)
	quarto preview index.qmd

render: | $(XDG_CACHE_HOME)
	quarto render index.qmd

figs:
	python3 figs/makefigs.py

check-figs:
	python3 figs/check.py

lint:
	python3 figs/lint.py

check: check-figs lint

# Regenerate the figures, then verify them, then build. Use this after any
# change to figs/model.py -- it is the only order in which the checks mean
# anything.
all: figs check render

$(XDG_CACHE_HOME):
	mkdir -p $@

.PHONY: preview render figs check-figs lint check all
