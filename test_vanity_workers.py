"""Regression test: parallel vanity search must stop as soon as one worker wins."""

import multiprocessing
import os
import time

import pytest

import eth_toolkit

SLOW_WORKER_DEADLINE_SECONDS = 20
WINNING_ADDRESS = "0x" + "00" * 20


@pytest.mark.skipif(
    multiprocessing.get_start_method() != "fork",
    reason="the stand-in miner is inherited by workers only under the fork start method",
)
def test_parallel_search_returns_when_first_worker_matches(monkeypatch):
    """One worker matches at once, the others would need 20s.

    The search must return the winner's result right away instead of waiting
    for every remaining worker to find a match of its own.
    """
    calls = multiprocessing.Value("i", 0)
    deadline = time.time() + SLOW_WORKER_DEADLINE_SECONDS

    def stand_in_miner(*args, **kwargs):
        with calls.get_lock():
            calls.value += 1
            first_call = calls.value == 1
        if first_call or time.time() > deadline:
            return WINNING_ADDRESS, "11" * 32, 1
        time.sleep(0.05)
        return None

    monkeypatch.setattr(eth_toolkit, "mine_vanity_single", stand_in_miner)

    started = time.time()
    results = eth_toolkit.generate_vanity_address(prefix="00", threads=4)
    elapsed = time.time() - started

    assert results[0].address == WINNING_ADDRESS
    assert elapsed < SLOW_WORKER_DEADLINE_SECONDS / 2, (
        f"search took {elapsed:.1f}s: it waited for the slow workers"
    )
