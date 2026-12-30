"""Take single recordings out of the FSD50K archive on Zenodo without downloading all 18 GB.

    python audio/outside/fsd50k.py <cache folder> find word[,word] [word ...]   CC0 clips whose title or tags match
    python audio/outside/fsd50k.py <cache folder> get id [id ...]               fetch clips as WAV
    python audio/outside/fsd50k.py <cache folder> about id [id ...]             who made it, and under what licence

FSD50K is a published collection of Freesound recordings with a licence written down for each
one (https://zenodo.org/records/4060432). Anything that is not CC0 is refused here."""
import io
import json
import os
import re
import struct
import sys
import time
import urllib.request
import zipfile
import zlib

BASE = 'https://zenodo.org/api/records/4060432/files/{}/content'
PARTS = {'dev': [f'FSD50K.dev_audio.z0{i}' for i in range(1, 6)] + ['FSD50K.dev_audio.zip'], 'eval': ['FSD50K.eval_audio.z01', 'FSD50K.eval_audio.zip']}
CC0 = 'http://creativecommons.org/publicdomain/zero/1.0/'
sys.stdout.reconfigure(encoding='utf-8')


def ranged(name, a, b):
    """Bytes a to b, both included. A negative a counts from the end."""
    spec = f'bytes={a}-{b}' if a >= 0 else f'bytes={a}'
    for tries in range(6):
        try:
            q = urllib.request.Request(BASE.format(name), headers={'Range': spec, 'User-Agent': 'python-urllib'})
            with urllib.request.urlopen(q, timeout=90) as r:
                if r.status != 206:
                    raise OSError(f'status {r.status}')
                size = int(r.headers['Content-Range'].split('/')[1])
                return r.read(), size
        except Exception as e:  # noqa: BLE001 - busy servers answer in many ways
            wait = 4 * (tries + 1) ** 2
            print(f'  {name} {spec}: {e}; again in {wait}s', file=sys.stderr, flush=True)
            time.sleep(wait)
    raise SystemExit(f'could not read {name}')


