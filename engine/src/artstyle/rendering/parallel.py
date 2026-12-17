"""Ordered, bounded frame rendering shared by all native style backends.

Call from a guarded main entry point on Windows. Scene authoring stays in the
parent process, so draw callbacks need not be pickleable. Painters must be
pickleable and custom registered styles should use workers=1.
"""
import os
import multiprocessing
from collections import deque
from concurrent.futures import ProcessPoolExecutor


def _init_worker():
    import cv2
    cv2.setNumThreads(1)


def _render(painter):
    return painter.render().convert('RGB')


def render_painters(painters, *, workers=None):
    """Yield RGB frames in input order with at most workers*2 jobs in flight.

    ARTSTYLE_WORKERS overrides the conservative automatic limit of four.
    workers=1 executes in-process (also suitable for notebooks/custom styles).
    Keep this generator in contextlib.closing when consumers may stop early.
    """
    if workers is None:
        workers = int(os.environ.get('ARTSTYLE_WORKERS', min(4, os.cpu_count() or 1)))
    if isinstance(workers, bool) or not isinstance(workers, int) or workers < 1:
        raise ValueError('workers must be a positive integer')
    if workers == 1:
        for painter in painters:
            yield _render(painter)
        return
    source = iter(painters)
    pending = deque()
    pool = ProcessPoolExecutor(max_workers=workers,
                               mp_context=multiprocessing.get_context('spawn'),
                               initializer=_init_worker)
    try:
        for _ in range(workers * 2):
            try:
                painter = next(source)
            except StopIteration:
                break
            pending.append(pool.submit(_render, painter))
        while pending:
            yield pending.popleft().result()
            try:
                painter = next(source)
            except StopIteration:
                continue
            pending.append(pool.submit(_render, painter))
    finally:
        for future in pending:
            future.cancel()
        pool.shutdown(wait=True, cancel_futures=True)
