# Fastest Run-Length Decoder in Python 3.13

[![make.fun competition](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/fouroneadoa/rld-fast-2312/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/fouroneadoa/rld-fast-2312/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)

A run-length decoder built for the least CPU time: the counts are split
out of the line by turning every letter into a space, the letters are
taken out of the raw bytes as indices, and each count looks up a cached
tuple of its 26 runs, so decoding is a single C-level map and join with
no regular expressions and no per-pair Python loop. The run cache is
built lazily from the counts that actually occur, so rare large counts
never pay for runs nobody uses.
