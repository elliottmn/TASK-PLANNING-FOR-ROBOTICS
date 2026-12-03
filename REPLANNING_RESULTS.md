# Replanning results (3 Dec 2026)

Executor: when a move fails, the link is added to a blocked list that is never used again,
the planner is run again from the last known place (holding the item if picked), and the new
plan is loaded. It stops cleanly when there is no route, and gives up after 3 replans.

| Test | Setup | Result |
|---|---|---|
| 1 | Pretend block on south_hall-kitchen, tree map (single route) | Planner says NO PLAN, executor stops cleanly |
| 2 | Loop link south_hall-dining added, same block | Planner finds detour: south_hall, dining, hand_over |
| 3 | Real obstacle on kitchen stop, drive only | Kitchen fails, replan, dining reached, plan finished (1 replan) |
| 4 | Full run with pick, planner uses shortcut | Success, 0 replans (9 steps) |
| 5 | Full run with pick, real obstacle on kitchen stop | Kitchen failed, replanned correctly; dining drive then failed (navigation: cannot plan); stopped cleanly. Gazebo window also crashed (X11), cause unconfirmed |
| 6 | Drive only: south_hall, kitchen, dining with the obstacle | Kitchen failed (robot stopped at 4.16, 1.84), dining then OK |
| 7 | Full run with pick (held, gripper width 0.055), real obstacle on kitchen stop, kitchen-first plan | Success: kitchen failed, replanned from south_hall, dining reached, hand-over done, plan finished, 1 replan |

Notes:
- First plan was forced through the kitchen by blocking the shortcut in the planner, so the detour could be shown.
- The map was a tree before the south_hall-dining link; with no loop, any blocked link gives NO PLAN.
- After a failed move the robot is not exactly at the last place; navigation plans from the real position.
- Test 5 failed once and test 7 succeeded with the same setup, so the arm plus obstacle run is not yet fully reliable. Cause of test 5 unconfirmed (display crash, or carried block).
