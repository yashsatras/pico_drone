#!/usr/env/python3

import json
import math
import os
import time
import rclpy
from rclpy.action import ActionServer, CancelResponse, GoalResponse
from rclpy.callback_groups import ReentrantCallbackGroup
from rclpy.executors import MultiThreadedExecutor
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped
from swift_msgs.msg import SwiftMsgs
from whycode_interfaces.msg import MarkerArray
from error_msg.msg import Error
from std_msgs.msg import Header
from waypoint_navigation.action import NavToWaypoint


class PicoServer(Node):
    # =====================================================================================
    #   TUNING PANEL  -  Optimized for high score: eliminate hold resets & smooth cornering
    #   Score reminder: speed marks = 26*(1 - landing_time/150); every second saved = +0.17 pts.
    #   Judge box = +-0.40 around survivor. Visit = 1.0s, Save = 2.0s, Hover = 1.0s.
    # =====================================================================================

    # ---- 1. SPEED
    CRUISE_SPEED = 6.3     # carrot speed (units/s) - matched to verified safe speed
    MAX_LEAD = 6.3         # max carrot lead
    VIA_LEAD = 2.2         # lead floor at via_ corner points (smooth cornering without drifting wide)
    STOP_LEAD = 0.9        # lead floor when approaching a survivor/F6
    LEAD_SLOPE = 0.9       # reliable braking slope

    # ---- 2. DAMPING / DRIVE
    KP_XY = 70.0           # position gain x/y
    KD_XY = 3700.0         # damping x/y (Kd / sqrt(Kp) ~ 442)
    KP_Z, KD_Z = 120.0, 5000.0   # altitude gains

    # ---- 3. STOPPING
    STOP_OVERSHOOT = 0.3   # low overshoot to ensure the drone never crosses arena bounds
    STOP_SNAP = 0.7        # snap-back distance

    # ---- 4. ACCURACY (Judge box is +-0.40 on x, y, z)
    VISIT_TOL_XY, VISIT_TOL_Z = 0.36, 0.36   # starts visit timer immediately upon entering judge box
    VISIT_S, VISIT_PAD = 1.0, 0.08           # holds 1.08s (safely satisfies >= 1.00s judge requirement)
    HOLD_TOL, HOLD_PAD = 0.38, 0.06          # holds 2.06s within +-0.38 (prevents timer resets)
    SAVE_S, SAVE_DEPTH = 2.0, 1.0            # judge rules: 2 s hold, 1 unit below visit height
    SAVE_DIVE, SAVE_SWITCH = 0.0, 0.2        # direct descent to Z=14 to avoid bottom overshoot & bounce

    # ---- 5. LANDING
    LAND_RATE = 2.8        # descent speed (units/s) for final landing
    LAND_DONE_MARGIN, LAND_TIMEOUT_S, LAND_DROP_FALLBACK = 0.40, 30.0, 4.0

    # ---- 6. SAFETY
    TRANSIT_TOL, TRANSIT_TOL_Z = 0.60, 0.60  # cornering tolerance for via_ points
    ARENA_LIM = 6.4                          # setpoint clamp (grid reaches +-6.13, covers all columns A-K)
    GROUND_MARGIN = 0.45                     # ground margin in flight
    CROSS_OK, CROSS_BAD, MIN_LEAD = 0.55, 1.2, 1.6
                         # Off-line protection: beyond CROSS_OK units from the planned line the lead shrinks,
                         # reaching MIN_LEAD at CROSS_BAD. Lower CROSS_OK = more cautious, slower.
    MARKER_STALE_S = 0.2 # marker older than this -> roll/pitch go neutral (prevents runaway on lost tracking).
    GOAL_TIMEOUT_S, FEEDBACK_S = 60.0, 0.1
    F6_MATCH, HOME_RADIUS = 0.15, 0.3

    def __init__(self):
        super().__init__('pico_server')
        self.current_state, self.desired_state, self.current_orientation = [0.0, 0.0, 0.0], [0.0, 0.0, 13.0], [0.0, 0.0, 0.0, 1.0]
        self.marker_received, self.last_marker_t, self.home_xy, self.ground_z = False, -1e9, None, None
        self.goal_seq, self.landing, self.landed = 0, False, False
        self.leg_origin = None  # last completed waypoint (xy), so legs follow the planned line
        self.gap_t, self.marker_dt, self._last_fb = -1e9, 0.05, 0.0

        self.declare_parameter('ground_z', 0.0)
        # tuning knobs (ros2 run ... --ros-args -p max_lead:=2.5 -p cruise_speed:=2.5)
        self.declare_parameter('cruise_speed', self.CRUISE_SPEED)  # carrot speed, units/s
        self.declare_parameter('max_lead', self.MAX_LEAD)          # carrot lead; drone speed ~ 0.5*lead
        self.declare_parameter('transit_tol', self.TRANSIT_TOL)    # xy tolerance for via_ corners
        self.declare_parameter('land_rate', self.LAND_RATE)
        self.declare_parameter('grid_json', '~/pico_ws/src/swift_pico/src/grid_whycode_coordinates.json')
        
        self.f6_xy = None
        try:
            with open(os.path.expanduser(self.get_parameter('grid_json').value)) as f:
                f6 = json.load(f)['F6']
                self.f6_xy = [float(f6['x']), float(f6['y'])]
        except Exception: pass

        self.cmd = SwiftMsgs()
        self.cmd.rc_roll = self.cmd.rc_pitch = self.cmd.rc_yaw = self.cmd.rc_throttle = 1500
        self.Kp, self.Ki, self.Kd = [self.KP_XY, self.KP_XY, self.KP_Z], [0.0, 0.0, 0.5], [self.KD_XY, self.KD_XY, self.KD_Z]
        self.axis_map, self.sign = [1, 0, 2], [-1, -1, 1]
        self.base_value, self.min_values, self.max_values, self.max_i_out = 1500, [1000]*3, [2000]*3, 150.0
        self.error, self.error_sum, self.d_axis, self.prev_meas, self.filt_pos = [0.0]*3, [0.0]*3, [0.0]*3, [0.0]*3, [0.0]*3
        self.pos_alpha, self.d_alpha = [1.0, 1.0, 0.4], [0.6, 0.6, 0.2]
        self.use_yaw, self.yaw, self.desired_yaw, self.prev_yaw_err = False, 0.0, 0.0, 0.0

        self.sample_time = 0.033
        self.group = ReentrantCallbackGroup()
        self.command_pub = self.create_publisher(SwiftMsgs, '/drone_command', 10)
        self.pos_error_pub = self.create_publisher(Error, '/pos_error', 10)
        self.heartbeat_pub = self.create_publisher(Header, '/controller_heartbeat', 10)
        self.create_subscription(MarkerArray, '/whycode_node/markers', self.whycode_callback, 1, callback_group=self.group)

        self.publish_heartbeat()
        self.create_timer(0.1, self.publish_heartbeat, callback_group=self.group)
        time.sleep(0.1)
        self.arm()
        self.create_timer(self.sample_time, self.pid, callback_group=self.group)

        self.action_server = ActionServer(
            self, NavToWaypoint, 'waypoint_navigation',
            execute_callback=self.execute_callback,
            goal_callback=lambda req: GoalResponse.REJECT if self.landed else GoalResponse.ACCEPT,
            cancel_callback=lambda req: CancelResponse.REJECT if self.landing else GoalResponse.ACCEPT,
            callback_group=self.group)

    def publish_heartbeat(self):
        hb = Header()
        hb.stamp, hb.frame_id = self.get_clock().now().to_msg(), 'pico_controller_active'
        self.heartbeat_pub.publish(hb)

    def disarm(self):
        self.cmd.rc_roll = self.cmd.rc_yaw = self.cmd.rc_pitch = self.cmd.rc_throttle = self.cmd.rc_aux4 = 1000
        self.command_pub.publish(self.cmd)

    def arm(self):
        self.disarm()
        self.cmd.rc_roll = self.cmd.rc_pitch = self.cmd.rc_yaw = self.cmd.rc_throttle = 1500
        self.cmd.rc_aux4 = 2000
        self.command_pub.publish(self.cmd)

    def whycode_callback(self, msg):
        if not msg.markers: return
        pose = msg.markers[0].position
        self.current_state = [pose.position.x, pose.position.y, pose.position.z]
        t = self.get_clock().now().nanoseconds * 1e-9
        dt = t - self.last_marker_t
        if dt >= 1.0 or dt > max(0.06, 2.5 * self.marker_dt):
            self.gap_t = t  # marker was lost for a moment: any running hold must restart
            if dt < 0.5: self.marker_dt = 0.98 * self.marker_dt + 0.02 * dt
        else:
            self.marker_dt = 0.9 * self.marker_dt + 0.1 * dt
        self.last_marker_t = t
        q = pose.orientation
        self.yaw = math.atan2(2.0 * (q.w * q.z + q.x * q.y), 1.0 - 2.0 * (q.y * q.y + q.z * q.z))
        self.current_orientation = [q.x, q.y, q.z, q.w]
        if not self.marker_received:
            self.desired_yaw = self.yaw
            self.filt_pos, self.prev_meas, self.d_axis = list(self.current_state), list(self.current_state), [0.0]*3
            self.home_xy, self.ground_z = [self.current_state[0], self.current_state[1]], self.current_state[2]
            self.desired_state = [self.home_xy[0], self.home_xy[1], self.desired_state[2]]
            self.marker_received = True

    def pid(self):
        if not self.marker_received:
            self.command_pub.publish(self.cmd)
            return
        if self.landed:
            self.disarm()
            return

        for ax in range(3):
            self.filt_pos[ax] = self.pos_alpha[ax] * self.current_state[ax] + (1.0 - self.pos_alpha[ax]) * self.filt_pos[ax]
            self.d_axis[ax] = self.d_alpha[ax] * (self.filt_pos[ax] - self.prev_meas[ax]) + (1.0 - self.d_alpha[ax]) * self.d_axis[ax]
        self.prev_meas = list(self.filt_pos)

        des = list(self.desired_state)
        lim = self.ARENA_LIM
        des[0], des[1] = max(-lim, min(lim, des[0])), max(-lim, min(lim, des[1]))
        if not self.landing and self.ground_z:
            des[2] = min(des[2], self.ground_z - self.GROUND_MARGIN)  # never command into the ground
        for c in range(3):
            ax = self.axis_map[c]
            err = self.filt_pos[ax] - des[ax]
            self.error[c] = err
            out = self.Kp[c] * err + self.Ki[c] * self.error_sum[c] + self.Kd[c] * self.d_axis[ax]
            raw_cmd = self.base_value + self.sign[c] * out
            final = max(self.min_values[c], min(self.max_values[c], raw_cmd))
            if not ((raw_cmd != final) and (out * err > 0)):
                self.error_sum[c] += err
                if self.Ki[c] > 0:
                    limit = self.max_i_out / self.Ki[c]
                    self.error_sum[c] = max(-limit, min(limit, self.error_sum[c]))
            if c < 2 and not self._fresh():  # stale marker: level the drone instead of chasing an old position
                final = self.base_value
                self.error_sum[c] = 0.0
            if c == 0: self.cmd.rc_roll = int(final)
            elif c == 1: self.cmd.rc_pitch = int(final)
            else: self.cmd.rc_throttle = int(final)

        self.command_pub.publish(self.cmd)

    def _now(self):
        return self.get_clock().now().nanoseconds * 1e-9

    def _fresh(self):
        return (self._now() - self.last_marker_t) <= self.MARKER_STALE_S

    def _tick(self, goal_handle, seq, t0):
        """Called by every wait loop. Handles cancel / supersede / timeout and publishes feedback.
        Returns a Result when the goal must end, else None."""
        now = self._now()
        res = NavToWaypoint.Result(hov_time=int(round(now - t0)))
        if goal_handle.is_cancel_requested:
            if seq == self.goal_seq:  # never clobber the setpoint of a newer goal
                self.desired_state = list(self.filt_pos)  # hold where we are
            goal_handle.canceled()
            return res
        if seq != self.goal_seq or now - t0 > self.GOAL_TIMEOUT_S:
            goal_handle.abort()
            return res
        if now - self._last_fb >= self.FEEDBACK_S:
            self._last_fb = now
            fb = NavToWaypoint.Feedback()
            fb.current_waypoint.header.stamp = self.get_clock().now().to_msg()
            fb.current_waypoint.header.frame_id = 'whycode'
            fp = fb.current_waypoint.pose
            fp.position.x, fp.position.y, fp.position.z = self.current_state
            fp.orientation.w = 1.0
            goal_handle.publish_feedback(fb)
        return None

    def _inside(self, ref, tols):
        return self._fresh() and all(abs(self.current_state[i] - ref[i]) <= tols[i] for i in range(3))

    def _save(self, goal_handle, seq, t0, target):
        """Save: descend to Z+1 and hold 2 s inside the box (restart on leaving it or on marker loss)."""
        save = [target[0], target[1], target[2] + self.SAVE_DEPTH]
        self.desired_state = [save[0], save[1], save[2] + self.SAVE_DIVE]  # z grows downward
        self.error_sum[0] = self.error_sum[1] = 0.0
        start = None
        while rclpy.ok():
            stop = self._tick(goal_handle, seq, t0)
            if stop is not None: return stop
            if self.current_state[2] >= save[2] - self.SAVE_SWITCH:
                self.desired_state[2] = save[2]  # close enough: settle on the true save depth
            if self._inside(save, [self.HOLD_TOL] * 3):
                now = self._now()
                if start is None or self.gap_t >= start: start = now
                if now - start >= self.SAVE_S + self.HOLD_PAD:
                    goal_handle.succeed()
                    return NavToWaypoint.Result(hov_time=int(round(now - t0)))
            else: start = None
            time.sleep(0.005)

    def _land(self, goal_handle, t0):
        z = self.current_state[2]
        ground = float(self.get_parameter('ground_z').value) or self.ground_z or (z + self.LAND_DROP_FALLBACK)
        rate = float(self.get_parameter('land_rate').value)
        self.landing = True  # cancels are rejected from here on
        z_cmd, t_prev = z, self._now()
        t_land = now = t_prev
        while rclpy.ok():
            now = self._now()
            z_cmd = min(ground, z_cmd + rate * (now - t_prev))
            t_prev = now
            self.desired_state[2] = z_cmd
            if self.current_state[2] >= ground - self.LAND_DONE_MARGIN or now - t_land > self.LAND_TIMEOUT_S: break
            time.sleep(0.005)
        self.landed = True
        self.disarm()
        goal_handle.succeed()
        return NavToWaypoint.Result(hov_time=int(round(now - t0)))

    def execute_callback(self, goal_handle):
        self.goal_seq += 1
        seq = self.goal_seq
        wp = goal_handle.request.waypoint.position
        target, hover = [wp.x, wp.y, wp.z], goal_handle.request.hover
        home_goal = hover and (math.hypot(target[0] - self.f6_xy[0], target[1] - self.f6_xy[1]) <= self.F6_MATCH if self.f6_xy else (math.hypot(target[0] - self.home_xy[0], target[1] - self.home_xy[1]) <= self.HOME_RADIUS if self.home_xy else False))

        cruise = float(self.get_parameter('cruise_speed').value)
        max_lead = float(self.get_parameter('max_lead').value)
        transit_tol = float(self.get_parameter('transit_tol').value)
        cur = [self.filt_pos[0], self.filt_pos[1]]
        origin = cur
        if self.leg_origin is not None and math.hypot(cur[0] - self.leg_origin[0], cur[1] - self.leg_origin[1]) <= 2.0 * transit_tol:
            origin = list(self.leg_origin)  # follow the planner's verified segment, not the drifted position
        self.leg_origin = None  # only set again on successful completion
        dx, dy = target[0] - origin[0], target[1] - origin[1]
        length = math.hypot(dx, dy)
        along_start = max(0.0, min(length, (cur[0] - origin[0]) * (dx / length) + (cur[1] - origin[1]) * (dy / length))) if length >= 0.05 else 0.0
        leg = {'x0': origin[0], 'y0': origin[1], 'ux': dx / length, 'uy': dy / length, 'len': length, 's': along_start} if length >= 0.05 else None
        self.desired_state = [origin[0] + (leg['ux'] * along_start if leg else 0.0), origin[1] + (leg['uy'] * along_start if leg else 0.0), target[2]] if leg else list(target)
        self.error_sum[0] = self.error_sum[1] = 0.0

        t0 = last_t = self._now()
        hold_start = None
        floor = self.STOP_LEAD if hover else self.VIA_LEAD
        tols = [self.VISIT_TOL_XY, self.VISIT_TOL_XY, self.VISIT_TOL_Z] if hover else [transit_tol, transit_tol, self.TRANSIT_TOL_Z]

        while rclpy.ok():
            stop = self._tick(goal_handle, seq, t0)
            if stop is not None: return stop
            now = self._now()
            if leg is not None:
                along = (self.filt_pos[0] - leg['x0']) * leg['ux'] + (self.filt_pos[1] - leg['y0']) * leg['uy']
                eff_len = leg['len'] + (self.STOP_OVERSHOOT if hover and (leg['len'] - along) > self.STOP_SNAP else 0.0)
                lead = min(max_lead, max(floor, self.LEAD_SLOPE * (eff_len - along)))
                cross = abs((self.filt_pos[0] - leg['x0']) * leg['uy'] - (self.filt_pos[1] - leg['y0']) * leg['ux'])
                if cross > self.CROSS_OK:
                    lead = max(self.MIN_LEAD, lead * max(0.0, 1.0 - (cross - self.CROSS_OK) / (self.CROSS_BAD - self.CROSS_OK)))
                leg['s'] = min(eff_len, leg['s'] + cruise * (now - last_t), max(along, 0.0) + lead)
                self.desired_state[0], self.desired_state[1] = leg['x0'] + leg['ux'] * leg['s'], leg['y0'] + leg['uy'] * leg['s']
            last_t = now

            if self._inside(target, tols):
                if hold_start is None or (hover and self.gap_t >= hold_start): hold_start = now
                if (now - hold_start) >= ((self.VISIT_S + self.VISIT_PAD) if hover else 0.0):
                    self.leg_origin = [target[0], target[1]]
                    if hover and home_goal: return self._land(goal_handle, t0)
                    if hover: return self._save(goal_handle, seq, t0, target)
                    goal_handle.succeed()
                    return NavToWaypoint.Result(hov_time=int(round(now - t0)))
            else: hold_start = None
            time.sleep(0.005)


def main(args=None):
    rclpy.init(args=args)
    server = PicoServer()
    executor = MultiThreadedExecutor()
    executor.add_node(server)
    try: executor.spin()
    except KeyboardInterrupt: pass
    finally:
        server.destroy_node()
        if rclpy.ok(): rclpy.shutdown()


if __name__ == '__main__':
    main()
