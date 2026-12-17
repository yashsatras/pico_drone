// generated from rosidl_generator_cpp/resource/idl__struct.hpp.em
// with input from waypoint_navigation:srv/GetStableRoute.idl
// generated code does not contain a copyright notice

#ifndef WAYPOINT_NAVIGATION__SRV__DETAIL__GET_STABLE_ROUTE__STRUCT_HPP_
#define WAYPOINT_NAVIGATION__SRV__DETAIL__GET_STABLE_ROUTE__STRUCT_HPP_

#include <algorithm>
#include <array>
#include <cstdint>
#include <memory>
#include <string>
#include <vector>

#include "rosidl_runtime_cpp/bounded_vector.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


// Include directives for member types
// Member 'current_pose'
#include "geometry_msgs/msg/detail/pose__struct.hpp"

#ifndef _WIN32
# define DEPRECATED__waypoint_navigation__srv__GetStableRoute_Request __attribute__((deprecated))
#else
# define DEPRECATED__waypoint_navigation__srv__GetStableRoute_Request __declspec(deprecated)
#endif

namespace waypoint_navigation
{

namespace srv
{

// message struct
template<class ContainerAllocator>
struct GetStableRoute_Request_
{
  using Type = GetStableRoute_Request_<ContainerAllocator>;

  explicit GetStableRoute_Request_(rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : current_pose(_init)
  {
    (void)_init;
  }

  explicit GetStableRoute_Request_(const ContainerAllocator & _alloc, rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : current_pose(_alloc, _init)
  {
    (void)_init;
  }

  // field types and members
  using _current_pose_type =
    geometry_msgs::msg::Pose_<ContainerAllocator>;
  _current_pose_type current_pose;

  // setters for named parameter idiom
  Type & set__current_pose(
    const geometry_msgs::msg::Pose_<ContainerAllocator> & _arg)
  {
    this->current_pose = _arg;
    return *this;
  }

  // constant declarations

  // pointer types
  using RawPtr =
    waypoint_navigation::srv::GetStableRoute_Request_<ContainerAllocator> *;
  using ConstRawPtr =
    const waypoint_navigation::srv::GetStableRoute_Request_<ContainerAllocator> *;
  using SharedPtr =
    std::shared_ptr<waypoint_navigation::srv::GetStableRoute_Request_<ContainerAllocator>>;
  using ConstSharedPtr =
    std::shared_ptr<waypoint_navigation::srv::GetStableRoute_Request_<ContainerAllocator> const>;

  template<typename Deleter = std::default_delete<
      waypoint_navigation::srv::GetStableRoute_Request_<ContainerAllocator>>>
  using UniquePtrWithDeleter =
    std::unique_ptr<waypoint_navigation::srv::GetStableRoute_Request_<ContainerAllocator>, Deleter>;

  using UniquePtr = UniquePtrWithDeleter<>;

  template<typename Deleter = std::default_delete<
      waypoint_navigation::srv::GetStableRoute_Request_<ContainerAllocator>>>
  using ConstUniquePtrWithDeleter =
    std::unique_ptr<waypoint_navigation::srv::GetStableRoute_Request_<ContainerAllocator> const, Deleter>;
  using ConstUniquePtr = ConstUniquePtrWithDeleter<>;

  using WeakPtr =
    std::weak_ptr<waypoint_navigation::srv::GetStableRoute_Request_<ContainerAllocator>>;
  using ConstWeakPtr =
    std::weak_ptr<waypoint_navigation::srv::GetStableRoute_Request_<ContainerAllocator> const>;

  // pointer types similar to ROS 1, use SharedPtr / ConstSharedPtr instead
  // NOTE: Can't use 'using' here because GNU C++ can't parse attributes properly
  typedef DEPRECATED__waypoint_navigation__srv__GetStableRoute_Request
    std::shared_ptr<waypoint_navigation::srv::GetStableRoute_Request_<ContainerAllocator>>
    Ptr;
  typedef DEPRECATED__waypoint_navigation__srv__GetStableRoute_Request
    std::shared_ptr<waypoint_navigation::srv::GetStableRoute_Request_<ContainerAllocator> const>
    ConstPtr;

  // comparison operators
  bool operator==(const GetStableRoute_Request_ & other) const
  {
    if (this->current_pose != other.current_pose) {
      return false;
    }
    return true;
  }
  bool operator!=(const GetStableRoute_Request_ & other) const
  {
    return !this->operator==(other);
  }
};  // struct GetStableRoute_Request_

// alias to use template instance with default allocator
using GetStableRoute_Request =
  waypoint_navigation::srv::GetStableRoute_Request_<std::allocator<void>>;

// constant definitions

}  // namespace srv

}  // namespace waypoint_navigation


// Include directives for member types
// Member 'waypoints'
#include "geometry_msgs/msg/detail/pose_array__struct.hpp"

#ifndef _WIN32
# define DEPRECATED__waypoint_navigation__srv__GetStableRoute_Response __attribute__((deprecated))
#else
# define DEPRECATED__waypoint_navigation__srv__GetStableRoute_Response __declspec(deprecated)
#endif

namespace waypoint_navigation
{

namespace srv
{

// message struct
template<class ContainerAllocator>
struct GetStableRoute_Response_
{
  using Type = GetStableRoute_Response_<ContainerAllocator>;

