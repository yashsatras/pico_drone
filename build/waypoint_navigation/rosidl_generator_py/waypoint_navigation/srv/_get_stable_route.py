# generated from rosidl_generator_py/resource/_idl.py.em
# with input from waypoint_navigation:srv/GetStableRoute.idl
# generated code does not contain a copyright notice


# Import statements for member types

import builtins  # noqa: E402, I100

import rosidl_parser.definition  # noqa: E402, I100


class Metaclass_GetStableRoute_Request(type):
    """Metaclass of message 'GetStableRoute_Request'."""

    _CREATE_ROS_MESSAGE = None
    _CONVERT_FROM_PY = None
    _CONVERT_TO_PY = None
    _DESTROY_ROS_MESSAGE = None
    _TYPE_SUPPORT = None

    __constants = {
    }

    @classmethod
    def __import_type_support__(cls):
        try:
            from rosidl_generator_py import import_type_support
            module = import_type_support('waypoint_navigation')
        except ImportError:
            import logging
            import traceback
            logger = logging.getLogger(
                'waypoint_navigation.srv.GetStableRoute_Request')
            logger.debug(
                'Failed to import needed modules for type support:\n' +
                traceback.format_exc())
        else:
            cls._CREATE_ROS_MESSAGE = module.create_ros_message_msg__srv__get_stable_route__request
            cls._CONVERT_FROM_PY = module.convert_from_py_msg__srv__get_stable_route__request
            cls._CONVERT_TO_PY = module.convert_to_py_msg__srv__get_stable_route__request
            cls._TYPE_SUPPORT = module.type_support_msg__srv__get_stable_route__request
            cls._DESTROY_ROS_MESSAGE = module.destroy_ros_message_msg__srv__get_stable_route__request

            from geometry_msgs.msg import Pose
            if Pose.__class__._TYPE_SUPPORT is None:
                Pose.__class__.__import_type_support__()

    @classmethod
    def __prepare__(cls, name, bases, **kwargs):
        # list constant names here so that they appear in the help text of
        # the message class under "Data and other attributes defined here:"
        # as well as populate each message instance
        return {
        }


class GetStableRoute_Request(metaclass=Metaclass_GetStableRoute_Request):
    """Message class 'GetStableRoute_Request'."""

    __slots__ = [
        '_current_pose',
    ]

    _fields_and_field_types = {
        'current_pose': 'geometry_msgs/Pose',
    }

    SLOT_TYPES = (
        rosidl_parser.definition.NamespacedType(['geometry_msgs', 'msg'], 'Pose'),  # noqa: E501
    )

    def __init__(self, **kwargs):
        assert all('_' + key in self.__slots__ for key in kwargs.keys()), \
            'Invalid arguments passed to constructor: %s' % \
            ', '.join(sorted(k for k in kwargs.keys() if '_' + k not in self.__slots__))
        from geometry_msgs.msg import Pose
        self.current_pose = kwargs.get('current_pose', Pose())

    def __repr__(self):
        typename = self.__class__.__module__.split('.')
        typename.pop()
        typename.append(self.__class__.__name__)
        args = []
        for s, t in zip(self.__slots__, self.SLOT_TYPES):
            field = getattr(self, s)
            fieldstr = repr(field)
            # We use Python array type for fields that can be directly stored
            # in them, and "normal" sequences for everything else.  If it is
            # a type that we store in an array, strip off the 'array' portion.
            if (
                isinstance(t, rosidl_parser.definition.AbstractSequence) and
                isinstance(t.value_type, rosidl_parser.definition.BasicType) and
                t.value_type.typename in ['float', 'double', 'int8', 'uint8', 'int16', 'uint16', 'int32', 'uint32', 'int64', 'uint64']
            ):
                if len(field) == 0:
                    fieldstr = '[]'
                else:
                    assert fieldstr.startswith('array(')
                    prefix = "array('X', "
                    suffix = ')'
                    fieldstr = fieldstr[len(prefix):-len(suffix)]
            args.append(s[1:] + '=' + fieldstr)
        return '%s(%s)' % ('.'.join(typename), ', '.join(args))

    def __eq__(self, other):
        if not isinstance(other, self.__class__):
            return False
        if self.current_pose != other.current_pose:
            return False
        return True

    @classmethod
    def get_fields_and_field_types(cls):
        from copy import copy
        return copy(cls._fields_and_field_types)

    @builtins.property
    def current_pose(self):
        """Message field 'current_pose'."""
        return self._current_pose

    @current_pose.setter
    def current_pose(self, value):
        if __debug__:
            from geometry_msgs.msg import Pose
            assert \
                isinstance(value, Pose), \
                "The 'current_pose' field must be a sub message of type 'Pose'"
        self._current_pose = value


# Import statements for member types

# already imported above
# import builtins

# already imported above
# import rosidl_parser.definition


class Metaclass_GetStableRoute_Response(type):
    """Metaclass of message 'GetStableRoute_Response'."""

    _CREATE_ROS_MESSAGE = None
    _CONVERT_FROM_PY = None
    _CONVERT_TO_PY = None
    _DESTROY_ROS_MESSAGE = None
    _TYPE_SUPPORT = None

    __constants = {
    }

    @classmethod
    def __import_type_support__(cls):
        try:
            from rosidl_generator_py import import_type_support
            module = import_type_support('waypoint_navigation')
        except ImportError:
            import logging
            import traceback
            logger = logging.getLogger(
                'waypoint_navigation.srv.GetStableRoute_Response')
            logger.debug(
                'Failed to import needed modules for type support:\n' +
                traceback.format_exc())
        else:
            cls._CREATE_ROS_MESSAGE = module.create_ros_message_msg__srv__get_stable_route__response
            cls._CONVERT_FROM_PY = module.convert_from_py_msg__srv__get_stable_route__response
            cls._CONVERT_TO_PY = module.convert_to_py_msg__srv__get_stable_route__response
            cls._TYPE_SUPPORT = module.type_support_msg__srv__get_stable_route__response
            cls._DESTROY_ROS_MESSAGE = module.destroy_ros_message_msg__srv__get_stable_route__response

            from geometry_msgs.msg import PoseArray
            if PoseArray.__class__._TYPE_SUPPORT is None:
                PoseArray.__class__.__import_type_support__()

    @classmethod
    def __prepare__(cls, name, bases, **kwargs):
        # list constant names here so that they appear in the help text of
        # the message class under "Data and other attributes defined here:"
        # as well as populate each message instance
        return {
        }


