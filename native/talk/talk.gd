class_name Talk
extends RefCounted
## One conversation, as it goes: what they say, what can be answered, and what comes of it. Written in data/talk.json.
##
## A node: say (they say it), note (one sees it), morse (they knock it), if/else (otherwise go there instead), then (goes on
## by itself), choices [{text, to, if, keep}], do [...]. With neither then nor choices it is over.
##
## if: "flag", "!flag" of this person; "@fact", "!@fact" of the shop (see Folk.facts).
## do: flag:x  trust:n  mood:upset  back:nights:visit  order:product[:word...]  pay:money  keep:thing  mail:letter  leave  done

var nodes: Dictionary
var at := ""
var flags: Array
var facts: Dictionary
var words: Dictionary
## Everything that has been done on the way, in order, as written.
var did: Array[String] = []
var over := false
## What was answered, for whoever remembers it.
var answers: Array[String] = []


func _init(nodes_: Dictionary, start: String, flags_: Array, facts_: Dictionary, words_ := {}) -> void:
	nodes = nodes_
	flags = flags_.duplicate()
	facts = facts_
	words = words_.duplicate()
	_go(start)


func node() -> Dictionary:
	return nodes.get(at, {})


func said() -> String:
	var s: String = node().get("say", "")
	for w: String in words:
		s = s.replace("{%s}" % w, words[w])
	return s.replace("{hello}", "Good evening.")


func seen() -> String:
	return node().get("note", "")


func morse() -> String:
	return node().get("morse", "")


func choices() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for c: Dictionary in node().get("choices", []):
		if allows(c.get("if", [])):
			out.append(c)
	return out


func allows(all: Array) -> bool:
	for c: String in all:
		var no := c.begins_with("!")
		var k := c.trim_prefix("!")
		if (facts.get(k.trim_prefix("@"), false) if k.begins_with("@") else flags.has(k)) == no:
			return false
	return true


## On to the next thing they say. Nothing happens while there is something to answer.
func next() -> void:
	if over or choices():
		return
	if node().has("then"):
		_go(node().then)
	else:
		over = true


func answer(i: int) -> void:
	var all := choices()
	if over or i < 0 or i >= all.size():
		return
	answers.append(all[i].text)
	if all[i].has("keep"):
		words[all[i].keep] = all[i].text
	_go(all[i].to)


func _go(to: String) -> void:
	at = to
	for hop in 20:
		var n := node()
		if n.is_empty() or allows(n.get("if", [])):
			break
		at = n.else
	for d: String in node().get("do", []):
		did.append(d)
		if d.begins_with("flag:") and not flags.has(d.trim_prefix("flag:")):
			flags.append(d.trim_prefix("flag:"))


## Everything done of one kind: its words after the name. done_of("order") -> [["coffee", "large", "can"]].
func done_of(kind: String) -> Array[PackedStringArray]:
	var out: Array[PackedStringArray] = []
	for d in did:
		var p := d.split(":")
		if p[0] == kind:
			out.append(p.slice(1))
	return out
