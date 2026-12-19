import csv
import json
from math import atan2, hypot
from pathlib import Path
from controller import Supervisor
from route import GOALS, LIMIT, TOLERANCE, command

robot = Supervisor()
body = robot.getSelf()
step = int(robot.getBasicTimeStep())
left, right = [robot.getDevice(s + " wheel motor") for s in ("left", "right")]
for motor in (left, right):
    motor.setPosition(float("inf"))
    motor.setVelocity(0.0)

out = Path("/results")
count = 0
start = previous = None
length = 0.0
with (out / "path.csv").open("w", newline="") as stream:
    log = csv.writer(stream)
    log.writerow(["time_s", "x_m", "y_m", "reached"])
    while robot.step(step) != -1:
        x, y, _ = body.getPosition()
        r = body.getOrientation()
        t = robot.getTime()
        if start is None:
            start = previous = (x, y)
        length += hypot(x - previous[0], y - previous[1])
        previous = (x, y)
        log.writerow([t, x, y, count])
        if t > LIMIT or count == len(GOALS):
            break
        a, b, reached = command(x, y, atan2(r[3], r[0]), GOALS[count])
        left.setVelocity(a)
        right.setVelocity(b)
        if reached:
            count += 1
            print(f"Corner {count}: x={x:.4f} y={y:.4f} t={t:.3f}", flush=True)

error = hypot(x - start[0], y - start[1])
ok = count == 4 and t <= LIMIT and error <= TOLERANCE
result = dict(status="PASS" if ok else "FAIL", corners=count,
              sim_s=round(t, 3), error_mm=round(error * 1000, 2),
              path_m=round(length, 4))
(out / "metrics.json").write_text(json.dumps(result, indent=2))
print(result, flush=True)
robot.simulationQuit(0 if ok else 1)
