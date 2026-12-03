from unified_planning.shortcuts import *
from unified_planning.io import PDDLWriter

# What kinds of things exist in the world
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

# Action 1: move between connected rooms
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
problem = Problem("fetch_cup")
for f in (robot_at, item_at, holding, hand_empty, connected, person_at, has_item):
    problem.add_fluent(f, default_initial_value=False)
problem.add_actions([move, pick, put, hand_over])

kitchen = Object("kitchen", Location)
hallway = Object("hallway", Location)
living_room = Object("living_room", Location)
cup = Object("cup", Item)
elliot = Object("elliot", Person)
problem.add_objects([kitchen, hallway, living_room, cup, elliot])

problem.set_initial_value(robot_at(kitchen), True)
problem.set_initial_value(item_at(cup, kitchen), True)
problem.set_initial_value(hand_empty(), True)
problem.set_initial_value(person_at(elliot, living_room), True)
for a, b in [(kitchen, hallway), (hallway, kitchen),
             (hallway, living_room), (living_room, hallway)]:
    problem.set_initial_value(connected(a, b), True)

problem.add_goal(has_item(elliot, cup))

# Ask the planner for a plan
with OneshotPlanner(name="fast-downward") as planner:
    result = planner.solve(problem)
    print("\nPLAN:")
    print(result.plan)

# Show the same problem written as PDDL
writer = PDDLWriter(problem)
print("\nPDDL DOMAIN")
print(writer.get_domain())
print("PDDL PROBLEM")
print(writer.get_problem())