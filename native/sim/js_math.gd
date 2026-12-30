class_name JsMath
extends RefCounted
## Arithmetic exactly as the browser did it, to the last bit.
##
## Godot takes sin, exp and the rest from the C library, which rounds the final bit differently
## from the browser about once in ten calls. The rules add up small steps for ten minutes at a
## stretch, so one bit is soon another customer at another shelf. These are fdlibm's formulas,
## which is what V8 uses; tests/sim/parity.gd checks them against it.

# Godot's number reader is a hair out on some long decimals, so these are spelled the way it
# reads right, two of them as fractions. The parity test checks the bits of every one.
const _S1 := -1.66666666666666324348e-01
const _S2 := 8.33333333332248946124e-03
const _S3 := -1.98412698298579493134e-04
const _S4 := 2.75573137070700676789e-06
const _S5 := -2.5050760253406863e-08
const _S6 := 1.58969099521155010221e-10
const _C1 := 4.16666666666666019037e-02
const _C2 := -1.38888888888741095749e-03
const _C3 := 2.48015872894767294178e-05
const _C4 := -2.75573143513906633035e-07
const _C5 := 5047440159060420.0 / 4503599627370496.0 / 536870912.0
const _C6 := -7031281271978196.0 / 4503599627370496.0 / 137438953472.0

const _T0 := 3.33333333333329318027e-01
const _T1 := -1.99999999998764832476e-01
const _T2 := 1.42857142725034663711e-01
const _T3 := -1.11111104054623557880e-01
const _T4 := 9.09088713343650656196e-02
const _T5 := -7.69187620504482999495e-02
const _T6 := 6.66107313738753120669e-02
const _T7 := -5.8335701337905735e-02
const _T8 := 4.97687799461593236017e-02
const _T9 := -3.65315727442169155270e-02
const _T10 := 1.62858201153657823623e-02

const _E1 := 1.66666666666666019037e-01
const _E2 := -2.77777777770155933842e-03
const _E3 := 6.61375632143793436117e-05
const _E4 := -1.65339022054652515390e-06
const _E5 := 4.1381367970572385e-08
const _LN2 := 6.93147180369123816490e-01
const _LN2_TAIL := 1.90821492927058770002e-10
const _ONE_OVER_LN2 := 1.4426950408889634

## Half of pi in three parts, each with a tail for what it leaves out.
const _H1 := 1.5707963267341256
const _H1_TAIL := 6.07710050650619224932e-11
const _H2 := 6.07710050630396597660e-11
const _H2_TAIL := 2.02226624879595063154e-21
const _H3 := 2.02226624871116645580e-21
const _H3_TAIL := 8.47842766036889956997e-32
const _TWO_OVER_PI := 6.366197723675814e-01

## Angles whose tangent is a half, one, one and a half, and without end.
const _A_HALF := 4.63647609000806093515e-01
const _A_HALF_TAIL := 2.2698777452961687e-17
const _A_ONE := 7.85398163397448278999e-01
const _A_ONE_TAIL := 3.061616997868383e-17
const _A_MORE := 9.82793723247329054082e-01
const _A_MORE_TAIL := 1.39033110312309984516e-17
const _A_END := 1.57079632679489655800e+00
const _A_END_TAIL := 6.123233995736766e-17
const _PI_TAIL := 1.2246467991473532e-16

## fdlibm looks at the top half of a number's bits to choose a branch. These are the same
## places written as numbers: the first value on the far side of each.
const _PAST_QUARTER_PI := 0.7853984832763671875
const _PAST_3_QUARTER_PI := 2.35619354248046875
const _HALF_PI_FROM := 1.57079601287841796875
const _HALF_PI_TO := 1.570796966552734375
const _TINY := 7.450580596923828125e-09
const _FAR := 1647100.0

