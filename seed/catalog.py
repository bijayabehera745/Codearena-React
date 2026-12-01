"""Aggregate all curated seed batches into one list."""
from seed.seed_data import PROBLEMS as _batch1

from seed.seed_batch2 import PROBLEMS as _batch2


def all_problems():
    return list(_batch1) + list(_batch2)
