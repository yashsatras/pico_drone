#!/usr/env/python3

import itertools
import json
import math
import os
import threading

import cv2
import numpy as np
import rclpy
from rclpy.callback_groups import ReentrantCallbackGroup
from rclpy.executors import MultiThreadedExecutor
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, DurabilityPolicy

from geometry_msgs.msg import Pose, PoseArray
from sensor_msgs.msg import Image
from waypoint_navigation.srv import GetStableRoute, GetWaypoints

START = 'F6'
FLIGHT_Z = 13.0
ARENA_SIZE = 450  # Optimized resolution for high-speed OpenCV processing
GRID_LINES = 11
COLUMNS = 'ABCDEFGHIJK'


def image_to_bgr(msg):
    channels = {'rgb8': 3, 'bgr8': 3, 'rgba8': 4, 'bgra8': 4, 'mono8': 1}.get(msg.encoding)
    if channels is None:
        raise ValueError(f'unsupported image encoding {msg.encoding}')
    raw = np.frombuffer(bytes(msg.data), dtype=np.uint8).reshape(msg.height, msg.step)
    img = raw[:, :msg.width * channels].reshape(msg.height, msg.width, channels)
    conversion = {'rgb8': cv2.COLOR_RGB2BGR, 'rgba8': cv2.COLOR_RGBA2BGR,
                  'bgra8': cv2.COLOR_BGRA2BGR, 'mono8': cv2.COLOR_GRAY2BGR}.get(msg.encoding)
    return np.ascontiguousarray(img if conversion is None else cv2.cvtColor(img, conversion))


def detect_markers(image):
    dictionary = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_250)
    if hasattr(cv2.aruco, 'ArucoDetector'):
        detector = cv2.aruco.ArucoDetector(dictionary, cv2.aruco.DetectorParameters())
        corners, ids, rejected = detector.detectMarkers(image)
    else:
        params = cv2.aruco.DetectorParameters_create()
        corners, ids, rejected = cv2.aruco.detectMarkers(image, dictionary, parameters=params)
    return corners, ids


def warp_arena(image, corners):
    height, width = image.shape[:2]
    center = np.array([width / 2, height / 2], dtype=np.float32)
    markers = [((m[0]), float(np.linalg.norm(np.mean(m[0], axis=0) - center))) for m in corners]
    markers = sorted(markers, key=lambda m: m[1], reverse=True)[:4]

    arena_points = np.array([min(p, key=lambda pt: np.linalg.norm(pt - center)) for p, _ in markers], dtype=np.float32)
    s, d = arena_points.sum(axis=1), arena_points[:, 1] - arena_points[:, 0]
    ordered = np.array([
        arena_points[np.argmin(s)], arena_points[np.argmin(d)],
        arena_points[np.argmax(s)], arena_points[np.argmax(d)]
    ], dtype=np.float32)

    dest = np.array([[0, 0], [ARENA_SIZE - 1, 0], [ARENA_SIZE - 1, ARENA_SIZE - 1], [0, ARENA_SIZE - 1]], dtype=np.float32)
    return cv2.warpPerspective(image, cv2.getPerspectiveTransform(ordered, dest), (ARENA_SIZE, ARENA_SIZE))


def find_peaks(values, threshold, minimum_distance):
    peaks = []
    for i in range(1, len(values) - 1):
        if values[i] >= threshold and values[i] >= values[i - 1] and values[i] >= values[i + 1]:
            if not peaks or i - peaks[-1] >= minimum_distance:
                peaks.append(i)
            elif values[i] > values[peaks[-1]]:
                peaks[-1] = i
    return peaks


def estimate_spacing(points):
    if len(points) < 2:
        return None
    diffs = np.diff(points)
    diffs = diffs[(diffs > 20) & (diffs < 60)]
    return float(np.median(diffs)) if len(diffs) else None