## Top halves of n times half pi, for n = 1 to 31.
const _NEAR: PackedInt32Array = [
	0x3FF921FB, 0x400921FB, 0x4012D97C, 0x401921FB, 0x401F6A7A, 0x4022D97C, 0x4025FDBB, 0x402921FB,
	0x402C463A, 0x402F6A7A, 0x4031475C, 0x4032D97C, 0x40346B9C, 0x4035FDBB, 0x40378FDB, 0x403921FB,
	0x403AB41B, 0x403C463A, 0x403DD85A, 0x403F6A7A, 0x40407E4C, 0x4041475C, 0x4042106C, 0x4042D97C,
	0x4043A28C, 0x40446B9C, 0x404534AC, 0x4045FDBB, 0x4046C6CB, 0x40478FDB, 0x404858EB,
]

static var _bits: PackedByteArray = [0, 0, 0, 0, 0, 0, 0, 0]


static func sin(x: float) -> float:
	if absf(x) < _PAST_QUARTER_PI:
		if absf(x) < _TINY:
			return x
		var z := x * x
		return x + z * x * (_S1 + z * (_S2 + z * (_S3 + z * (_S4 + z * (_S5 + z * _S6)))))
	return _turned(x, 0)


static func cos(x: float) -> float:
	if absf(x) < _PAST_QUARTER_PI:
		return _cos_near(x, 0.0)
	return _turned(x, 1)


## Takes off whole quarter turns, then uses whichever of sine and cosine is left.
static func _turned(x: float, quarter: int) -> float:
	var a := absf(x)
	var n := 1
	var y: float
	var tail: float
	if a < _PAST_3_QUARTER_PI:
		var z := a - _H1
		if a < _HALF_PI_FROM or a >= _HALF_PI_TO:
			y = z - _H1_TAIL
			tail = (z - y) - _H1_TAIL
		else:
			z -= _H2
			y = z - _H2_TAIL
			tail = (z - y) - _H2_TAIL
	elif a < _FAR:
		n = int(a * _TWO_OVER_PI + 0.5)
		var r := a - n * _H1
		var w := n * _H1_TAIL
		y = r - w
		# Close to a whole number of quarter turns most of the digits cancel, so bring in more of pi.
		if absf(y) < a * 0.000030517578125:
			var top := _top(a)
			var e := top >> 20
			if (n >= 32 or top == _NEAR[n - 1]) and e - (_top(y) >> 20) > 16:
				var t := r
				w = n * _H2
				r = t - w
				w = n * _H2_TAIL - ((t - r) - w)
				y = r - w
				if e - (_top(y) >> 20) > 49:
					t = r
					w = n * _H3
					r = t - w
					w = n * _H3_TAIL - ((t - r) - w)
					y = r - w
		tail = (r - y) - w
	else:
		# A quarter of a million turns. Nothing in the rules gets near it.
		return _turned(fmod(x, TAU), quarter)
	if x < 0.0:
		y = -y
		tail = -tail
		n = -n
	n += quarter
	var v: float
	if n & 1:
		v = _cos_near(y, tail)
	elif absf(y) < _TINY:
		v = y
	else:
		var z := y * y
		var c := z * y
		v = y - ((z * (0.5 * tail - c * (_S2 + z * (_S3 + z * (_S4 + z * (_S5 + z * _S6))))) - tail) - c * _S1)
	return -v if n & 2 else v


static func _cos_near(x: float, tail: float) -> float:
	var a := absf(x)
	if a < _TINY:
		return 1.0
	var z := x * x
	var r := z * (_C1 + z * (_C2 + z * (_C3 + z * (_C4 + z * (_C5 + z * _C6)))))
	if a < 0.29999995231628417969:
		return 1.0 - (0.5 * z - (z * r - x * tail))
	# A quarter of x, cut to twenty bits so that taking it away is exact.
	var q := 0.28125
	if a < 0.5:
		q = floorf(a * 4194304.0) / 16777216.0
	elif a < 0.78125047683715820312:
		q = floorf(a * 2097152.0) / 8388608.0
	return (1.0 - q) - ((0.5 * z - q) - (z * r - x * tail))


