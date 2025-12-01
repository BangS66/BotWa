
import unittest
from extractor import WhatsAppExtractor
from datetime import datetime, timedelta

class TestExtractor(unittest.TestCase):
    def test_normalize_phone(self):
        extractor = WhatsAppExtractor()
        self.assertEqual(extractor._normalize_phone("+1 (555) 555-5555"), "+15555555555")
        self.assertEqual(extractor._normalize_phone("081234567890"), "+6281234567890")

    def test_parse_date(self):
        extractor = WhatsAppExtractor()

        # Test "Yesterday"
        expected_yesterday = datetime.now() - timedelta(days=1)
        parsed_yesterday = extractor._parse_date("Yesterday")
        self.assertEqual(parsed_yesterday.date(), expected_yesterday.date())

        # Test specific date
        expected_specific_date = datetime(2025, 11, 25)
        parsed_specific_date = extractor._parse_date("11/25/2025")
        self.assertEqual(parsed_specific_date, expected_specific_date)

        # Test time (should be today)
        expected_today = datetime.now()
        parsed_today = extractor._parse_date("11:30")
        self.assertEqual(parsed_today.date(), expected_today.date())

if __name__ == "__main__":
    unittest.main()
