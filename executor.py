import json
import sys
from robot_io import navigate_to, pick, hand_over, whole_body, base, gripper

NOPICK = "nopick" in sys.argv
DROP = "drop" in sys.argv

with open("/home/muhex/planning/plan.json") as f:
    plan = json.load(f)

mode = " (nopick mode)" if NOPICK else (" (drop mode)" if DROP else "")
print(f"loaded {len(plan)} steps" + mode)
failed_at = None

for i, step in enumerate(plan, 1):
    action, args = step["action"], step["args"]
    print(f"\n[{i}/{len(plan)}] {action} {args}")
    try:
        if action == "move":
            navigate_to(args[1])              # args = [from, to]
        elif action == "pick":
            if NOPICK:
                print("  (skipped: nopick mode)")
            elif pick(args[0]):
                whole_body.move_to_go()  # compact carry pose
                if DROP:
                    gripper.command(1.0)
                    print("  (drop mode: block released)")
            else:
                failed_at = i
                break
        elif action == "hand_over":
            if NOPICK:
                print("  (skipped: nopick mode)")
            else:
                hand_over(args[1])            # args = [item, person, place]
        else:
            print("  unknown action, stopping")
            failed_at = i
            break
    except Exception as e:
        print("  step failed:", e)
        print("  robot is at", [round(v, 2) for v in base.pose])
        failed_at = i
        break

if failed_at:
    print(f"\nplan STOPPED at step {failed_at}")
else:
    print("\nplan finished")
