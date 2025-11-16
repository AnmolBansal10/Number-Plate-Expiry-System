import unittest
import sys
import os
from datetime import datetime, timedelta

# Add the parent directory to the sys.path to find the 'utils' module
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from utils.validation import validate_plate_format, check_registration_expiry

class TestValidation(unittest.TestCase):

    def test_valid_plate_formats(self):
        print("\nTesting valid formats...")
        valid_plates = [
            "MH12AB1234",
            "DL01CC0001",
            "RJ14UA8899",
            "KA05MN5678",
            "TS09XY4321",
            "DL1C1234",      # 1 letter series
            "MH12ABC1234",   # 3 letter series
            "AP02X1"         # Short number
        ]
        for plate in valid_plates:
            is_valid, cleaned = validate_plate_format(plate)
            self.assertTrue(is_valid, f"Failed: {plate} should be valid")
            self.assertEqual(cleaned, plate, f"Failed: {plate} cleaning mismatch")

    def test_invalid_plate_formats(self):
        print("\nTesting invalid formats...")
        invalid_plates = [
            "12MHAB1234",    # Starts with number
            "MHH12AB1234",   # 3 letter state
            "MH123AB1234",   # 3 digit RTO
            "MH12AB12345",   # 5 digit number
            "MH-12-AB-1234"  # Will be cleaned, so let's test a truly invalid one
            "ABCDEFG1234"
        ]
        for plate in invalid_plates:
            is_valid, _ = validate_plate_format(plate)
            self.assertFalse(is_valid, f"Failed: {plate} should be invalid")

    def test_cleaned_plate_formats(self):
        print("\nTesting cleaning...")
        plate_map = {
            "MH 12 AB 1234": "MH12AB1234",
            "DL-01-CC-0001": "DL01CC0001",
            "rj14ua8899": "RJ14UA8899"
        }
        for raw, expected in plate_map.items():
            is_valid, cleaned = validate_plate_format(raw)
            self.assertTrue(is_valid, f"Failed: {raw} should be valid after cleaning")
            self.assertEqual(cleaned, expected, f"Failed: {raw} cleaning error")

    def test_ocr_correction(self):
        print("\nTesting OCR correction...")
        # Simulating common OCR errors: O -> 0, I -> 1
        raw = "MHO1AB1234" # 'O' instead of '0'
        is_valid, cleaned = validate_plate_format(raw)
        self.assertTrue(is_valid, f"Failed: {raw} should be valid after correction")
        self.assertEqual(cleaned, "MH01AB1234", f"Failed: {raw} correction error")

    def test_expiry_logic(self):
        print("\nTesting expiry logic...")
        # 1. Valid (5 years old)
        date_valid = (datetime.now() - timedelta(days=5 * 365)).strftime('%Y-%m-%d')
        status, _ = check_registration_expiry(date_valid)
        self.assertEqual(status, "Valid")
        
        # 2. Expires Soon (14.8 years old)
        date_soon = (datetime.now() - timedelta(days=14.8 * 365)).strftime('%Y-%m-%d')
        status, _ = check_registration_expiry(date_soon)
        self.assertEqual(status, "Expires Soon")
        
        # 3. Expired (16 years old)
        date_expired = (datetime.now() - timedelta(days=16 * 365)).strftime('%Y-%m-%d')
        status, _ = check_registration_expiry(date_expired)
        self.assertEqual(status, "Expired (Pending Extension)")
        
        # 4. Hard Expired (21 years old)
        date_hard_expired = (datetime.now() - timedelta(days=21 * 365)).strftime('%Y-%m-%d')
        status, _ = check_registration_expiry(date_hard_expired)
        self.assertEqual(status, "Hard Expired")

if __name__ == "__main__":
    unittest.main()