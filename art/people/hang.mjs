// The inner loop of cloth.hang(), some fifty times quicker than numpy can walk it. The same steps in
// the same order. cloth.py calls it: node hang.mjs IN OUT. IN: one line of JSON, then numbers.
import { readFileSync, writeFileSync } from 'node:fs'

const b = readFileSync(process.argv[2])
const cut = b.indexOf(10)
const o = JSON.parse(b.subarray(0, cut).toString())
let at = cut + 1
const take = (T, n) => {
  const a = new T(b.buffer.slice(b.byteOffset + at, b.byteOffset + at + n * T.BYTES_PER_ELEMENT))
  at += n * T.BYTES_PER_ELEMENT
  return a
}
const n = o.n
const X = take(Float64Array, 3 * n), gap = take(Float64Array, n)
const I = take(Int32Array, o.m), J = take(Int32Array, o.m), L = take(Float64Array, o.m), K = take(Int32Array, o.m)
const pw = o.pin ? take(Float64Array, n) : null, pp = o.pin ? take(Float64Array, 3 * n) : null
const wind = o.wind ? take(Float64Array, 3 * n) : null
const cords = o.cords.map(([c, ax, ay, az]) => ({ i: take(Int32Array, c), r: take(Float64Array, c), ax, ay, az }))
const holds = o.holds.map(([c, x, y, z, k]) => ({ i: take(Int32Array, c), x, y, z, k }))
const [sx, sy, sz] = o.shape, cells = sx * sy * sz
const V = take(Float32Array, cells), GX = new Float32Array(cells), GY = new Float32Array(cells), GZ = new Float32Array(cells)
const [lx, ly, lz] = o.lo, h = o.h
for (let i = 0, p = 0; i < sx; i++) for (let j = 0; j < sy; j++) for (let k = 0; k < sz; k++, p++) {
  const a = i ? sy * sz : 0, b_ = i < sx - 1 ? sy * sz : 0, c = j ? sz : 0, d = j < sy - 1 ? sz : 0, e = k ? 1 : 0, f = k < sz - 1 ? 1 : 0
  GX[p] = (V[p + b_] - V[p - a]) / (h * ((a ? 1 : 0) + (b_ ? 1 : 0)))
  GY[p] = (V[p + d] - V[p - c]) / (h * ((c ? 1 : 0) + (d ? 1 : 0)))
  GZ[p] = (V[p + f] - V[p - e]) / (h * (e + f))
}

// how far a point is from the skin, and which way is out
let D = 0, NX = 0, NY = 0, NZ = 0
function ask(x, y, z) {
  let a = (x - lx) / h, b_ = (y - ly) / h, c = (z - lz) / h
  a = a < 0 ? 0 : a > sx - 1 ? sx - 1 : a
  b_ = b_ < 0 ? 0 : b_ > sy - 1 ? sy - 1 : b_
  c = c < 0 ? 0 : c > sz - 1 ? sz - 1 : c
  let i = Math.floor(a), j = Math.floor(b_), k = Math.floor(c)
  if (i > sx - 2) i = sx - 2
  if (j > sy - 2) j = sy - 2
  if (k > sz - 2) k = sz - 2
  const u = a - i, v = b_ - j, w = c - k
  const p = (i * sy + j) * sz + k, q = p + sz, r = p + sy * sz, s = r + sz
  const w0 = (1 - u) * (1 - v) * (1 - w), w1 = (1 - u) * (1 - v) * w, w2 = (1 - u) * v * (1 - w), w3 = (1 - u) * v * w
  const w4 = u * (1 - v) * (1 - w), w5 = u * (1 - v) * w, w6 = u * v * (1 - w), w7 = u * v * w
  D = V[p] * w0 + V[p + 1] * w1 + V[q] * w2 + V[q + 1] * w3 + V[r] * w4 + V[r + 1] * w5 + V[s] * w6 + V[s + 1] * w7
  const x_ = GX[p] * w0 + GX[p + 1] * w1 + GX[q] * w2 + GX[q + 1] * w3 + GX[r] * w4 + GX[r + 1] * w5 + GX[s] * w6 + GX[s + 1] * w7
  const y_ = GY[p] * w0 + GY[p + 1] * w1 + GY[q] * w2 + GY[q + 1] * w3 + GY[r] * w4 + GY[r + 1] * w5 + GY[s] * w6 + GY[s + 1] * w7
  const z_ = GZ[p] * w0 + GZ[p + 1] * w1 + GZ[q] * w2 + GZ[q + 1] * w3 + GZ[r] * w4 + GZ[r + 1] * w5 + GZ[s] * w6 + GZ[s + 1] * w7
  const l = Math.sqrt(x_ * x_ + y_ * y_ + z_ * z_) + 1e-12
  NX = x_ / l; NY = y_ / l; NZ = z_ / l
}