def complete_grid(detected, spacing, size, count=GRID_LINES):
    margin = size / (count + 1)
    uniform = np.linspace(margin, size - margin, count)
    if len(detected) < 7 or spacing is None:
        return uniform
    detected = np.array(detected, dtype=np.float64)
    idx = np.round((detected - detected[0]) / spacing)
    slope, intercept = np.polyfit(idx, detected, 1)
    start = intercept % slope
    if start > slope / 2:
        start -= slope
    lines = start + np.arange(count) * slope
    if abs(slope - margin) > 0.15 * margin or abs(lines[0] - margin) > 0.5 * margin:
        return uniform
    return lines


def find_grid_lines(arena):
    gray = cv2.cvtColor(arena, cv2.COLOR_BGR2GRAY)
    _, mask = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    box = np.ones(5) / 5
    v_score = np.convolve(np.sum(mask > 0, axis=0), box, mode='same')
    h_score = np.convolve(np.sum(mask > 0, axis=1), box, mode='same')
    inside = lambda peaks: [p for p in peaks if 15 < p < ARENA_SIZE - 15]
    return complete_grid(inside(find_peaks(v_score, 60, 20)), estimate_spacing(inside(find_peaks(v_score, 60, 20))), ARENA_SIZE), \
           complete_grid(inside(find_peaks(h_score, 60, 20)), estimate_spacing(inside(find_peaks(h_score, 60, 20))), ARENA_SIZE)


def _blobs(mask, min_area):
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    out = []
    for c in contours:
        area = cv2.contourArea(c)
        if area < min_area:
            continue
        m = cv2.moments(c)
        if m['m00'] != 0:
            out.append((m['m10'] / m['m00'], m['m01'] / m['m00'], area, c))
    return out


def detect_critical(arena):
    hsv = cv2.cvtColor(arena, cv2.COLOR_BGR2HSV)
    mask = cv2.inRange(hsv, (0, 120, 80), (10, 255, 255)) | cv2.inRange(hsv, (170, 120, 80), (180, 255, 255))
    return [(cx, cy) for cx, cy, _, _ in _blobs(cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)), 40)]


def detect_stable(arena):
    hsv = cv2.cvtColor(arena, cv2.COLOR_BGR2HSV)
    mask = cv2.inRange(hsv, (18, 100, 120), (38, 255, 255))
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    return [(cx, cy) for cx, cy, _, _ in _blobs(mask, 40)]


def detect_obstacles(arena, v_max, min_area, max_area, survivors, expected=3):
    hsv = cv2.cvtColor(arena, cv2.COLOR_BGR2HSV)
    best = None
    scaled_min, scaled_max = min_area / 4, max_area / 4
    for v in range(int(v_max), 9, -15):
        mask = cv2.inRange(hsv, (0, 0, 0), (180, 255, v))
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        blobs = []
        bad_count = 0
        for c in contours:
            area = cv2.contourArea(c)
            if area < scaled_min:
                continue
            hull = cv2.convexHull(c)
            hull_area = max(cv2.contourArea(hull), 1.0)
            is_bad = any(cv2.pointPolygonTest(hull, x, False) >= 0 for x in survivors) or area > scaled_max or (area / hull_area < 0.8)
            if is_bad:
                bad_count += 1
            blobs.append((hull, area, is_bad))
        score = (bad_count, abs(len(blobs) - expected))
        if best is None or score < best[0]:
            best = (score, v, blobs)
        if not bad_count and len(blobs) == expected:
            break
    _, _, blobs = best
    filled = np.zeros(arena.shape[:2], np.uint8)
    hulls = []
    for hull, _, _ in blobs:
        cv2.fillPoly(filled, [hull], 255)
        hulls.append(hull)
    if any(b[2] for b in blobs):
        for x, y in survivors:
            cv2.circle(filled, (int(x), int(y)), 20, 0, -1)
    return filled, hulls


def nearest_intersection(cx, cy, xs, ys):
    return f'{COLUMNS[int(np.argmin(np.abs(xs - cx)))]}{int(np.argmin(np.abs(ys - cy))) + 1}'


