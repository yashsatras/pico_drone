// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from waypoint_navigation:srv/GetStableRoute.idl
// generated code does not contain a copyright notice

#ifndef WAYPOINT_NAVIGATION__SRV__DETAIL__GET_STABLE_ROUTE__BUILDER_HPP_
#define WAYPOINT_NAVIGATION__SRV__DETAIL__GET_STABLE_ROUTE__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "waypoint_navigation/srv/detail/get_stable_route__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace waypoint_navigation
{

namespace srv
{

namespace builder
{

class Init_GetStableRoute_Request_current_pose
{
public:
  Init_GetStableRoute_Request_current_pose()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  ::waypoint_navigation::srv::GetStableRoute_Request current_pose(::waypoint_navigation::srv::GetStableRoute_Request::_current_pose_type arg)
  {
    msg_.current_pose = std::move(arg);
    return std::move(msg_);
  }

private:
  ::waypoint_navigation::srv::GetStableRoute_Request msg_;
};

}  // namespace builder

}  // namespace srv

template<typename MessageType>
auto build();

template<>
inline
auto build<::waypoint_navigation::srv::GetStableRoute_Request>()
{
  return waypoint_navigation::srv::builder::Init_GetStableRoute_Request_current_pose();
}

}  // namespace waypoint_navigation


namespace waypoint_navigation
{

namespace srv
{

namespace builder
{

class Init_GetStableRoute_Response_marker_ids
{
public:
  explicit Init_GetStableRoute_Response_marker_ids(::waypoint_navigation::srv::GetStableRoute_Response & msg)
  : msg_(msg)
  {}
  ::waypoint_navigation::srv::GetStableRoute_Response marker_ids(::waypoint_navigation::srv::GetStableRoute_Response::_marker_ids_type arg)
  {
    msg_.marker_ids = std::move(arg);
    return std::move(msg_);
  }

private:
  ::waypoint_navigation::srv::GetStableRoute_Response msg_;
};

class Init_GetStableRoute_Response_waypoints
{
public:
  Init_GetStableRoute_Response_waypoints()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_GetStableRoute_Response_marker_ids waypoints(::waypoint_navigation::srv::GetStableRoute_Response::_waypoints_type arg)
  {
    msg_.waypoints = std::move(arg);
    return Init_GetStableRoute_Response_marker_ids(msg_);
  }

private:
  ::waypoint_navigation::srv::GetStableRoute_Response msg_;
};

}  // namespace builder

}  // namespace srv

template<typename MessageType>
auto build();

template<>
inline
auto build<::waypoint_navigation::srv::GetStableRoute_Response>()
{
  return waypoint_navigation::srv::builder::Init_GetStableRoute_Response_waypoints();
}

}  // namespace waypoint_navigation

#endif  // WAYPOINT_NAVIGATION__SRV__DETAIL__GET_STABLE_ROUTE__BUILDER_HPP_
