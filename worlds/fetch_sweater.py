from unified_planning.shortcuts import *
from unified_planning.io import PDDLWriter

# What things exist in the world
Location = UserType("Location")
Item = UserType("Item")
Person = UserType("Person")

# Facts that can be true or false
robot_at = Fluent("robot_at", BoolType(), loc=Location)
item_at = Fluent("item_at", BoolType(), item=Item, loc=Location)
holding = Fluent("holding", BoolType(), item=Item)
hand_empty = Fluent("hand_empty", BoolType())
connected = Fluent("connected", BoolType(), a=Location, b=Location)
person_at = Fluent("person_at", BoolType(), p=Person, loc=Location)
has_item = Fluent("has_item", BoolType(), p=Person, item=Item)

# Action 1: move between connected places
move = InstantaneousAction("move", frm=Location, to=Location)
frm, to = move.parameter("frm"), move.parameter("to")
move.add_precondition(robot_at(frm))
move.add_precondition(connected(frm, to))
move.add_effect(robot_at(frm), False)
move.add_effect(robot_at(to), True)

# Action 2: pick up an item
pick = InstantaneousAction("pick", item=Item, loc=Location)
item, loc = pick.parameter("item"), pick.parameter("loc")
pick.add_precondition(robot_at(loc))
pick.add_precondition(item_at(item, loc))
pick.add_precondition(hand_empty())
pick.add_effect(item_at(item, loc), False)
pick.add_effect(holding(item), True)
pick.add_effect(hand_empty(), False)

# Action 3: put an item down
put = InstantaneousAction("put", item=Item, loc=Location)
item2, loc2 = put.parameter("item"), put.parameter("loc")
put.add_precondition(robot_at(loc2))
put.add_precondition(holding(item2))
put.add_effect(holding(item2), False)
put.add_effect(item_at(item2, loc2), True)
put.add_effect(hand_empty(), True)

# Action 4: hand an item to a person
hand_over = InstantaneousAction("hand_over", item=Item, p=Person, loc=Location)
item3, p3, loc3 = hand_over.parameter("item"), hand_over.parameter("p"), hand_over.parameter("loc")
hand_over.add_precondition(robot_at(loc3))
hand_over.add_precondition(person_at(p3, loc3))
hand_over.add_precondition(holding(item3))
hand_over.add_effect(holding(item3), False)
hand_over.add_effect(has_item(p3, item3), True)
hand_over.add_effect(hand_empty(), True)

# The specific problem to solve
problem = Problem("fetch_sweater")
for f in (robot_at, item_at, holding, hand_empty, connected, person_at, has_item):
    problem.add_fluent(f, default_initial_value=False)
problem.add_actions([move, pick, put, hand_over])

# Places in the apartment (x, y in metres on the world map)
PLACES = {
    "entrance":     (0.9, 4.5),
    "west_hall":    (2.0, 6.7),
    "north_hall":   (2.0, 9.0),
    "south_hall":   (4.5, 3.7),
    "kitchen":      (5.0, 1.4),
    "dining":       (6.9, 2.6),
    "bedroom_1":    (4.5, 9.5),
    "bedroom_door": (6.5, 9.1),
    "bedroom_2":    (7.6, 9.8),
}
loc_obj = {name: Object(name, Location) for name in PLACES}
sweater = Object("sweater", Item)
elliot = Object("elliot", Person)
problem.add_objects(list(loc_obj.values()) + [sweater, elliot])

# Which places connect (both directions)
LINKS = [
    ("entrance", "west_hall"),
    ("west_hall", "north_hall"),
    ("west_hall", "south_hall"),
    ("south_hall", "kitchen"),
    ("kitchen", "dining"),
    ("north_hall", "bedroom_1"),
    ("bedroom_1", "bedroom_door"),
    ("bedroom_door", "bedroom_2"),
]
for a, b in LINKS:
    problem.set_initial_value(connected(loc_obj[a], loc_obj[b]), True)
    problem.set_initial_value(connected(loc_obj[b], loc_obj[a]), True)

# Starting situation
problem.set_initial_value(robot_at(loc_obj["entrance"]), True)
problem.set_initial_value(item_at(sweater, loc_obj["bedroom_1"]), True)
problem.set_initial_value(hand_empty(), True)
problem.set_initial_value(person_at(elliot, loc_obj["dining"]), True)

# Goal: Elliot has the sweater
problem.add_goal(has_item(elliot, sweater))

# Ask the planner for a plan
with OneshotPlanner(name="fast-downward") as planner:
    result = planner.solve(problem)
    print("\nPLAN:")
    print(result.plan)

    import json
    steps = []
    for act in result.plan.actions:
        steps.append({"action": act.action.name,
                      "args": [str(p) for p in act.actual_parameters]})
    with open("/home/muhex/planning/plan.json", "w") as f:
        json.dump(steps, f, indent=2)
    print("saved", len(steps), "steps")

# Show the same problem written as PDDL
writer = PDDLWriter(problem)
print("\nPDDL DOMAIN")
print(writer.get_domain())
print("PDDL PROBLEM")
print(writer.get_problem())
