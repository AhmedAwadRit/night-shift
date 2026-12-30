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


class _Startup(ctypes.Structure):
    _fields_ = [('cb', wintypes.DWORD), ('r', wintypes.LPWSTR), ('desktop', wintypes.LPWSTR), ('title', wintypes.LPWSTR)] + [(n, wintypes.DWORD) for n in ('x', 'y', 'w', 'h', 'cx', 'cy', 'fill', 'flags')] + [('show', wintypes.WORD), ('r2', wintypes.WORD), ('r3', wintypes.LPVOID), ('stdin', wintypes.HANDLE), ('stdout', wintypes.HANDLE), ('stderr', wintypes.HANDLE)]


class _Process(ctypes.Structure):
    _fields_ = [('process', wintypes.HANDLE), ('thread', wintypes.HANDLE), ('pid', wintypes.DWORD), ('tid', wintypes.DWORD)]


class _Unseen:
    """A program started on a desktop of its own, which nobody is looking at. Its windows
    are real and are drawn, but can never reach the owner's screen, focus or taskbar.
    (Moving or hiding the window is not enough: Godot puts it back on the screen.)"""

    def __init__(self, cmd, cwd=None, env=None):
        k, u = ctypes.windll.kernel32, ctypes.windll.user32
        u.CreateDesktopW.restype = wintypes.HANDLE
        self.desk = u.CreateDesktopW('NightShiftUnseen', None, None, 0, 0x10000000, None)
        if not self.desk:
            sys.exit('could not make an unseen desktop, so nothing was started')
        r, w = os.pipe()
        os.set_inheritable(w, True)
        si, pi = _Startup(), _Process()
        si.cb, si.desktop, si.flags = ctypes.sizeof(si), 'NightShiftUnseen', 0x100
        si.stdout = si.stderr = msvcrt.get_osfhandle(w)
        block = ctypes.create_unicode_buffer(''.join(f'{a}={b}\0' for a, b in env.items()) + '\0') if env else None
        line = ctypes.create_unicode_buffer(subprocess.list2cmdline(cmd))
        if not k.CreateProcessW(None, line, None, None, True, 0x4 | 0x400 | 0x08000000, block, cwd, ctypes.byref(si), ctypes.byref(pi)):
            sys.exit(f'could not start {cmd[0]} ({ctypes.GetLastError()})')
        os.close(w)
        self._handle, self.thread, self.returncode = pi.process, pi.thread, None
        self.stdout = open(r, encoding='utf-8', errors='replace')

    def go(self):
        ctypes.windll.kernel32.ResumeThread(wintypes.HANDLE(self.thread))

    def wait(self):
        k, code = ctypes.windll.kernel32, wintypes.DWORD()
        k.WaitForSingleObject(wintypes.HANDLE(self._handle), 0xffffffff)
        k.GetExitCodeProcess(wintypes.HANDLE(self._handle), ctypes.byref(code))
        self.returncode = code.value
        return self.returncode


def start(cmd, limit=None, unseen=False, brisk=False, **kw):
    """Start a program that ends when we do, however we end, and after `limit` seconds at most.
    `brisk` puts it one step above its neighbours. Up to 170 threads queue for the 16
    processors here; a program with one busy thread gets a sliver, and 13 seconds of work
    take 290. Only for programs that keep one or two processors busy, never for a render."""
    p = _Unseen(cmd, **kw) if unseen else subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace', **kw)
    k = ctypes.windll.kernel32
    k.CreateJobObjectW.restype = wintypes.HANDLE
    job = k.CreateJobObjectW(None, None)
    info = (ctypes.c_byte * 144)()
    ctypes.c_uint32.from_buffer(info, 16).value = 0x2000  # kill on close
    k.SetInformationJobObject(wintypes.HANDLE(job), 9, info, len(info))
    k.AssignProcessToJobObject(wintypes.HANDLE(job), wintypes.HANDLE(int(p._handle)))
    p.job = job  # stays open as long as this process lives
    if brisk:
        k.SetPriorityClass(wintypes.HANDLE(int(p._handle)), 0x8000)
    if unseen:
        p.go()

    def stop(why=None):
        print(f'[stopped: {why or f"still running after {limit}s"}]', flush=True)
        k.TerminateJobObject(wintypes.HANDLE(job), 124)

    p.stop = stop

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


def _grab(name, held):
    def ready():
        l = Lock(name)
        if l.grab():
            held.append(l)
            return True
        l.f.close()
        return False
    return ready


@contextlib.contextmanager
def slot(kind, count):
    """One of `count` places, once there is memory for it."""
    held = []
    _wait(f'a free {kind} place', lambda: any(_grab(f'{kind}-{i}', held)() for i in range(count)))
    t = time.time()
    while not roomy() and time.time() - t < 240:
        time.sleep(2)
    try:
        yield
    finally:
        held[0].drop()


@contextlib.contextmanager
def alone(what, kind=None, count=0):
    """Nobody else is doing `what`, and every place of a kind is ours. Places are collected
    one by one as they come free; the others keep theirs until they are done."""
    held = []
    _wait(what, _grab(what, held))
    for i in range(count):
        _wait(f'{kind} {i} to finish', _grab(f'{kind}-{i}', held))
    try:
        yield
    finally:
        for l in reversed(held):
            l.drop()
