#!/usr/env/python3

import time
import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node
from action_msgs.msg import GoalStatus
from geometry_msgs.msg import Pose
from waypoint_navigation.action import NavToWaypoint
from waypoint_navigation.srv import GetStableRoute, GetWaypoints

VIA_PREFIX = 'via_'


class PicoClient(Node):
    def __init__(self):
        super().__init__('pico_client')
        self.declare_parameter('critical_window', 55.0)
        self.srv_client = self.create_client(GetWaypoints, 'get_waypoints')
        self.stable_client = self.create_client(GetStableRoute, 'get_stable_route')
        self.action_client = ActionClient(self, NavToWaypoint, 'waypoint_navigation')
        self.last_pose, self.t0 = None, None

    def elapsed(self):
        return 0.0 if self.t0 is None else time.monotonic() - self.t0

    def wait_for(self, future, deadline=None):
        while rclpy.ok() and not future.done():
            if deadline is not None and time.monotonic() >= deadline: return False
            rclpy.spin_once(self, timeout_sec=0.005)
        return future.done()

    def feedback_callback(self, msg):
        p = msg.feedback.current_waypoint.pose.position
        self.last_pose = (p.x, p.y, p.z)

    def request_waypoints(self):
        while not self.srv_client.wait_for_service(timeout_sec=0.2): pass
        request = GetWaypoints.Request()
        request.get_waypoints = True
        future = self.srv_client.call_async(request)
        self.wait_for(future)
        return future.result()

    def request_stable_route(self):
        while not self.stable_client.wait_for_service(timeout_sec=0.2): pass
        request = GetStableRoute.Request()
        pose = Pose()
        if self.last_pose is not None:
            pose.position.x, pose.position.y, pose.position.z = self.last_pose
        else:
            pose.position.x = pose.position.y = pose.position.z = float('nan')
        pose.orientation.w = 1.0
        request.current_pose = pose
        future = self.stable_client.call_async(request)
        self.wait_for(future)
        return future.result()

    def fly(self, pose, name, deadline=None):
        while not self.action_client.wait_for_server(timeout_sec=0.2): pass
        goal = NavToWaypoint.Goal()
        goal.waypoint, goal.hover = pose, not name.startswith(VIA_PREFIX)
        send_future = self.action_client.send_goal_async(goal, feedback_callback=self.feedback_callback)
        if not self.wait_for(send_future, deadline):
            self.wait_for(send_future, time.monotonic() + 1.0)
        goal_handle = send_future.result() if send_future.done() else None
        if goal_handle is None or not goal_handle.accepted: return 'failed'
        result_future = goal_handle.get_result_async()
        if not self.wait_for(result_future, deadline):
            # critical window is over: cancel and WAIT for the cancel to finish, so the position
            # in last_pose (from feedback) is where the drone is actually holding
            goal_handle.cancel_goal_async()
            self.wait_for(result_future, time.monotonic() + 3.0)
            return 'timeout'
        return 'ok' if result_future.result().status == GoalStatus.STATUS_SUCCEEDED else 'failed'

    def fly_route(self, reply, deadline=None):
        names = list(reply.marker_ids)
        self.get_logger().info(f'[{self.elapsed():5.1f}s] route: {names}')
        for i, pose in enumerate(reply.waypoints.poses):
            name = names[i] if i < len(names) else f'wp{i + 1}'
            if deadline is not None and time.monotonic() >= deadline:
                self.get_logger().warn(f'[{self.elapsed():5.1f}s] window over, NOT flown: {names[i:]}')
                return 'timeout'
            result = self.fly(pose, name, deadline)
            self.get_logger().info(f'[{self.elapsed():5.1f}s] {name}: {result}')
            if result != 'ok':
                # never skip a failed/timed-out waypoint: the next straight leg
                # would start from wherever the drone is and may cut an obstacle
                return result
        return 'done'

    def run(self):
        reply = self.request_waypoints()
        have_route = reply is not None and len(reply.waypoints.poses) > 0
        while not self.action_client.wait_for_server(timeout_sec=0.1): pass
        self.t0 = time.monotonic()
        deadline = self.t0 + float(self.get_parameter('critical_window').value)
        if have_route: self.fly_route(reply, deadline)
        self.get_logger().info(f'[{self.elapsed():5.1f}s] SWITCH -> stable phase, from pose {self.last_pose}')
        # each attempt is planned from the drone's latest pose (from feedback)
        for _ in range(3):
            stable = self.request_stable_route()
            if stable is None or not stable.waypoints.poses: break
            if self.fly_route(stable) == 'done': break
        self.get_logger().info(f'[{self.elapsed():5.1f}s] mission finished')


def main(args=None):
    rclpy.init(args=args)
    client = PicoClient()
    try: client.run()
    except KeyboardInterrupt: pass
    finally:
        client.destroy_node()
        if rclpy.ok(): rclpy.shutdown()


if __name__ == '__main__':
    main()
