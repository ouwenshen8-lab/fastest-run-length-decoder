# Fastest Run-Length Decoder

[![make.fun](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8.svg)](https://make.fun/c/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/ouwenshen8-lab/fastest-run-length-decoder/rank.svg)](https://make.fun/c/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/ouwenshen8-lab/fastest-run-length-decoder/reward.svg)](https://make.fun/c/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)

Entry for the make.fun competition [Fastest Run-Length Decoder in Python 3.13](https://make.fun/c/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8).

`main.py` (Python 3.13, standard library only) reads the single
`/input/<id>.in` file — one line of letter/count pairs such as
`a3b2c1` — and writes the decoded string plus one LF to
`/output/<id>.out` (`aaabbc`). `MAKEFUN_INPUT_DIR` /
`MAKEFUN_OUTPUT_DIR` override the directories.

## Approach

Everything is a C-level bulk operation; there is no per-byte or
per-pair Python loop and no `re` import (loading `re` costs more CPU
than decoding a whole test):

- **Counts**: letters are translated to spaces and the result split,
  giving the count strings in pair order. Nearly every count is
  1–99, so they are parsed by table lookup (`map(dict.get, ...)`,
  about 3x faster than `map(int, ...)`); the few counts of 100 or
  more look up as `None`, are located with `list.index`, and are
  parsed with `int()` individually.
- **Letters**: digits are deleted with `bytes.translate`, leaving the
  letters in pair order.
- **Expansion**: one list comprehension picks each run from a
  prebuilt per-letter table for counts up to 16 (longer runs
  multiply), and `str.join` concatenates them — never `+=` on the
  growing answer, which would copy it at every pair.

Built in iterations, each measured on the public examples: a plain
byte loop (~25–34 ms of decode on the large examples), then the
translate/split version, then count table lookup, then the short-run
table. The final version decodes the 100,000-pair / 1,000,000-letter
example in roughly 15 ms in-process (Python 3.12 locally), about
2.2x faster than the byte loop, and matches every public example
byte for byte.