class GetStableRoute_Response(metaclass=Metaclass_GetStableRoute_Response):
    """Message class 'GetStableRoute_Response'."""

    __slots__ = [
        '_waypoints',
        '_marker_ids',
    ]

    _fields_and_field_types = {
        'waypoints': 'geometry_msgs/PoseArray',
        'marker_ids': 'sequence<string>',
    }

    SLOT_TYPES = (
        rosidl_parser.definition.NamespacedType(['geometry_msgs', 'msg'], 'PoseArray'),  # noqa: E501
        rosidl_parser.definition.UnboundedSequence(rosidl_parser.definition.UnboundedString()),  # noqa: E501
    )

    def __init__(self, **kwargs):
        assert all('_' + key in self.__slots__ for key in kwargs.keys()), \
            'Invalid arguments passed to constructor: %s' % \
            ', '.join(sorted(k for k in kwargs.keys() if '_' + k not in self.__slots__))
        from geometry_msgs.msg import PoseArray
        self.waypoints = kwargs.get('waypoints', PoseArray())
        self.marker_ids = kwargs.get('marker_ids', [])

    def __repr__(self):
        typename = self.__class__.__module__.split('.')
        typename.pop()
        typename.append(self.__class__.__name__)
        args = []
        for s, t in zip(self.__slots__, self.SLOT_TYPES):
            field = getattr(self, s)
            fieldstr = repr(field)
            # We use Python array type for fields that can be directly stored
            # in them, and "normal" sequences for everything else.  If it is
            # a type that we store in an array, strip off the 'array' portion.
            if (
                isinstance(t, rosidl_parser.definition.AbstractSequence) and
                isinstance(t.value_type, rosidl_parser.definition.BasicType) and
                t.value_type.typename in ['float', 'double', 'int8', 'uint8', 'int16', 'uint16', 'int32', 'uint32', 'int64', 'uint64']
            ):
                if len(field) == 0:
                    fieldstr = '[]'
                else:
                    assert fieldstr.startswith('array(')
                    prefix = "array('X', "
                    suffix = ')'
                    fieldstr = fieldstr[len(prefix):-len(suffix)]
            args.append(s[1:] + '=' + fieldstr)
        return '%s(%s)' % ('.'.join(typename), ', '.join(args))

    def __eq__(self, other):
        if not isinstance(other, self.__class__):
            return False
        if self.waypoints != other.waypoints:
            return False
        if self.marker_ids != other.marker_ids:
            return False
        return True

    @classmethod
    def get_fields_and_field_types(cls):
        from copy import copy
        return copy(cls._fields_and_field_types)

    @builtins.property
    def waypoints(self):
        """Message field 'waypoints'."""
        return self._waypoints

    @waypoints.setter
    def waypoints(self, value):
        if __debug__:
            from geometry_msgs.msg import PoseArray
            assert \
                isinstance(value, PoseArray), \
                "The 'waypoints' field must be a sub message of type 'PoseArray'"
        self._waypoints = value

    @builtins.property
    def marker_ids(self):
        """Message field 'marker_ids'."""
        return self._marker_ids

    @marker_ids.setter
    def marker_ids(self, value):
        if __debug__:
            from collections.abc import Sequence
            from collections.abc import Set
            from collections import UserList
            from collections import UserString
            assert \
                ((isinstance(value, Sequence) or
                  isinstance(value, Set) or
                  isinstance(value, UserList)) and
                 not isinstance(value, str) and
                 not isinstance(value, UserString) and
                 all(isinstance(v, str) for v in value) and
                 True), \
                "The 'marker_ids' field must be a set or sequence and each value of type 'str'"
        self._marker_ids = value


class Metaclass_GetStableRoute(type):
    """Metaclass of service 'GetStableRoute'."""

    _TYPE_SUPPORT = None

    @classmethod
    def __import_type_support__(cls):
        try:
            from rosidl_generator_py import import_type_support
            module = import_type_support('waypoint_navigation')
        except ImportError:
            import logging
            import traceback
            logger = logging.getLogger(
                'waypoint_navigation.srv.GetStableRoute')
            logger.debug(
                'Failed to import needed modules for type support:\n' +
                traceback.format_exc())
        else:
            cls._TYPE_SUPPORT = module.type_support_srv__srv__get_stable_route

            from waypoint_navigation.srv import _get_stable_route
            if _get_stable_route.Metaclass_GetStableRoute_Request._TYPE_SUPPORT is None:
                _get_stable_route.Metaclass_GetStableRoute_Request.__import_type_support__()
            if _get_stable_route.Metaclass_GetStableRoute_Response._TYPE_SUPPORT is None:
                _get_stable_route.Metaclass_GetStableRoute_Response.__import_type_support__()


class GetStableRoute(metaclass=Metaclass_GetStableRoute):
    from waypoint_navigation.srv._get_stable_route import GetStableRoute_Request as Request
    from waypoint_navigation.srv._get_stable_route import GetStableRoute_Response as Response

    def __init__(self):
        raise NotImplementedError('Service classes can not be instantiated')
