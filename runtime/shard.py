"""Splitting a spec-check run into CI shards (tools/check --shard I/N)."""


def parse_shard(text):
    """'I/N' -> (I, N), refusing anything that is not 0 <= I < N."""
    try:
        i, n = (int(x) for x in text.split("/"))
    except ValueError:
        raise SystemExit(f"--shard wants I/N, got {text!r}")
    if not 0 <= i < n:
        raise SystemExit(f"--shard {text}: need 0 <= I < N")
    return i, n


def in_shard(i, n, gen_index, valid_index, valid):
    """Whether shard i of n runs a code: valid codes by their running index over all generators, invalid codes with
    their generator (so one shard holds a generator's whole _invalid.txt)."""
    return (valid_index % n == i) if valid else (gen_index % n == i)
