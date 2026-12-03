import json
import subprocess
import sys
from robot_io import navigate_to, pick, hand_over, whole_body, base, gripper

PLAN_FILE = "/home/muhex/planning/plan.json"
PLANNER_PY = "/home/muhex/planning-env/bin/python"
PLANNER = "/home/muhex/planning/planner.py"
MAX_REPLANS = 3

NOPICK = "nopick" in sys.argv
DROP = "drop" in sys.argv
FAKE_BLOCK = None
for a in sys.argv:
    if a.startswith("block="):
        FAKE_BLOCK = frozenset(a[6:].split("-"))


def load_plan():
    with open(PLAN_FILE) as f:
        return json.load(f)


def replan(current_place, holding, blocked):
    cmd = [PLANNER_PY, PLANNER, "--robot-at", current_place]
    if holding:
        cmd.append("--holding")
    if blocked:
        cmd += ["--blocked", ",".join("-".join(sorted(b)) for b in blocked)]
    print("  asking the planner:", " ".join(cmd[2:]))
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode == 2:
        print("  planner says: NO PLAN (no route left)")
        return False
    if result.returncode != 0:
        print("  planner error:", result.stderr[-500:])
        return False
    print(result.stdout)
    return True


plan = load_plan()
mode = " (nopick mode)" if NOPICK else (" (drop mode)" if DROP else "")
print(f"loaded {len(plan)} steps" + mode)
if FAKE_BLOCK:
    print("TEST: pretending this route is blocked:", sorted(FAKE_BLOCK))

current_place = "entrance"
holding = False
blocked = set()
replans = 0
i = 0
failed_at = None
stopped_reason = None

while i < len(plan):
    step = plan[i]
    action, args = step["action"], step["args"]
    print(f"\n[{i + 1}/{len(plan)}] {action} {args}")
    try:
        if action == "move":
            if FAKE_BLOCK and frozenset(args) == FAKE_BLOCK:
                raise RuntimeError("simulated blocked route")
            result = navigate_to(args[1])
            if result is False:
                raise RuntimeError("navigate_to returned False")
            current_place = args[1]
        elif action == "pick":
            if NOPICK:
                print("  (skipped: nopick mode)")
                holding = True
            elif pick(args[0]):
                holding = True
                whole_body.move_to_go()  # compact carry pose
                if DROP:
                    gripper.command(1.0)
                    print("  (drop mode: block released)")
                    holding = False
            else:
                failed_at = i + 1
                stopped_reason = "pick failed"
                break
        elif action == "hand_over":
            if NOPICK:
                print("  (skipped: nopick mode)")
            else:
                hand_over(args[1])
            holding = False
        else:
            failed_at = i + 1
            stopped_reason = "unknown action"
            break
        i += 1
    except Exception as e:
        print("  step failed:", e)
        if action != "move":
            failed_at = i + 1
            stopped_reason = "step failed"
            break
        blocked.add(frozenset((args[0], args[1])))
        print("  route blocked, will never use it again:", args[0], "<->", args[1])
        replans += 1
        if replans > MAX_REPLANS:
            failed_at = i + 1
            stopped_reason = "too many replans"
            break
        print(f"  replanning ({replans}/{MAX_REPLANS}) from {current_place}")
        if not replan(current_place, holding, blocked):
            failed_at = i + 1
            stopped_reason = "no route left"
            break
        plan = load_plan()
        i = 0

if failed_at:
    print(f"\nplan STOPPED at step {failed_at}: {stopped_reason}")
    print("blocked routes:", [sorted(b) for b in blocked])
else:
    print("\nplan finished")
    print("replans used:", replans, "| blocked routes:", [sorted(b) for b in blocked])
