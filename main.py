"""Fastest Run-Length Decoder (Python 3.13, standard library only).

Reads the single /input/<id>.in file (MAKEFUN_INPUT_DIR overrides the
directory): one line of pairs, a lowercase letter followed by its decimal
count, e.g. a3b2c1.  Writes the decoded string plus one LF to
/output/<id>.out (MAKEFUN_OUTPUT_DIR overrides).

Split the work into C-level bulk operations instead of a per-byte
Python loop (which cost ~25-34 ms on the large examples in version 1):

- letters -> spaces, split: the count strings, in pair order
- digits deleted: the letters, in pair order
- one list comprehension repeats each letter its count of times and
  str.join concatenates the runs (never += on the growing answer,
  which would copy it at every pair).

Version 3 parses the counts by table lookup instead of map(int, ...):
nearly every count is 1..99, and map(dict.get, ...) over the split
parts is about 3x faster than int() per part.  A count of 100 or more
looks up as None; those are few (hundreds at most in the examples),
so each is found with list.index (a C scan) and parsed with int()
individually, rather than re-parsing every count the slow way.

Version 4 also prebuilds the short runs: most counts are at most 16,
and looking the run up in a per-letter list beats multiplying a fresh
string for every pair (a table up to 99 was no better; building it
costs more than the extra hits save).  Longer runs still multiply.

No re: importing it costs more CPU than decoding a whole test.
"""

import os

# Translation table: every letter (and the trailing LF) becomes a space,
# so bytes.split() yields exactly the count strings.
_LETTER_TO_SPACE = bytes.maketrans(
    b"abcdefghijklmnopqrstuvwxyz\n", b" " * 27
)
_DIGITS_AND_LF = b"0123456789\n"  # deleted to leave just the letters
# Count strings b"1" .. b"99" -> their values; anything longer misses.
_SMALL_COUNTS = {str(i).encode(): i for i in range(1, 100)}
# _RUNS[ch][c] is ch repeated c times, for c up to 16.
_RUNS = {
    ch: [ch * c for c in range(17)]
    for ch in "abcdefghijklmnopqrstuvwxyz"
}


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()

    parts = data.translate(_LETTER_TO_SPACE).split()
    counts = list(map(_SMALL_COUNTS.get, parts))
    if None in counts:  # some count is 100 or more: parse just those
        i = 0
        while True:
            try:
                i = counts.index(None, i)
            except ValueError:
                break
            counts[i] = int(parts[i])
            i += 1
    letters = data.translate(None, _DIGITS_AND_LF).decode()
    runs = _RUNS
    answer = "".join(
        [runs[ch][c] if c <= 16 else ch * c for ch, c in zip(letters, counts)]
    )

    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "wb") as f:
        f.write(answer.encode())
        f.write(b"\n")


if __name__ == "__main__":
    main()