class Archive:
    def __init__(self, cache):
        self.cache = cache
        os.makedirs(os.path.join(cache, 'wav'), exist_ok=True)
        self.info = self._info()
        self.where = self._where()

    def _info(self):
        p = os.path.join(self.cache, 'clips.json')
        if not os.path.exists(p):
            raw = urllib.request.urlopen(BASE.format('FSD50K.metadata.zip'), timeout=120).read()
            z = zipfile.ZipFile(io.BytesIO(raw))
            out = {}
            for part in PARTS:
                for k, v in json.loads(z.read(f'FSD50K.metadata/{part}_clips_info_FSD50K.json')).items():
                    out[k] = dict(v, part=part)
            json.dump(out, open(p, 'w', encoding='utf-8'))
        return json.load(open(p, encoding='utf-8'))

    def _where(self):
        """Which file of the split archive each clip starts in, and how far along."""
        p = os.path.join(self.cache, 'where.json')
        if not os.path.exists(p):
            out = {}
            for part, names in PARTS.items():
                tail, _ = ranged(names[-1], -70000, None) if False else self._tail(names[-1])
                i = tail.rfind(b'PK\x05\x06')
                _, disk, cd_disk, _, n, size, off, _ = struct.unpack('<4s4H2LH', tail[i:i + 22])
                if off == 0xFFFFFFFF or n == 0xFFFF or cd_disk == 0xFFFF:
                    j = tail.rfind(b'PK\x06\x07')
                    zdisk, zoff = struct.unpack('<LQ', tail[j + 4:j + 16])
                    z, _ = ranged(names[zdisk], zoff, zoff + 55)
                    cd_disk, n, size, off = struct.unpack('<L', z[20:24])[0], *struct.unpack('<QQQ', z[32:56])
                cd, _ = ranged(names[cd_disk], off, off + size - 1)
                at = 0
                while at + 46 <= len(cd) and cd[at:at + 4] == b'PK\x01\x02':
                    how, = struct.unpack('<H', cd[at + 10:at + 12])
                    csize, usize, nl, xl, cl, d = struct.unpack('<LLHHHH', cd[at + 20:at + 36])
                    o, = struct.unpack('<L', cd[at + 42:at + 46])
                    name = cd[at + 46:at + 46 + nl].decode()
                    x = cd[at + 46 + nl:at + 46 + nl + xl]
                    if d == 0xFFFF or o == 0xFFFFFFFF or csize == 0xFFFFFFFF or usize == 0xFFFFFFFF:
                        k = 0
                        while k + 4 <= len(x):
                            tag, ln = struct.unpack('<HH', x[k:k + 4])
                            if tag == 1:
                                body = io.BytesIO(x[k + 4:k + 4 + ln])
                                if usize == 0xFFFFFFFF:
                                    usize, = struct.unpack('<Q', body.read(8))
                                if csize == 0xFFFFFFFF:
                                    csize, = struct.unpack('<Q', body.read(8))
                                if o == 0xFFFFFFFF:
                                    o, = struct.unpack('<Q', body.read(8))
                                if d == 0xFFFF:
                                    d, = struct.unpack('<L', body.read(4))
                            k += 4 + ln
                    m = re.search(r'(\d+)\.wav$', name)
                    if m:
                        out[m.group(1)] = [part, d, o, csize, usize, how]
                    at += 46 + nl + xl + cl
                print(part, 'holds', sum(1 for v in out.values() if v[0] == part), 'clips', file=sys.stderr)
            json.dump(out, open(p, 'w'))
        return json.load(open(p))

    @staticmethod
    def _tail(name):
        return ranged(name, -70000, '')

    def get(self, k):
        v = self.info[k]
        if v['license'] != CC0:
            raise SystemExit(f'{k} is not CC0 but {v["license"]}')
        p = os.path.join(self.cache, 'wav', f'{k}.wav')
        if os.path.exists(p):
            return p
        part, disk, off, csize, usize, how = self.where[k]
        want = 30 + 400 + csize
        buf = b''
        d, o = disk, off
        while len(buf) < want and d < len(PARTS[part]):
            b, size = ranged(PARTS[part][d], o, o + want - len(buf) - 1)
            buf += b
            d, o = d + 1, 0
            if len(b) + off < size:
                break
        if buf[:4] != b'PK\x03\x04':
            raise SystemExit(f'{k}: not at the start of a file')
        nl, xl = struct.unpack('<HH', buf[26:30])
        body = buf[30 + nl + xl:30 + nl + xl + csize]
        data = zlib.decompress(body, -15) if how == 8 else body
        if len(data) != usize or data[:4] != b'RIFF':
            raise SystemExit(f'{k}: came out wrong')
        with open(p, 'wb') as f:
            f.write(data)
        return p


def main():
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    a = Archive(sys.argv[1])
    what, rest = sys.argv[2], sys.argv[3:]
    if what == 'find':
        groups = [g.lower().split(',') for g in rest if not g.startswith('-')]
        no = [g[1:].lower() for g in rest if g.startswith('-')]
        n = 0
        for k, v in a.info.items():
            t = (v['title'] + ' ' + ' '.join(v['tags'])).lower()
            if v['license'] == CC0 and all(any(w in t for w in g) for g in groups) and not any(w in t for w in no):
                n += 1
                secs = a.where[k][4] / 88200 if k in a.where else 0
                print(f"{k:>7} {secs:5.1f}s | {v['title'][:56]} | {v['uploader'][:16]} | {re.sub(chr(92) + 's+', ' ', re.sub('<[^>]+>', '', v['description']))[:130]}")
        print(n, 'found')
    elif what == 'get':
        for k in rest:
            print(k, a.get(k), flush=True)
            time.sleep(0.3)
    elif what == 'about':
        for k in rest:
            print(k, json.dumps(a.info[k], ensure_ascii=False))


main()
