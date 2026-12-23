"""Fastest run-length decoder.

The counts are split out of the line by turning every letter into a
space (str.translate + str.split, both C loops), and the letters are
taken out of the raw bytes as indices 0-25 by deleting the digits
(bytes.translate).  Each count string then looks up a prebuilt tuple
of its 26 runs ("aaa...a" for a, "bbb...b" for b, ...), so decoding
is one map() of operator.getitem over the counts and letter indices,
joined once.  No regular expressions and no per-pair Python loop.

The cache is built lazily from the counts that actually occur: a
count's first use builds only the one run needed, and only if the
same count appears again is its full 26-run tuple built and cached.
That keeps rare large counts (a few per test, up to 1,000,000) from
paying for 25 runs nobody uses, repeated counts still end up on the
fast cached path, and a one-pair test builds almost nothing.
"""

import gc
import os
from operator import getitem

# One short-lived run with no reference cycles to collect; measured
# faster on the large cases than leaving the collector on.
gc.disable()

LETTERS = "abcdefghijklmnopqrstuvwxyz"

# Letters (and the trailing LF) become spaces, leaving the counts to
# be split out as decimal strings.
COUNTS_TABLE = str.maketrans(LETTERS + "\n", " " * 27)
# Letters become their index 0-25; digits and the LF are deleted.
INDEX_TABLE = bytes.maketrans(LETTERS.encode(), bytes(range(26)))
DIGITS = b"0123456789\n"


class LazyRuns:
    """The 26 runs for one count, built only if the count repeats."""

    __slots__ = ("count", "cache", "seen")

    def __init__(self, count, cache):
        self.count = count
        self.cache = cache
        self.seen = False

    def __getitem__(self, index):
        n = int(self.count)
        if self.seen:
            runs = tuple(letter * n for letter in LETTERS)
            self.cache[self.count] = runs
            return runs[index]
        self.seen = True
        return LETTERS[index] * n


class RunCache(dict):
    """Count string -> tuple of 26 runs, built lazily per count."""

    def __missing__(self, count):
        runs = LazyRuns(count, self)
        self[count] = runs
        return runs


CACHE = RunCache()


def main():
    environ = os.environ
    input_dir = environ.get("MAKEFUN_INPUT_DIR") or "/input"
    output_dir = (
        environ.get("MAKEFUN_OUTPUT_DIR") or environ.get("OUT_DIR") or "/output"
    )

    name = os.listdir(input_dir)[0]
    # At most 100,000 pairs of at most 8 characters, plus the LF, so
    # one read of 1 MiB always holds the whole line.
    fd = os.open(input_dir + "/" + name, os.O_RDONLY)
    data = os.read(fd, 1048576)

    counts = data.decode().translate(COUNTS_TABLE).split()
    indices = data.translate(INDEX_TABLE, delete=DIGITS)
    decoded = "".join(map(getitem, map(CACHE.__getitem__, counts), indices))

    out = os.open(
        output_dir + "/" + name[:-2] + "out",
        os.O_WRONLY | os.O_CREAT | os.O_TRUNC,
        0o644,
    )
    payload = decoded.encode()
    written = os.write(out, payload)
    if written < len(payload):
        view = memoryview(payload)
        while written < len(payload):
            written += os.write(out, view[written:])
    os.write(out, b"\n")


main()
