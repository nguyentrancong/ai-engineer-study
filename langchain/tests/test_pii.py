import unittest

from src.context.pii import redact_pii


class RedactPiiTest(unittest.TestCase):
    def test_hides_common_phone_formats(self):
        for phone in [
            "0912345678", "0912.345.678", "0912 345 678", "0912-345-678", "0912 - 345 - 678",
            "+84 912 345 678", "(+84) 912 345 678", "+84 (0)912 345 678", "84912345678",
            "(028) 3823 4567", "028.3823.4567", "+1 415 555 2671",
            "0912–345–678", "0912/345/678", "(84) 912 345 678", "0320192023",
        ]:
            with self.subTest(phone=phone):
                self.assertEqual(redact_pii(f"SĐT: {phone}, Hà Nội"), "SĐT: [REDACTED_PHONE], Hà Nội")

    def test_keeps_work_periods(self):
        for period in [
            "2019 - 2023", "2019-2023", "03/2019 - 05/2023", "03.2019 - 2023",
            "03-2019-2023", "03.2019 - 05.2023", "01 2019 - 12 2020", "2015 - 2018 - 2023",
            "(03.2019 - 2023)", "(03/2019 - 2023)", "02/2019 - 5/2023", "03/2019 – 05/2023",
            "05/12/1999 - 10 năm",
        ]:
            with self.subTest(period=period):
                self.assertEqual(redact_pii(f"Công ty X: {period} Backend"), f"Công ty X: {period} Backend")

    def test_keeps_large_amounts(self):
        for amount in ["84.500.000.000 VND", "84 300 000 000"]:
            with self.subTest(amount=amount):
                self.assertEqual(redact_pii(f"Doanh thu {amount}"), f"Doanh thu {amount}")

    def test_does_not_consume_following_number(self):
        self.assertEqual(redact_pii("0912345678\n3 năm kinh nghiệm"), "[REDACTED_PHONE]\n3 năm kinh nghiệm")
        self.assertEqual(redact_pii("0912345678 - 3 năm"), "[REDACTED_PHONE] - 3 năm")

    def test_hides_email(self):
        self.assertEqual(redact_pii("Email: a.b+cv@gmail.com"), "Email: [REDACTED_EMAIL]")


if __name__ == "__main__":
    unittest.main()
