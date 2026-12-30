"""Turn-taking between everyone working on this machine at once.

Locks are held by the operating system on small files in .locks/, so a crashed or
killed program lets go by itself. Nothing here ever stops another program."""
import contextlib
import ctypes
import msvcrt
import os
import pathlib
import subprocess
import sys
import threading
import time
from ctypes import wintypes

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


class _Memory(ctypes.Structure):
    _fields_ = [('length', wintypes.DWORD), ('load', wintypes.DWORD)] + [(n, ctypes.c_ulonglong) for n in ('phys', 'free', 'commit', 'free_commit', 'virt', 'free_virt', 'ext')]


def roomy():
    """Is there memory for one more program? This machine is shared."""
    m = _Memory(length=ctypes.sizeof(_Memory))
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.free > 700 << 20 and m.free_commit > 2 << 30


def start(cmd, limit=None, **kw):
    """Start a program that ends when we do, however we end, and after `limit` seconds at most."""
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace', **kw)
    k = ctypes.windll.kernel32
    k.CreateJobObjectW.restype = wintypes.HANDLE
    job = k.CreateJobObjectW(None, None)
    info = (ctypes.c_byte * 144)()
    ctypes.c_uint32.from_buffer(info, 16).value = 0x2000  # kill on close
    k.SetInformationJobObject(wintypes.HANDLE(job), 9, info, len(info))
    k.AssignProcessToJobObject(wintypes.HANDLE(job), wintypes.HANDLE(int(p._handle)))
    p.job = job  # stays open as long as this process lives

    def stop():
        print(f'[stopped after {limit}s]', flush=True)
        k.TerminateJobObject(wintypes.HANDLE(job), 124)

    if limit:
        p.timer = threading.Timer(limit, stop)
        p.timer.daemon = True
        p.timer.start()
    return p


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
    t = time.time()
    while not roomy() and time.time() - t < 240:
        time.sleep(2)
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
