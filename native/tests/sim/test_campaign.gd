extends "res://tests/sim/kit.gd"
## tests/campaign.test.ts in the browser version: bots of three different abilities each work a
## fortnight, twice. That is a hundred nights and takes about ten minutes, so unless everything
## is asked for only the careful one works, once.

var thorough := false


class Row:
	var r: Night.Result
	var mins: float
	var purse: float
	var missing: Array[String]


class Fortnight:
	var s: Save
	var rows: Array[Row] = []


func _fortnight(skill: Bot.Skill, seed_: int, nights := 14) -> Fortnight:
	var out := Fortnight.new()
	var s := Shop.new_save(seed_)
	out.s = s
	for k in nights:
		var row := Row.new()
		if k:
			Daytime.top_up(s)
			row.missing = Bot.day_shift(s)
		at_least(s.money, 0.0, "night %d: money after shopping" % (k + 1))
		var n := Night.new(s, seed_ * 100 + k)
		var bot := Bot.new(n, skill, Rng.new(seed_ + k * 7))
		var left := 30 * 60 * 20
		var least := s.money
		while n.phase != "over" and left:
			n.update(STEP, bot.step(STEP))
			n.events.clear()
			least = minf(least, s.money)
			left -= 1
		at_least(least, 0.0, "night %d: least money" % (k + 1))
		same(n.phase, "over", "night %d never ended" % (k + 1))
		row.mins = n.t / 60.0
		row.r = n.finish()
		row.purse = s.money
		out.rows.append(row)
	return out


func _works_out(who: String, skill: Bot.Skill, share: float, all: int) -> void:
	for seed_: int in [1, 2] if thorough else [1]:
		var f := _fortnight(skill, seed_)
		var most := 0.0
		for q in f.rows:
			var at := "%s, seed %d, night %d" % [who, seed_, q.r.night]
			same(q.missing.size(), 0, "%s: things it could not afford to stock" % at)
			at_least(float(q.r.tally.served) / q.r.tally.total, share, "%s: share served" % at)
			over(q.mins, 1.5, "%s: minutes" % at)
			under(q.mins, 9.0, "%s: minutes" % at)
			if q.r.night >= all:
				most = maxf(most, q.purse)
		same(f.s.found.size(), 8, "%s, seed %d: things given back" % [who, seed_])
		over(most, 100.0, "%s, seed %d: left over to spend on looks" % [who, seed_])


func test_works_out_for_somebody_new_to_it() -> void:
	if thorough:
		_works_out("new", Bot.NOVICE, 0.8, 14)
	else:
		skip()


func test_works_out_for_somebody_careful() -> void:
	_works_out("careful", Bot.DECENT, 0.9, 13)


func test_works_out_for_somebody_very_good() -> void:
	if thorough:
		_works_out("very good", Bot.EXPERT, 0.95, 12)
	else:
		skip()


func test_rewards_being_good_at_it() -> void:
	if not thorough:
		skip()
		return
	var takings := [Bot.NOVICE, Bot.EXPERT].map(func(k: Bot.Skill) -> float:
		var t := 0.0
		for q in _fortnight(k, 5, 8).rows:
			t += q.r.takings + q.r.bonus
		return t)
	over(takings[1], takings[0] * 1.05, "takings")


func test_makes_the_clean_floor_possible_but_not_free() -> void:
	if not thorough:
		skip()
		return
	var clean := _fortnight(Bot.EXPERT, 3, 6).rows.map(func(q: Row) -> float: return q.r.clean)
	at_least(clean.max(), Night.CLEAN_GOAL, "the cleanest floor")
	var blind := Bot.Skill.new(0.0, Bot.EXPERT.react, Bot.EXPERT.wise)
	same(_fortnight(blind, 3, 2).rows.size(), 2, "nights got through blind")