def corner_points(blocked, push=3.0):
    h, w = blocked.shape
    contours, _ = cv2.findContours(blocked.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    out = []
    for c in contours:
        if cv2.contourArea(c) < 150:
            continue
        poly = cv2.approxPolyDP(c, 0.012 * cv2.arcLength(c, True), True).reshape(-1, 2).astype(np.float64)
        centre = poly.mean(axis=0)
        for v in poly:
            d = v - centre
            n = float(np.hypot(*d))
            if n >= 1.0:
                x, y = v + d / n * push
                if 30 <= x <= w - 30 and 30 <= y <= h - 30 and not blocked[int(round(y)), int(round(x))]:
                    out.append((float(x), float(y)))
    return out


class RoutePlanner:
    def __init__(self, names, pix, wy, blocked, hard, forced, escape_px=6.0, zone_px=40.0, zone_penalty=4.0):
        self.names, self.pix, self.wy = list(names), np.asarray(pix, dtype=np.float64), np.asarray(wy, dtype=np.float64)
        self.blocked, self.hard, self.zone_penalty, self.zone_px, self.escape_px = blocked, hard, zone_penalty, zone_px, escape_px
        n = len(self.names)
        a, b = np.hstack([self.pix, np.ones((n, 1))]), np.hstack([self.wy, np.ones((n, 1))])
        self.pix_to_wy = np.linalg.lstsq(a, self.wy, rcond=None)[0]
        self.wy_to_pix = np.linalg.lstsq(b, self.pix, rcond=None)[0]
        h, w = blocked.shape
        ix, iy = np.clip(np.rint(self.pix[:, 0]).astype(int), 0, w - 1), np.clip(np.rint(self.pix[:, 1]).astype(int), 0, h - 1)
        in_zone = blocked[iy, ix]
        forced_set = set(forced)
        self.usable = np.array([(not in_zone[i]) or (i in forced_set) for i in range(n)])
        self.base = np.full((n, n), np.inf)
        np.fill_diagonal(self.base, 0.0)
        for i in range(n):
            if not self.usable[i]: continue
            for j in range(i + 1, n):
                if not self.usable[j]: continue
                ok, run_px = self.segment_clear(self.pix[i], self.pix[j])
                if ok:
                    d = float(np.hypot(*(self.wy[i] - self.wy[j])))
                    d_px = float(np.hypot(*(self.pix[i] - self.pix[j])))
                    self.base[i, j] = self.base[j, i] = d + (self.zone_penalty * run_px * d / d_px if d_px > 0 else 0.0)

    def segment_clear(self, p, q):
        h, w = self.blocked.shape
        d = float(np.hypot(q[0] - p[0], q[1] - p[1]))
        n = max(int(d / 3.0) + 2, 2)
        step_px = d / (n - 1)
        t = np.linspace(0.0, 1.0, n)
        xs = np.clip(np.rint(p[0] + t * (q[0] - p[0])).astype(int), 0, w - 1)
        ys = np.clip(np.rint(p[1] + t * (q[1] - p[1])).astype(int), 0, h - 1)

        def inner(hit, max_run_px):
            lo = 0
            while lo < n and hit[lo]: lo += 1
            if lo == n: return None
            hi = n
            while hit[hi - 1]: hi -= 1
            if lo * step_px > max_run_px or (n - hi) * step_px > max_run_px: return None
            return hit[lo:hi]

        mid = inner(self.hard[ys, xs], self.escape_px)
        if mid is None or mid.any(): return False, 0.0
        zone_hit = self.blocked[ys, xs]
        mid = inner(zone_hit, self.zone_px)
        if mid is None or mid.any(): return False, 0.0
        return True, float(zone_hit.sum()) * step_px

    def to_pixel(self, x, y):
        return np.array([x, y, 1.0]) @ self.wy_to_pix

    def solve(self, start_wy=None):
        n = len(self.names)
        if start_wy is None:
            length, s = self.base.copy(), None
        else:
            sp = self.to_pixel(*start_wy)
            length = np.full((n + 1, n + 1), np.inf)
            length[:n, :n] = self.base
            length[n, n] = 0.0
            for j in range(n):
                if self.usable[j]:
                    ok, run_px = self.segment_clear(sp, self.pix[j])
                    if ok:
                        d = float(np.hypot(*(start_wy - self.wy[j])))
                        d_px = float(np.hypot(*(sp - self.pix[j])))
                        length[n, j] = d + (self.zone_penalty * run_px * d / d_px if d_px > 0 else 0.0)
            s = n
        m = length.shape[0]
        nxt = np.where(np.isfinite(length), np.arange(m)[None, :], -1)
        dist = length
        for k in range(m):
            alt = dist[:, k:k + 1] + dist[k:k + 1, :]
            better = alt < dist - 1e-9
            if better.any():
                dist = np.where(better, alt, dist)
                nxt = np.where(better, np.broadcast_to(nxt[:, k:k + 1], (m, m)), nxt)
        return dist, nxt, s

    def tour_length(self, dist, start, order, end=None):
        return sum(dist[prev, node] for prev, node in zip([start] + list(order), list(order) + ([end] if end is not None else [])))

    def best_order(self, dist, start, stops, end=None):
        best, best_len = list(stops), float('inf')
        for order in itertools.permutations(stops):
            length = self.tour_length(dist, start, order, end)
            if length < best_len:
                best, best_len = list(order), length
        return best, best_len

    def plan_critical(self, start, crit, stable, home, slack):
        dist, nxt, _ = self.solve()
        rows = []
        for order in itertools.permutations(crit):
            crit_len = self.tour_length(dist, start, order)
            _, rest = self.best_order(dist, order[-1], stable, home) if stable else (None, dist[order[-1], home])
            rows.append((crit_len, crit_len + rest, list(order)))
        shortest = min(r[0] for r in rows)
        chosen = min([r for r in rows if r[0] <= shortest * (1.0 + slack) + 1e-9], key=lambda r: r[1])
        return self.expand(nxt, start, self.wy[start], chosen[2])

    def plan_stable(self, start_wy, stable, home):
        dist, nxt, s = self.solve(start_wy)
        order, length = self.best_order(dist, s, stable, home)
        return self.expand(nxt, s, np.asarray(start_wy, dtype=np.float64), order + [home]) if np.isfinite(length) else None

    def expand(self, nxt, start, start_xy, targets):
        chain, prev = [], start
        for t in targets:
            p = self.path(nxt, prev, t)
            if p is None: return None
            chain.extend([(node, node == t) for node in p[1:]])
            prev = t
        cleaned, last_xy = [], np.asarray(start_xy, dtype=np.float64)
        for idx, (node, is_stop) in enumerate(chain):
            if not is_stop and idx + 1 < len(chain):
                b, c = self.wy[node], self.wy[chain[idx + 1][0]]
                cross = (b[0] - last_xy[0]) * (c[1] - b[1]) - (b[1] - last_xy[1]) * (c[0] - b[0])
                dot = (b[0] - last_xy[0]) * (c[0] - b[0]) + (b[1] - last_xy[1]) * (c[1] - b[1])
                if abs(cross) < 1e-6 and dot > 0: continue
            cleaned.append((node, is_stop))
            last_xy = self.wy[node]
        return cleaned

    @staticmethod
    def path(nxt, a, b):
        if a == b: return [a]
        if nxt[a, b] < 0: return None
        out = [a]
        while a != b:
            a = int(nxt[a, b])
            out.append(a)
        return out


def cleaned_route(names, wy, chain):
    return [(names[node] if is_stop else f'via_{names[node]}', float(wy[node][0]), float(wy[node][1])) for node, is_stop in chain]


class WaypointService(Node):
    def __init__(self):
        super().__init__('waypoint_service')
        self.declare_parameter('grid_json', '~/pico_ws/src/swift_pico/src/grid_whycode_coordinates.json')
        self.declare_parameter('request_timeout', 30.0)
        self.declare_parameter('debug_dir', '')
        self.declare_parameter('clearance_cells', 0.5)
        self.declare_parameter('min_clearance_cells', 0.3)
        self.declare_parameter('order_slack', 0.0)
        self.declare_parameter('obstacle_v_max', 50)
        self.declare_parameter('obstacle_min_area', 8000)
        self.declare_parameter('obstacle_max_area', 28000)

        with open(os.path.expanduser(self.get_parameter('grid_json').value)) as f:
            self.grid = json.load(f)

        self.critical_route, self.planner, self.stable_idx, self.home_idx = [], None, [], None
        self.route_ready = threading.Event()
        
        group = ReentrantCallbackGroup()
        qos = QoSProfile(depth=1, reliability=ReliabilityPolicy.RELIABLE, durability=DurabilityPolicy.TRANSIENT_LOCAL)
        self.image_sub = self.create_subscription(Image, '/image_raw', self.image_callback, qos, callback_group=group)
        self.create_service(GetWaypoints, 'get_waypoints', self.handle_request, callback_group=group)
        self.create_service(GetStableRoute, 'get_stable_route', self.handle_stable_request, callback_group=group)

    def image_callback(self, msg):
        if self.route_ready.is_set(): return
        try:
            image = image_to_bgr(msg)
        except Exception:
            return

        corners, ids = detect_markers(image)
        if ids is None or len(corners) < 4: return

        arena = warp_arena(image, corners)
        xs, ys = find_grid_lines(arena)
        pitch = float(np.mean(np.diff(xs)))

        critical_px, stable_px = detect_critical(arena), detect_stable(arena)
        obstacle_mask, _ = detect_obstacles(arena, self.get_parameter('obstacle_v_max').value,
                                            self.get_parameter('obstacle_min_area').value,
                                            self.get_parameter('obstacle_max_area').value,
                                            critical_px + stable_px)

        def name_all(centres, kind):
            found = []
            for cx, cy in centres:
                name = nearest_intersection(cx, cy, xs, ys)
                if name not in self.grid or name == START or name in [f[0] for f in found]:
                    self.get_logger().warn(f'{kind} blob at px ({cx:.0f},{cy:.0f}) -> {name} DROPPED (not in grid / START / duplicate node)')
                    continue
                found.append((name, cx, cy))
            return found

        self.get_logger().info(f'raw blobs: {len(critical_px)} critical, {len(stable_px)} stable')
        critical, stable = name_all(critical_px, 'critical'), name_all(stable_px, 'stable')
        self.get_logger().info(f'critical nodes: {[n for n, _, _ in critical]}  stable nodes: {[n for n, _, _ in stable]}')
        taken = {n for n, _, _ in critical}
        stable = [s for s in stable if s[0] not in taken]

        names = [n for n in self.grid if len(n) >= 2 and n[0] in COLUMNS and n[1:].isdigit() and 1 <= int(n[1:]) <= GRID_LINES]
        pix = [(xs[COLUMNS.index(n[0])], ys[int(n[1:]) - 1]) for n in names]
        wy = [(self.grid[n]['x'], self.grid[n]['y']) for n in names]
        index = {n: i for i, n in enumerate(names)}
        must = [index[n] for n, _, _ in critical + stable] + [index[START]]

        crit_idx = [index[n] for n, _, _ in critical]
        stable_idx = [index[n] for n, _, _ in stable]
        home = index[START]

        tries = [float(self.get_parameter('clearance_cells').value), float(self.get_parameter('min_clearance_cells').value)]
        hard = cv2.dilate(obstacle_mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * int(0.1 * pitch) + 1,) * 2)) > 0
        ctx = {'names': names, 'pix': pix, 'wy': wy, 'obstacle_mask': obstacle_mask, 'hard': hard, 'must': must, 'pitch': pitch}
        
        planner, chain, used = None, None, None
        for clearance in tries:
            planner, _, _ = self.make_planner(ctx, clearance)
            chain = (planner.plan_critical(home, crit_idx, stable_idx, home, float(self.get_parameter('order_slack').value)) if crit_idx else [])
            if chain is not None and (not stable_idx or planner.plan_stable(wy[home], stable_idx, home) is not None):
                used = clearance
                break
            chain = None

        if chain is None:
            self.get_logger().warn(f'no route found at clearances {tries} cells; waiting for next image')
            return
        self.get_logger().info(f'route planned with {used} cells clearance')

        self.planner, self.stable_idx, self.home_idx = planner, stable_idx, home
        self.plan_ctx = ctx
        self.fallback_clearances = [0.2]
        self.fallback_planners = {}
        self.critical_route = cleaned_route(planner.names, planner.wy, chain) if crit_idx else []
        self.get_logger().info(f'critical route: {[n for n, _, _ in self.critical_route]}')
        self.route_ready.set()
        self.destroy_subscription(self.image_sub)

    def make_planner(self, ctx, clearance):
        r = max(1, int(round(clearance * ctx['pitch'])))
        blocked = cv2.dilate(ctx['obstacle_mask'], cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))) > 0
        names, pix, wy = list(ctx['names']), list(ctx['pix']), list(ctx['wy'])
        corners = corner_points(blocked)
        if corners:
            a = np.hstack([np.asarray(pix, dtype=np.float64), np.ones((len(pix), 1))])
            to_wy = np.linalg.lstsq(a, np.asarray(wy, dtype=np.float64), rcond=None)[0]
            for k, (x, y) in enumerate(corners):
                names.append(f'X{k + 1}')
                pix.append((x, y))
                wy.append(tuple(np.array([x, y, 1.0]) @ to_wy))
        return RoutePlanner(names, pix, wy, blocked, ctx['hard'], ctx['must'], zone_px=2.5 * r), blocked, r

    def handle_request(self, request, response):
        if not request.get_waypoints or not self.route_ready.wait(timeout=self.get_parameter('request_timeout').value):
            return response
        array = PoseArray()
        array.header.stamp, array.header.frame_id = self.get_clock().now().to_msg(), 'whycode'
        for name, x, y in self.critical_route:
            pose = Pose()
            pose.position.x, pose.position.y, pose.position.z, pose.orientation.w = float(x), float(y), float(FLIGHT_Z), 1.0
            array.poses.append(pose)
            response.marker_ids.append(name)
        response.waypoints = array
        return response

    def handle_stable_request(self, request, response):
        if not self.route_ready.wait(timeout=self.get_parameter('request_timeout').value): return response
        p = request.current_pose.position
        start = (float(p.x), float(p.y)) if math.isfinite(p.x) and math.isfinite(p.y) else (float(self.grid[START]['x']), float(self.grid[START]['y']))
        
        planner, chain = self.planner, self.planner.plan_stable(start, self.stable_idx, self.home_idx)
        for c in self.fallback_clearances:
            if chain is not None: break
            if c not in self.fallback_planners: self.fallback_planners[c] = self.make_planner(self.plan_ctx, c)[0]
            planner = self.fallback_planners[c]
            chain = planner.plan_stable(start, self.stable_idx, self.home_idx)
            self.get_logger().warn(f'stable route needed fallback clearance {c} cells (found: {chain is not None})')
        if chain is None: return response
        
        array = PoseArray()
        array.header.stamp, array.header.frame_id = self.get_clock().now().to_msg(), 'whycode'
        for name, x, y in cleaned_route(planner.names, planner.wy, chain):
            pose = Pose()
            pose.position.x, pose.position.y, pose.position.z, pose.orientation.w = float(x), float(y), float(FLIGHT_Z), 1.0
            array.poses.append(pose)
            response.marker_ids.append(name)
        response.waypoints = array
        return response


def main(args=None):
    rclpy.init(args=args)
    node = WaypointService()
    executor = MultiThreadedExecutor()
    executor.add_node(node)
    try:
        executor.spin()
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok(): rclpy.shutdown()


if __name__ == '__main__':
    main()
