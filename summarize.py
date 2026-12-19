import csv
import json
from pathlib import Path
from statistics import mean

root = Path("results")
times = []
passed = True
with (root / "summary.csv").open("w", newline="") as stream:
    writer = csv.writer(stream)
    writer.writerow(["run", "status", "corners", "sim_s", "error_mm", "path_m"])
    for run in (1, 2, 3):
        folder = root / str(run)
        data = json.loads((folder / "metrics.json").read_text())
        s, n, t, e, length = [data[k] for k in
                             ("status", "corners", "sim_s", "error_mm", "path_m")]
        writer.writerow([run, s, n, t, e, length])
        print(f"run={run} {s} corners={n} sim_s={t} error_mm={e} path_m={length}")
        times.append(t)
        passed &= s == "PASS" and n == 4 and 0 < t <= 45 and 0 <= e <= 15
        with (folder / "path.csv").open() as f:
            points = " ".join(
                f"{300+1000*float(p['x_m']):.2f},{300-1000*float(p['y_m']):.2f}"
                for p in csv.DictReader(f))
        if not points:
            raise SystemExit("Empty trajectory")
        svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 600">
<rect width="600" height="600" fill="white"/>
<g font-family="sans-serif" font-size="18" fill="#163456">
<text x="60" y="46">Webots / e-puck / Run {run}</text>
<rect x="100" y="100" width="400" height="400" fill="none"
 stroke="#92a2b3" stroke-width="2" stroke-dasharray="6 6"/>
<polyline points="{points}" stroke="#007575" fill="none" stroke-width="4"/>
<circle cx="100" cy="500" r="7" fill="#cc5021"/>
<text x="90" y="534">Start / Finish</text>
<text x="502" y="526">1</text><text x="502" y="91">2</text>
<text x="85" y="91">3</text>
<text x="90" y="572">{s} | {t} s | Error {e} mm | Path {length} m</text>
</g></svg>"""
        (folder / "trajectory.svg").write_text(svg)
print(f"mean_s={mean(times):.3f} spread_s={max(times)-min(times):.3f}")
if not passed:
    raise SystemExit("SITL failed")
