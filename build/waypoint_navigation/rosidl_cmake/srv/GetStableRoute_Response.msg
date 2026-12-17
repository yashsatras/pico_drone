
# Response (waypoint_service -> pico_client): the stable route, in flight order, ending at F6.
# Same layout as GetWaypoints: a via point has a marker id that starts with "via_",
# a survivor / F6 has its square name (e.g. "B2", "F6").
geometry_msgs/PoseArray waypoints
string[] marker_ids
