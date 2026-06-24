import unittest
from tempfile import TemporaryDirectory
from drone_logger import DroneLogger, KeyManager

class TestDroneLogger(unittest.TestCase):
    def test_log_position(self):
        with TemporaryDirectory() as tmpdir:
            key = KeyManager.generate_key()
            logger = DroneLogger(key)
            output_file = f"{tmpdir}/log.txt"
            self.assertTrue(logger.log_position(1.0, 2.0, 3.0, 4.0, 5.0, output_file))
            self.assertTrue(DroneLogger.verify_log_file(output_file, key))

    def test_verify_log_file(self):
        with TemporaryDirectory() as tmpdir:
            key = KeyManager.generate_key()
            logger = DroneLogger(key)
            output_file = f"{tmpdir}/log.txt"
            logger.log_position(1.0, 2.0, 3.0, 4.0, 5.0, output_file)
            self.assertTrue(DroneLogger.verify_log_file(output_file, key))

    def test_verify_log_file_invalid_signature(self):
        with TemporaryDirectory() as tmpdir:
            key = KeyManager.generate_key()
            logger = DroneLogger(key)
            output_file = f"{tmpdir}/log.txt"
            logger.log_position(1.0, 2.0, 3.0, 4.0, 5.0, output_file)
            with open(output_file, "r+") as f:
                lines = f.readlines()
                lines[0] = lines[0].replace('"signature":', '"signature":"invalid"')
                f.seek(0)
                f.writelines(lines)
                f.truncate()
            self.assertFalse(DroneLogger.verify_log_file(output_file, key))

if __name__ == "__main__":
    unittest.main()
