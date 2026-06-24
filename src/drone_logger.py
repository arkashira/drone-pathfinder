import argparse
import json
import os
import time
import urllib.request
from dataclasses import dataclass, asdict
from typing import Optional
import hmac
import hashlib

@dataclass
class LogEntry:
    timestamp: float
    lat: float
    lon: float
    alt: float
    heading: float
    speed: float

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, data):
        return cls(**data)

class KeyManager:
    """Handles key generation and serialization."""
    @staticmethod
    def generate_key():
        """Generates a new key."""
        return os.urandom(32)

    @staticmethod
    def load_key(key_data: bytes):
        """Loads a key from bytes."""
        return key_data

class DroneLogger:
    """Manages logging, signing, and streaming of drone navigation data."""
    def __init__(self, key, ground_station_url: Optional[str] = None):
        self.key = key
        self.ground_station_url = ground_station_url

    def _sign_data(self, data: dict) -> str:
        """Signs the data dictionary using HMAC."""
        message = json.dumps(data, sort_keys=True).encode('utf-8')
        signature = hmac.new(self.key, message, hashlib.sha256).hexdigest()
        return signature

    def _verify_signature(self, data: dict, signature_hex: str) -> bool:
        """Verifies the signature against the key."""
        message = json.dumps(data, sort_keys=True).encode('utf-8')
        expected_signature = hmac.new(self.key, message, hashlib.sha256).hexdigest()
        return signature_hex == expected_signature

    def log_position(
        self,
        lat: float,
        lon: float,
        alt: float,
        heading: float,
        speed: float,
        output_file: str,
    ) -> bool:
        """Creates a log entry, signs it, writes it locally, and streams it.
        Returns True on success.
        """
        entry = LogEntry(
            timestamp=time.time(),
            lat=lat,
            lon=lon,
            alt=alt,
            heading=heading,
            speed=speed,
        )
        entry_dict = entry.to_dict()
        signature = self._sign_data(entry_dict)
        log_line = {
            "entry": entry_dict,
            "signature": signature,
        }
        # Write locally
        try:
            with open(output_file, "a") as f:
                f.write(json.dumps(log_line, sort_keys=True) + "\n")
        except IOError as e:
            print(f"Failed to write to local file: {e}")
            return False
        # Stream to ground station
        if self.ground_station_url:
            self._stream_to_ground_station(entry_dict)
        return True

    def _stream_to_ground_station(self, data: dict):
        """Attempts to stream the log entry to the ground station."""
        payload = json.dumps(data, sort_keys=True).encode('utf-8')
        headers = {'Content-Type': 'application/json'}
        req = urllib.request.Request(self.ground_station_url, data=payload, headers=headers, method='POST')
        try:
            urllib.request.urlopen(req, timeout=5)
        except urllib.error.URLError:
            # In a real scenario, we might queue this for retry. Here we log and continue.
            print(f"Warning: Failed to stream to {self.ground_station_url}")

    @staticmethod
    def verify_log_file(filepath: str, key: bytes) -> bool:
        """Reads a log file and verifies all signatures.
        Returns True if all entries are valid, False otherwise.
        """
        try:
            with open(filepath, "r") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    log_data = json.loads(line)
                    entry = log_data.get("entry")
                    signature = log_data.get("signature")
                    if not entry or not signature:
                        return False
                    expected_signature = hmac.new(key, json.dumps(entry, sort_keys=True).encode('utf-8'), hashlib.sha256).hexdigest()
                    if signature != expected_signature:
                        return False
            return True
        except Exception as e:
            print(f"Error verifying log file: {e}")
            return False
