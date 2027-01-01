class_name Morse
extends RefCounted
## International Morse code. A dot is one beat, a dash three; one beat of quiet inside a letter, three between letters,
## seven between words.

const CODE := {
	"A": ".-", "B": "-...", "C": "-.-.", "D": "-..", "E": ".", "F": "..-.", "G": "--.", "H": "....", "I": "..", "J": ".---", "K": "-.-", "L": ".-..",
	"M": "--", "N": "-.", "O": "---", "P": ".--.", "Q": "--.-", "R": ".-.", "S": "...", "T": "-", "U": "..-", "V": "...-", "W": ".--", "X": "-..-",
	"Y": "-.--", "Z": "--..", "0": "-----", "1": ".----", "2": "..---", "3": "...--", "4": "....-", "5": ".....", "6": "-....", "7": "--...", "8": "---..", "9": "----.",
}
## Seconds of a dot: a steady hand, easy to write down.
const BEAT := 0.11


## "TEA" -> "-  .  .-", and " / " between words, for whoever reads it instead of hearing it.
static func written(words: String) -> String:
	var out: Array[String] = []
	for w in words.to_upper().split(" ", false):
		var letters: Array[String] = []
		for c in w:
			if CODE.has(c):
				letters.append(CODE[c])
		out.append("  ".join(letters))
	return "  /  ".join(out)


## [[from, until, which letter of `words`], ...] in seconds: when it is down, be it a finger, a bell or a lamp.
static func beats(words: String, beat := BEAT) -> Array[PackedFloat64Array]:
	var out: Array[PackedFloat64Array] = []
	var t := 0.0
	words = words.to_upper()
	for i in words.length():
		if words[i] == " ":
			# Three are there already, from the end of the letter.
			t += 4.0 * beat
			continue
		for m: String in CODE.get(words[i], ""):
			var n := 1.0 if m == "." else 3.0
			out.append(PackedFloat64Array([t, t + n * beat, i]))
			t += (n + 1.0) * beat
		t += 2.0 * beat
	return out


## Is it down just now?
static func down(list: Array[PackedFloat64Array], t: float) -> bool:
	for b in list:
		if t >= b[0] and t < b[1]:
			return true
	return false


static func length(list: Array[PackedFloat64Array]) -> float:
	return list[-1][1] if list else 0.0
