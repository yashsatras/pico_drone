#!/usr/bin/env python3
"""Summarise a pico_server CSV per goal.  Usage: python3 analyze_csv.py [file.csv]   (default: newest in ~/pico_logs)"""
import csv, glob, math, os, sys

def newest():
    files = sorted(glob.glob(os.path.expanduser('~/pico_logs/*_server.csv')))
    if not files: sys.exit('no CSV found in ~/pico_logs')
    return files[-1]

path = sys.argv[1] if len(sys.argv) > 1 else newest()
rows = list(csv.DictReader(open(path)))
print(f'file: {path}   rows: {len(rows)}')
has_yaw = 'yaw_deg' in rows[0]
if not has_yaw: print('(no yaw column: this CSV is from the OLD server file)')

goals = {}
for r in rows: goals.setdefault(int(r['goal']), []).append(r)
f = lambda r, k: float(r[k])

print(f"\n{'goal':>4} {'dur_s':>6} {'yaw0':>6} {'yawEnd':>7} {'yawRange':>8} {'max|ex|':>8} {'max|ey|':>8} "
      f"{'des_z min..max':>16} {'z min..max':>14} {'stale%':>6} {'maxR':>5}")
for g, rs in sorted(goals.items()):
    t = [f(r, 't') for r in rs]
    ex = [f(r, 'x') - f(r, 'des_x') for r in rs]; ey = [f(r, 'y') - f(r, 'des_y') for r in rs]
    dz = [f(r, 'des_z') for r in rs]; z = [f(r, 'z') for r in rs]
    stale = 100.0 * sum(1 for r in rs if r['fresh'] == '0') / len(rs)
    maxr = max(math.hypot(a, b) for a, b in zip(ex, ey))
    if has_yaw:
        yaw = [f(r, 'yaw_deg') for r in rs]
        un = [yaw[0]]                                   # unwrap
        for y in yaw[1:]:
            d = (y - un[-1] + 180) % 360 - 180
            un.append(un[-1] + d)
        ys, ye, yr = f'{un[0]:6.1f}', f'{un[-1]:7.1f}', f'{max(un) - min(un):8.1f}'
    else: ys, ye, yr = '   n/a', '    n/a', '     n/a'
    print(f'{g:>4} {t[-1]-t[0]:6.1f} {ys} {ye} {yr} {max(map(abs, ex)):8.2f} {max(map(abs, ey)):8.2f} '
          f'{min(dz):7.2f}..{max(dz):<7.2f} {min(z):6.2f}..{max(z):<6.2f} {stale:6.1f} {maxr:5.2f}')

print('\nHow to read it:')
print(' * yawRange > ~15 deg inside a goal      -> yaw drift: roll/pitch point the wrong way -> orbiting. Set USE_YAW_COMP = True.')
print(' * des_z max stuck ~13.55 on save goals  -> ground clamp is still capping the setpoint (check ground_z column).')
print(' * stale% > ~5                           -> marker dropouts: hold timers keep restarting, roll/pitch go neutral.')
print(' * max|ex|/max|ey| > 0.5 with small yaw  -> plain x/y oscillation: gains / derivative noise.')
print(' * maxR growing over time within a goal  -> diverging spiral (leaves the arena).')
