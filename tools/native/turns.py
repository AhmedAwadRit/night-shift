"""Turn-taking between everyone working on this machine at once.

Locks are held by the operating system on small files in .locks/, so a crashed or
killed program lets go by itself. Nothing here ever stops another program."""
import contextlib
import msvcrt
import os
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[2]
LOCKS = ROOT / '.locks'
CO_AUTHOR = 'Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>'


class Lock:
    def __init__(self, name):
        LOCKS.mkdir(exist_ok=True)
        self.f = open(LOCKS / name, 'a+b')

    def grab(self):
        try:
            self.f.seek(0)
            msvcrt.locking(self.f.fileno(), msvcrt.LK_NBLCK, 1)
            return True
        except OSError:
            return False

    def drop(self):
        with contextlib.suppress(OSError):
            self.f.seek(0)
            msvcrt.locking(self.f.fileno(), msvcrt.LK_UNLCK, 1)
        self.f.close()


def _wait(what, ready, limit=3600):
    t0, said = time.time(), False
    while not ready():
        if time.time() - t0 > limit:
            sys.exit(f'gave up waiting for {what}')
        if not said and time.time() - t0 > 5:
            print(f'[waiting for {what}]', flush=True)
            said = True
        time.sleep(0.4)


@contextlib.contextmanager
def slot(kind, count, gate=None):
    """One of `count` places. With a gate, nobody new starts while the gate is held."""
    held = []

    def ready():
        g = Lock(gate) if gate else None
        if g and not g.grab():
            g.f.close()
            return False
        try:
            for i in range(count):
                l = Lock(f'{kind}-{i}')
                if l.grab():
                    held.append(l)
                    return True
                l.f.close()
            return False
        finally:
            if g:
                g.drop()

    _wait(f'a free {kind} place', ready)
    try:
        yield
    finally:
        held[0].drop()


@contextlib.contextmanager
def alone(gate, kind=None, count=0):
    """The gate, and every place behind it: nobody else is running."""
    held = []

    def one(name):
        def ready():
            l = Lock(name)
            if l.grab():
                held.append(l)
                return True
            l.f.close()
            return False
        return ready

    _wait(gate, one(gate))
    for i in range(count):
        _wait(f'{kind} {i} to finish', one(f'{kind}-{i}'))
    try:
        yield
    finally:
        for l in reversed(held):
            l.drop()