const v = new Float64Array(3 * n), Y = new Float64Array(3 * n)
const { dt, g, iters, stiff, squash, shear, damp, rub, floor } = o
for (let s = 0; s < o.steps; s++) {
  for (let i = 0; i < n; i++) {
    v[3 * i + 2] -= g * dt
    if (wind) for (let k = 0; k < 3; k++) v[3 * i + k] += wind[3 * i + k] * dt
    for (let k = 0; k < 3; k++) Y[3 * i + k] = X[3 * i + k] + v[3 * i + k] * dt
  }
  for (let it = 0; it < iters; it++) {
    for (let q = 0; q < o.m; q++) {
      const i = 3 * I[q], j = 3 * J[q], l = L[q], kind = K[q]
      const x = Y[i] - Y[j], y = Y[i + 1] - Y[j + 1], z = Y[i + 2] - Y[j + 2]
      const ln = Math.sqrt(x * x + y * y + z * z) + 1e-9, c = (ln - l) / ln
      const k = c * (kind === 0 ? (c > 0 ? .5 : .5 * squash) : kind === 1 ? .5 * shear : c < 0 ? .5 * stiff : .15)
      Y[i] -= x * k; Y[i + 1] -= y * k; Y[i + 2] -= z * k
      Y[j] += x * k; Y[j + 1] += y * k; Y[j + 2] += z * k
    }
    for (const c of cords) {
      let x = 0, y = 0, z = 0
      const m = c.i.length
      for (const i of c.i) { x += Y[3 * i]; y += Y[3 * i + 1]; z += Y[3 * i + 2] }
      x /= m; y /= m; z /= m
      for (let e = 0; e < m; e++) {
        const i = 3 * c.i[e], a = (Y[i] - x) * c.ax, b_ = (Y[i + 1] - y) * c.ay, d = (Y[i + 2] - z) * c.az
        const k = Math.max(1 - c.r[e] / (Math.sqrt(a * a + b_ * b_ + d * d) + 1e-9), 0) * .5
        Y[i] -= a * k; Y[i + 1] -= b_ * k; Y[i + 2] -= d * k
      }
    }
    for (const c of holds) {
      let x = 0, y = 0, z = 0
      const m = c.i.length
      for (const i of c.i) { x += Y[3 * i]; y += Y[3 * i + 1]; z += Y[3 * i + 2] }
      x = (c.x - x / m) * c.k; y = (c.y - y / m) * c.k; z = (c.z - z / m) * c.k
      for (const i of c.i) { Y[3 * i] += x; Y[3 * i + 1] += y; Y[3 * i + 2] += z }
    }
    if (pw) for (let i = 0; i < n; i++) if (pw[i]) for (let k = 0; k < 3; k++) Y[3 * i + k] += (pp[3 * i + k] - Y[3 * i + k]) * pw[i]
    if (it % 3 === 2 || it === iters - 1) {
      for (let i = 0; i < n; i++) {
        ask(Y[3 * i], Y[3 * i + 1], Y[3 * i + 2])
        const p = gap[i] - D
        if (p > 0) { Y[3 * i] += NX * p; Y[3 * i + 1] += NY * p; Y[3 * i + 2] += NZ * p }
        if (floor !== null && Y[3 * i + 2] < floor) Y[3 * i + 2] = floor
      }
    }
  }
  for (let i = 0; i < n; i++) {
    const e = 3 * i
    let x = (Y[e] - X[e]) / dt, y = (Y[e + 1] - X[e + 1]) / dt, z = (Y[e + 2] - X[e + 2]) / dt
    ask(Y[e], Y[e + 1], Y[e + 2])
    if (D < gap[i] + .002) {
      const d = x * NX + y * NY + z * NZ
      x -= (x - NX * d) * rub; y -= (y - NY * d) * rub; z -= (z - NZ * d) * rub
    }
    v[e] = x * damp; v[e + 1] = y * damp; v[e + 2] = z * damp
    X[e] = Y[e]; X[e + 1] = Y[e + 1]; X[e + 2] = Y[e + 2]
  }
}
writeFileSync(process.argv[3], Buffer.from(X.buffer))
