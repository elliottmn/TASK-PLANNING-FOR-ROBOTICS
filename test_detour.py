from robot_io import navigate_to, base

for place in ["south_hall", "kitchen", "dining"]:
    try:
        navigate_to(place)
        print("OK", place)
    except Exception as e:
        print("FAILED", place, e)
        print("robot is at", [round(v, 2) for v in base.pose])
