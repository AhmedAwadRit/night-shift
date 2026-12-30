# Trim the big pixel fonts to the letters this game can need. Only for families whose licence keeps no reserved name.
import sys, pathlib
from fontTools import subset
from fontTools.ttLib import TTFont
src, out = map(pathlib.Path, sys.argv[1:3])
keep = [*range(0x20,0x7f), *range(0xa0,0x180), 0x18f,0x192,0x218,0x219,0x21a,0x21b, *range(0x2010,0x2028), 0x2030,0x2032,0x2033,0x2039,0x203a,0x2044,0x20ac,0x2122, *range(0x2190,0x2194), 0x2212,0x2215,0x221e,0x2248,0x2260,0x2264,0x2265, 0x25a0,0x25a1,0x25b2,0x25b6,0x25bc,0x25c0,0x25cb,0x25cf,0x2605,0x2606,0x2713,0x2715]
for a in sys.argv[3:]:
    f = TTFont(src/a)
    o = subset.Options(); o.layout_features=['kern','liga','ccmp','locl','mark','mkmk']; o.name_IDs=['*']; o.name_languages=['*']; o.notdef_outline=True; o.recalc_bounds=True; o.drop_tables += ['DSIG','EBDT','EBLC','EBSC','vhea','vmtx','VORG']
    s = subset.Subsetter(o); s.populate(unicodes=keep); s.subset(f)
    best = f.getBestCmap()
    if 0x2212 not in best and 0x2013 in best:      # a true minus, for costs: the font's own dash
        for t in f['cmap'].tables:
            if t.isUnicode(): t.cmap[0x2212] = best[0x2013]
    f.save(out/pathlib.Path(a).name)
    cm=f.getBestCmap(); print(pathlib.Path(a).name, (src/a).stat().st_size, '->', (out/pathlib.Path(a).name).stat().st_size, len(cm), 'letters; missing', ascii([chr(c) for c in map(ord,'€éñçã’“”−×%+…?!·') if c not in cm]))
