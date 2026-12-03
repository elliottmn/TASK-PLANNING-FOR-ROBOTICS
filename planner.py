import argparse
import json
import sys
import unified_planning as up
from unified_planning.shortcuts import *

up.shortcuts.get_environment().credits_stream = None

PLACES = ["entrance", "west_hall", "north_hall", "south_hall", "kitchen",
          "dining", "bedroom_1", "bedroom_door", "bedroom_2"]
LINKS = [("entrance", "west_hall"), ("west_hall", "north_hall"),
         ("west_hall", "south_hall"), ("south_hall", "kitchen"),
         ("kitchen", "dining"), ("north_hall", "bedroom_1"),
         ("bedroom_1", "bedroom_door"), ("bedroom_door", "bedroom_2")]
LINKS.append(("south_hall", "dining"))  # loop link, drive-tested in the simulator

Location = UserType("Location")
Item = UserType("Item")
Person = UserType("Person")

robot_at = Fluent("robot_at", BoolType(), l=Location)
item_at = Fluent("item_at", BoolType(), i=Item, l=Location)
holding = Fluent("holding", BoolType(), i=Item)
hand_empty = Fluent("hand_empty", BoolType())
connected = Fluent("connected", BoolType(), a=Location, b=Location)
person_at = Fluent("person_at", BoolType(), p=Person, l=Location)
has_item = Fluent("has_item", BoolType(), p=Person, i=Item)

move = InstantaneousAction("move", a=Location, b=Location)
move.add_precondition(robot_at(move.parameter("a")))
move.add_precondition(connected(move.parameter("a"), move.parameter("b")))
move.add_effect(robot_at(move.parameter("a")), False)
move.add_effect(robot_at(move.parameter("b")), True)

pick = InstantaneousAction("pick", i=Item, l=Location)
pick.add_precondition(robot_at(pick.parameter("l")))
pick.add_precondition(item_at(pick.parameter("i"), pick.parameter("l")))
pick.add_precondition(hand_empty())
pick.add_effect(item_at(pick.parameter("i"), pick.parameter("l")), False)
pick.add_effect(hand_empty(), False)
pick.add_effect(holding(pick.parameter("i")), True)

put = InstantaneousAction("put", i=Item, l=Location)
put.add_precondition(robot_at(put.parameter("l")))
put.add_precondition(holding(put.parameter("i")))
put.add_effect(holding(put.parameter("i")), False)
put.add_effect(hand_empty(), True)
put.add_effect(item_at(put.parameter("i"), put.parameter("l")), True)

hand_over = InstantaneousAction("hand_over", i=Item, p=Person, l=Location)
hand_over.add_precondition(robot_at(hand_over.parameter("l")))
hand_over.add_precondition(holding(hand_over.parameter("i")))
hand_over.add_precondition(person_at(hand_over.parameter("p"), hand_over.parameter("l")))
hand_over.add_effect(holding(hand_over.parameter("i")), False)
hand_over.add_effect(hand_empty(), True)
hand_over.add_effect(has_item(hand_over.parameter("p"), hand_over.parameter("i")), True)


def make_problem(robot_place, item_place, is_holding, blocked, person_place="dining"):
    problem = Problem("fetch")
    for f in (robot_at, item_at, holding, hand_empty, connected, person_at, has_item):
        problem.add_fluent(f, default_initial_value=False)
    problem.add_actions([move, pick, put, hand_over])
    locs = {n: Object(n, Location) for n in PLACES}
    sweater = Object("sweater", Item)
    elliot = Object("elliot", Person)
    problem.add_objects(list(locs.values()) + [sweater, elliot])
    for a_, b_ in LINKS:
        if frozenset((a_, b_)) in blocked:
            continue
        problem.set_initial_value(connected(locs[a_], locs[b_]), True)
        problem.set_initial_value(connected(locs[b_], locs[a_]), True)
    problem.set_initial_value(robot_at(locs[robot_place]), True)
    if is_holding:
        problem.set_initial_value(holding(sweater), True)
    else:
        problem.set_initial_value(hand_empty(), True)
        problem.set_initial_value(item_at(sweater, locs[item_place]), True)
    problem.set_initial_value(person_at(elliot, locs[person_place]), True)
    problem.add_goal(has_item(elliot, sweater))
    return problem


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--robot-at", default="entrance")
    ap.add_argument("--item-at", default="bedroom_1")
    ap.add_argument("--holding", action="store_true")
    ap.add_argument("--blocked", default="", help="e.g. south_hall-kitchen,west_hall-north_hall")
    ap.add_argument("--out", default="/home/muhex/planning/plan.json")
    args = ap.parse_args()

    blocked = set()
    for s in filter(None, args.blocked.split(",")):
        a_, b_ = s.split("-")
        blocked.add(frozenset((a_, b_)))

    problem = make_problem(args.robot_at, args.item_at, args.holding, blocked)
    with OneshotPlanner(name="fast-downward") as planner:
        result = planner.solve(problem)

    if result.plan is None:
        print("NO PLAN")
        sys.exit(2)

    steps = [{"action": a.action.name, "args": [str(p) for p in a.actual_parameters]}
             for a in result.plan.actions]
    with open(args.out, "w") as f:
        json.dump(steps, f, indent=2)
    for s in steps:
        print(s["action"], s["args"])
    print("saved", len(steps), "steps to", args.out)


main()
