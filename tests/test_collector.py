import unittest
from opensearchwatch.collector import _notice_id


class NoticeIdTests(unittest.TestCase):
    def test_accepts_expected_interpol_url(self):
        self.assertEqual(
            _notice_id("https://ws-public.interpol.int/notices/v1/red/2020-12345", "red"),
            "2020-12345",
        )

    def test_rejects_other_host(self):
        self.assertIsNone(_notice_id("https://evil.example/notices/v1/red/2020-12345", "red"))

    def test_rejects_image_endpoint(self):
        self.assertIsNone(
            _notice_id("https://ws-public.interpol.int/notices/v1/red/2020-12345/images/abc", "red")
        )

    def test_rejects_wrong_category(self):
        self.assertIsNone(
            _notice_id("https://ws-public.interpol.int/notices/v1/yellow/2020-12345", "red")
        )


if __name__ == "__main__":
    unittest.main()
