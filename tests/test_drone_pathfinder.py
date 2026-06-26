from src.drone_pathfinder import DronePathfinder, Pose

def test_fuse_sensors():
    camera_input = {"x": 1.0, "y": 2.0, "z": 3.0}
    imu_input = {"x": 4.0, "y": 5.0, "z": 6.0}
    drone_pathfinder = DronePathfinder(camera_input, imu_input)
    drone_pathfinder.fuse_sensors()
    
    expected_pose = Pose(5.0, 7.0, 9.0)
    expected_drift = 12.0  # 3 * abs(1-4) + 3
    
    assert drone_pathfinder.get_pose() == expected_pose
    assert drone_pathfinder.get_drift() == expected_drift

def test_failover_to_imu():
    camera_input = {"x": 1.0, "y": 2.0, "z": 3.0}
    imu_input = {"x": 4.0, "y": 5.0, "z": 6.0}
    drone_pathfinder = DronePathfinder(camera_input, imu_input)
    drone_pathfinder.failover_to_imu()
    
    expected_pose = Pose(4.0, 5.0, 6.0)
    
    assert drone_pathfinder.get_pose() == expected_pose