static func atan(x: float) -> float:
	var a := absf(x)
	if a < 0.4375:
		if a < _TINY:
			return x
		return x - x * _atan_near(x)
	var big: float
	var small: float
	if a < 0.6875:
		a = (2.0 * a - 1.0) / (2.0 + a)
		big = _A_HALF
		small = _A_HALF_TAIL
	elif a < 1.1875:
		a = (a - 1.0) / (a + 1.0)
		big = _A_ONE
		small = _A_ONE_TAIL
	elif a < 2.4375:
		a = (a - 1.5) / (1.0 + 1.5 * a)
		big = _A_MORE
		small = _A_MORE_TAIL
	else:
		a = -1.0 / a
		big = _A_END
		small = _A_END_TAIL
	var z := big - ((a * _atan_near(a) - small) - a)
	return -z if x < 0.0 else z


static func _atan_near(x: float) -> float:
	var z := x * x
	var w := z * z
	return (z * (_T0 + w * (_T2 + w * (_T4 + w * (_T6 + w * (_T8 + w * _T10)))))
		+ w * (_T1 + w * (_T3 + w * (_T5 + w * (_T7 + w * _T9)))))


static func atan2(y: float, x: float) -> float:
	if x == 1.0:
		return JsMath.atan(y)
	# Only -0.0 divides into minus infinity, and which way round zero faces does matter here.
	var up := y > 0.0 or (y == 0.0 and 1.0 / y > 0.0)
	var right := x > 0.0 or (x == 0.0 and 1.0 / x > 0.0)
	if y == 0.0:
		return y if right else (PI if up else -PI)
	if x == 0.0:
		return PI / 2.0 if up else -PI / 2.0
	var ax := absf(x)
	var ay := absf(y)
	var z: float
	if ay > ax * 1e18 and (_top(ay) - _top(ax)) >> 20 > 60:
		z = PI / 2.0
		right = true
	elif not right and ay * 1e18 < ax and (_top(ay) - _top(ax)) >> 20 < -60:
		z = 0.0
	else:
		z = JsMath.atan(ay / ax)
	if right:
		return z if up else -z
	z -= _PI_TAIL
	return PI - z if up else z - PI


static func exp(x: float) -> float:
	var a := absf(x)
	var k := 0
	var hi := 0.0
	var lo := 0.0
	if a >= 0.34657359123229980469:
		if a < 1.0397205352783203125:
			if x == 1.0:
				return 2.718281828459045
			k = 1 if x > 0.0 else -1
		elif a < 700.0:
			k = int(_ONE_OVER_LN2 * x + (0.5 if x > 0.0 else -0.5))
		else:
			return INF if x > 0.0 else 0.0
		hi = x - k * _LN2
		lo = k * _LN2_TAIL
		x = hi - lo
	elif a < 3.725290298461914062e-09:
		return 1.0 + x
	var t := x * x
	var c := x - t * (_E1 + t * (_E2 + t * (_E3 + t * (_E4 + t * _E5))))
	if k == 0:
		return 1.0 - ((x * c) / (c - 2.0) - x)
	_bits.encode_s64(0, (k + 1023) << 52)
	return (1.0 - ((lo - (x * c) / (2.0 - c)) - hi)) * _bits.decode_double(0)


## Not the square root of the squares: V8 divides by the longer side first, and the last bit shows it.
static func hypot(x: float, y: float) -> float:
	x = absf(x)
	y = absf(y)
	if x < y:
		var q := x / y
		return sqrt(q * q + 1.0) * y
	if x == 0.0:
		return 0.0
	var p := y / x
	return sqrt(1.0 + p * p) * x


## Halves go up, also below zero.
static func round(x: float) -> float:
	var c := ceilf(x)
	return c - 1.0 if c - 0.5 > x else c


## The upper 32 bits of a positive number.
static func _top(x: float) -> int:
	_bits.encode_double(0, x)
	return _bits.decode_u32(4) & 0x7FFFFFFF
