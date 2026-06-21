import json
from dataclasses import dataclass
from typing import List

@dataclass
class Waypoint:
    x: float
    y: float

class DronePathfinder:
    def __init__(self, waypoints: List[Waypoint]):
        self.waypoints = waypoints
        self.current_waypoint_index = 0

    def get_next_waypoint(self) -> Waypoint:
        if self.current_waypoint_index < len(self.waypoints):
            return self.waypoints[self.current_waypoint_index]
        else:
            raise ValueError("No more waypoints")

    def update_waypoint(self, new_waypoint: Waypoint):
        self.waypoints[self.current_waypoint_index] = new_waypoint

    def check_waypoint_adherence(self, current_position: Waypoint) -> float:
        next_waypoint = self.get_next_waypoint()
        error = ((next_waypoint.x - current_position.x) ** 2 + (next_waypoint.y - current_position.y) ** 2) ** 0.5
        return error

    def send_deviation_alert(self, error: float):
        if error > 5:
            print("Waypoint deviation alert sent")

    def reestablish_waypoint_sequence(self):
        self.current_waypoint_index = 0
