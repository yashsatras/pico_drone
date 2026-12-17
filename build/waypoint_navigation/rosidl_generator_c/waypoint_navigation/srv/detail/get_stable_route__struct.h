// generated from rosidl_generator_c/resource/idl__struct.h.em
// with input from waypoint_navigation:srv/GetStableRoute.idl
// generated code does not contain a copyright notice

#ifndef WAYPOINT_NAVIGATION__SRV__DETAIL__GET_STABLE_ROUTE__STRUCT_H_
#define WAYPOINT_NAVIGATION__SRV__DETAIL__GET_STABLE_ROUTE__STRUCT_H_

#ifdef __cplusplus
extern "C"
{
#endif

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>


// Constants defined in the message

// Include directives for member types
// Member 'current_pose'
#include "geometry_msgs/msg/detail/pose__struct.h"

/// Struct defined in srv/GetStableRoute in the package waypoint_navigation.
typedef struct waypoint_navigation__srv__GetStableRoute_Request
{
  geometry_msgs__msg__Pose current_pose;
} waypoint_navigation__srv__GetStableRoute_Request;

// Struct for a sequence of waypoint_navigation__srv__GetStableRoute_Request.
typedef struct waypoint_navigation__srv__GetStableRoute_Request__Sequence
{
  waypoint_navigation__srv__GetStableRoute_Request * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} waypoint_navigation__srv__GetStableRoute_Request__Sequence;


// Constants defined in the message

// Include directives for member types
// Member 'waypoints'
#include "geometry_msgs/msg/detail/pose_array__struct.h"
// Member 'marker_ids'
#include "rosidl_runtime_c/string.h"

/// Struct defined in srv/GetStableRoute in the package waypoint_navigation.
typedef struct waypoint_navigation__srv__GetStableRoute_Response
{
  geometry_msgs__msg__PoseArray waypoints;
  rosidl_runtime_c__String__Sequence marker_ids;
} waypoint_navigation__srv__GetStableRoute_Response;

// Struct for a sequence of waypoint_navigation__srv__GetStableRoute_Response.
typedef struct waypoint_navigation__srv__GetStableRoute_Response__Sequence
{
  waypoint_navigation__srv__GetStableRoute_Response * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} waypoint_navigation__srv__GetStableRoute_Response__Sequence;

#ifdef __cplusplus
}
#endif

#endif  // WAYPOINT_NAVIGATION__SRV__DETAIL__GET_STABLE_ROUTE__STRUCT_H_