  explicit GetStableRoute_Response_(rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : waypoints(_init)
  {
    (void)_init;
  }

  explicit GetStableRoute_Response_(const ContainerAllocator & _alloc, rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : waypoints(_alloc, _init)
  {
    (void)_init;
  }

  // field types and members
  using _waypoints_type =
    geometry_msgs::msg::PoseArray_<ContainerAllocator>;
  _waypoints_type waypoints;
  using _marker_ids_type =
    std::vector<std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>>>>;
  _marker_ids_type marker_ids;

  // setters for named parameter idiom
  Type & set__waypoints(
    const geometry_msgs::msg::PoseArray_<ContainerAllocator> & _arg)
  {
    this->waypoints = _arg;
    return *this;
  }
  Type & set__marker_ids(
    const std::vector<std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>>>> & _arg)
  {
    this->marker_ids = _arg;
    return *this;
  }

  // constant declarations

  // pointer types
  using RawPtr =
    waypoint_navigation::srv::GetStableRoute_Response_<ContainerAllocator> *;
  using ConstRawPtr =
    const waypoint_navigation::srv::GetStableRoute_Response_<ContainerAllocator> *;
  using SharedPtr =
    std::shared_ptr<waypoint_navigation::srv::GetStableRoute_Response_<ContainerAllocator>>;
  using ConstSharedPtr =
    std::shared_ptr<waypoint_navigation::srv::GetStableRoute_Response_<ContainerAllocator> const>;

  template<typename Deleter = std::default_delete<
      waypoint_navigation::srv::GetStableRoute_Response_<ContainerAllocator>>>
  using UniquePtrWithDeleter =
    std::unique_ptr<waypoint_navigation::srv::GetStableRoute_Response_<ContainerAllocator>, Deleter>;

  using UniquePtr = UniquePtrWithDeleter<>;

  template<typename Deleter = std::default_delete<
      waypoint_navigation::srv::GetStableRoute_Response_<ContainerAllocator>>>
  using ConstUniquePtrWithDeleter =
    std::unique_ptr<waypoint_navigation::srv::GetStableRoute_Response_<ContainerAllocator> const, Deleter>;
  using ConstUniquePtr = ConstUniquePtrWithDeleter<>;

  using WeakPtr =
    std::weak_ptr<waypoint_navigation::srv::GetStableRoute_Response_<ContainerAllocator>>;
  using ConstWeakPtr =
    std::weak_ptr<waypoint_navigation::srv::GetStableRoute_Response_<ContainerAllocator> const>;

  // pointer types similar to ROS 1, use SharedPtr / ConstSharedPtr instead
  // NOTE: Can't use 'using' here because GNU C++ can't parse attributes properly
  typedef DEPRECATED__waypoint_navigation__srv__GetStableRoute_Response
    std::shared_ptr<waypoint_navigation::srv::GetStableRoute_Response_<ContainerAllocator>>
    Ptr;
  typedef DEPRECATED__waypoint_navigation__srv__GetStableRoute_Response
    std::shared_ptr<waypoint_navigation::srv::GetStableRoute_Response_<ContainerAllocator> const>
    ConstPtr;

  // comparison operators
  bool operator==(const GetStableRoute_Response_ & other) const
  {
    if (this->waypoints != other.waypoints) {
      return false;
    }
    if (this->marker_ids != other.marker_ids) {
      return false;
    }
    return true;
  }
  bool operator!=(const GetStableRoute_Response_ & other) const
  {
    return !this->operator==(other);
  }
};  // struct GetStableRoute_Response_

// alias to use template instance with default allocator
using GetStableRoute_Response =
  waypoint_navigation::srv::GetStableRoute_Response_<std::allocator<void>>;

// constant definitions

}  // namespace srv

}  // namespace waypoint_navigation

namespace waypoint_navigation
{

namespace srv
{

struct GetStableRoute
{
  using Request = waypoint_navigation::srv::GetStableRoute_Request;
  using Response = waypoint_navigation::srv::GetStableRoute_Response;
};

}  // namespace srv

}  // namespace waypoint_navigation

#endif  // WAYPOINT_NAVIGATION__SRV__DETAIL__GET_STABLE_ROUTE__STRUCT_HPP_
