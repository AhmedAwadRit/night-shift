// Finding a way round the shelves.

export type Pt = [number, number];
export interface Grid {
  w: number;
  d: number;
  /** 0 open, 1 blocked, 2 staff only. */
  cells: Uint8Array;
}

export class Nav {
  constructor(readonly g: Grid) {}

  open(x: number, z: number, staff: boolean): boolean {
    if (x < 0 || z < 0 || x >= this.g.w || z >= this.g.d) return false;
    const c = this.g.cells[z * this.g.w + x];
    return c === 0 || (staff && c === 2);
  }

  /** Closest open tile to a point. */
  nearest(x: number, z: number, staff: boolean): Pt {
    const tx = Math.floor(x);
    const tz = Math.floor(z);
    if (this.open(tx, tz, staff)) return [tx, tz];
    let best: Pt = [4, 0];
    let bd = 1e9;
    for (let j = 0; j < this.g.d; j++) for (let i = 0; i < this.g.w; i++) {
      if (!this.open(i, j, staff)) continue;
      const d = (i + 0.5 - x) ** 2 + (j + 0.5 - z) ** 2;
      if (d < bd) [bd, best] = [d, [i, j]];
    }
    return best;
  }

  /** Can someone of radius r walk in a straight line? */
  clear(ax: number, az: number, bx: number, bz: number, staff: boolean, r = 0.27): boolean {
    const L = Math.hypot(bx - ax, bz - az);
    const n = Math.max(1, Math.ceil(L / 0.12));
    for (let i = 0; i <= n; i++) {
      const x = ax + ((bx - ax) * i) / n;
      const z = az + ((bz - az) * i) / n;
      for (const [ox, oz] of [[r, r], [-r, r], [r, -r], [-r, -r]] as const) {
        const tx = Math.floor(Math.max(0.001, Math.min(this.g.w - 0.001, x + ox)));
        const tz = Math.floor(Math.max(0.001, Math.min(this.g.d - 0.001, z + oz)));
        if (!this.open(tx, tz, staff)) return false;
      }
    }
    return true;
  }

  /** Way from A to B as a list of points, not including A. Null if there is none. */
  find(ax: number, az: number, bx: number, bz: number, staff = false): Pt[] | null {
    const { w, d } = this.g;
    const [sx, sz] = this.nearest(ax, az, staff);
    const [ex, ez] = this.nearest(bx, bz, staff);
    const start = sz * w + sx;
    const goal = ez * w + ex;
    const cost = new Float32Array(w * d).fill(1e9);
    const from = new Int32Array(w * d).fill(-1);
    const done = new Uint8Array(w * d);
    cost[start] = 0;
    const open: number[] = [start];
    const h = (i: number) => Math.hypot((i % w) - ex, Math.floor(i / w) - ez);
    while (open.length) {
      let bi = 0;
      for (let i = 1; i < open.length; i++) if (cost[open[i]] + h(open[i]) < cost[open[bi]] + h(open[bi])) bi = i;
      const cur = open.splice(bi, 1)[0];
      if (cur === goal) break;
      if (done[cur]) continue;
      done[cur] = 1;
      const cx = cur % w;
      const cz = Math.floor(cur / w);
      for (let dz = -1; dz <= 1; dz++) for (let dx = -1; dx <= 1; dx++) {
        if (!dx && !dz) continue;
        const nx = cx + dx;
        const nz = cz + dz;
        if (!this.open(nx, nz, staff)) continue;
        if (dx && dz && (!this.open(cx + dx, cz, staff) || !this.open(cx, cz + dz, staff))) continue;
        const ni = nz * w + nx;
        const c = cost[cur] + (dx && dz ? 1.4142 : 1);
        if (c < cost[ni] - 1e-6) {
          cost[ni] = c;
          from[ni] = cur;
          open.push(ni);
        }
      }
    }
    if (start !== goal && from[goal] < 0) return null;
    const tiles: Pt[] = [];
    for (let i = goal; i !== start && i >= 0; i = from[i]) tiles.push([(i % w) + 0.5, Math.floor(i / w) + 0.5]);
    tiles.reverse();
    const exact = Math.floor(bx) === ex && Math.floor(bz) === ez;
    if (exact) {
      if (tiles.length) tiles[tiles.length - 1] = [bx, bz];
      else tiles.push([bx, bz]);
    }
    // Pull the string tight.
    const out: Pt[] = [];
    let px = ax;
    let pz = az;
    let i = 0;
    while (i < tiles.length) {
      let j = tiles.length - 1;
      while (j > i && !this.clear(px, pz, tiles[j][0], tiles[j][1], staff)) j--;
      out.push(tiles[j]);
      [px, pz] = tiles[j];
      i = j + 1;
    }
    return out;
  }
}
