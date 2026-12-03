import hsrb_interface
from hsrb_interface import geometry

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

robot = hsrb_interface.Robot()
base = robot.get("omni_base")


def move_to(place, timeout=60.0):
    """Drive the robot to a named place."""
    x, y = PLACES[place]
    print(f"moving to {place} ({x}, {y})")
    base.go_abs(x, y, 0.0, timeout)
    print("now at", [round(v, 2) for v in base.pose])


def navigate_to(place, timeout=120.0):
    """Drive to a named place, planning a route around obstacles."""
    x, y = PLACES[place]
    print(f"navigating to {place} ({x}, {y})")
    base.go_pose(geometry.pose(x=x, y=y, ek=0.0), timeout, ref_frame_id="map")
    print("now at", [round(v, 2) for v in base.pose])
# ---------- arm actions (tuned in the simulator) ----------
import rospy
from gazebo_msgs.srv import GetModelState

whole_body = robot.get("whole_body")
gripper = robot.get("gripper")

def block_pos(name="sweater"):
    """Simulator only: ground-truth position of a model (stands in for object detection)."""
    rospy.wait_for_service("/gazebo/get_model_state")
    r = rospy.ServiceProxy("/gazebo/get_model_state", GetModelState)(name, "world")
    p = r.pose.position
    return p.x, p.y, p.z

def _hand_to(x, y, z, ori, label=""):
    whole_body.move_end_effector_pose(
        geometry.Pose(geometry.Vector3(x=x, y=y, z=z), ori),
        ref_frame_id="map")
    h = whole_body.get_end_effector_pose(ref_frame_id="map").pos
    b = block_pos()
    print(f"  {label:<9} want ({x:.2f},{y:.2f},{z:.2f}) got ({h.x:.2f},{h.y:.2f},{h.z:.2f}) block ({b[0]:.2f},{b[1]:.2f},{b[2]:.2f})")

def pick(item="sweater", tries=2):
    """Pick an object from the table. Returns True if the gripper ends up holding something."""
    for attempt in range(1, tries + 1):
        bx, by, bz = block_pos(item)
        print(f"attempt {attempt}: {item} seen at ({bx:.2f}, {by:.2f}, {bz:.2f})")
        if abs(bz - 0.43) > 0.08:
            print("  the object is not on the table, giving up")
            return False
        base.go_abs(min(bx - 0.60, 4.70), by - 0.08, 0.0, 30.0)
        whole_body.move_to_neutral()
        gripper.command(1.0)
        ori = whole_body.get_end_effector_pose(ref_frame_id="map").ori
        _hand_to(bx - 0.30, by, bz + 0.15, ori, "behind")
        _hand_to(bx - 0.07, by, bz + 0.15, ori, "over")
        _hand_to(bx - 0.07, by, bz + 0.02, ori, "down")
        gripper.apply_force(1.0)
        _hand_to(bx - 0.07, by, bz + 0.17, ori, "lift")
        width = gripper.get_distance()
        held = 0.03 < width < 0.09
        print("  gripper width", round(width, 3), "-> held:", held)
        if held:
            return True
        gripper.command(1.0)
        whole_body.move_to_neutral()
    return False



import time

def hand_over(person="elliot"):
    """Hold the object out in front of the robot, then let go."""
    print("handing over to", person)
    bx, by, byaw = base.pose
    whole_body.move_to_neutral()
    ori = whole_body.get_end_effector_pose(ref_frame_id="map").ori
    _hand_to(bx + 0.55, by + 0.08, 0.85, ori, "offer")
    time.sleep(2)
    gripper.command(1.0)
    time.sleep(1)
    whole_body.move_to_neutral()
    return True

