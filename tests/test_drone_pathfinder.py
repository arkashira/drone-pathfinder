from drone_pathfinder import DronePathfinder, Waypoint

def test_get_next_waypoint():
    waypoints = [Waypoint(0, 0), Waypoint(1, 1), Waypoint(2, 2)]
    drone_pathfinder = DronePathfinder(waypoints)
    next_waypoint = drone_pathfinder.get_next_waypoint()
    assert next_waypoint.x == 0 and next_waypoint.y == 0

def test_update_waypoint():
    waypoints = [Waypoint(0, 0), Waypoint(1, 1), Waypoint(2, 2)]
    drone_pathfinder = DronePathfinder(waypoints)
    new_waypoint = Waypoint(3, 3)
    drone_pathfinder.update_waypoint(new_waypoint)
    assert drone_pathfinder.waypoints[0].x == 3 and drone_pathfinder.waypoints[0].y == 3

def test_check_waypoint_adherence():
    waypoints = [Waypoint(0, 0), Waypoint(1, 1), Waypoint(2, 2)]
    drone_pathfinder = DronePathfinder(waypoints)
    current_position = Waypoint(0.5, 0.5)
    error = drone_pathfinder.check_waypoint_adherence(current_position)
    assert error < 2

def test_send_deviation_alert():
    waypoints = [Waypoint(0, 0), Waypoint(1, 1), Waypoint(2, 2)]
    drone_pathfinder = DronePathfinder(waypoints)
    current_position = Waypoint(6, 6)
    error = drone_pathfinder.check_waypoint_adherence(current_position)
    drone_pathfinder.send_deviation_alert(error)
    # No assertion, just checking that the alert is sent

def test_reestablish_waypoint_sequence():
    waypoints = [Waypoint(0, 0), Waypoint(1, 1), Waypoint(2, 2)]
    drone_pathfinder = DronePathfinder(waypoints)
    drone_pathfinder.current_waypoint_index = 2
    drone_pathfinder.reestablish_waypoint_sequence()
    assert drone_pathfinder.current_waypoint_index == 0
