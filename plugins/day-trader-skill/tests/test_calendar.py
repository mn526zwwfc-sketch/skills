"""The NYSE calendar is computed by rule and shared, byte for byte, by every script."""

import datetime
import json
import os
import re
import unittest

from _load import load, ROOT, FIX

SCRIPTS = [("trader-alerts", "alerts"), ("trader-entry", "entry"), ("trader-exit", "exit"),
           ("trader-risk", "check"), ("trader-scanner", "scan")]
BLOCK = re.compile(r"# --- NYSE calendar \(begin\) ---\n.*?# --- NYSE calendar \(end\) ---\n", re.S)
cal = load("trader-alerts", "alerts")

# The hand-kept tables v2.0.0 shipped with: the rules must reproduce them exactly.
V2_HOLIDAYS = {
    "2026-01-01": "New Year's Day", "2026-01-19": "Martin Luther King, Jr. Day",
    "2026-02-16": "Washington's Birthday", "2026-04-03": "Good Friday", "2026-05-25": "Memorial Day",
    "2026-06-19": "Juneteenth National Independence Day", "2026-07-03": "Independence Day (observed)",
    "2026-09-07": "Labor Day", "2026-11-26": "Thanksgiving Day", "2026-12-25": "Christmas Day",
    "2027-01-01": "New Year's Day", "2027-01-18": "Martin Luther King, Jr. Day",
    "2027-02-15": "Washington's Birthday", "2027-03-26": "Good Friday", "2027-05-31": "Memorial Day",
    "2027-06-18": "Juneteenth National Independence Day (observed)",
    "2027-07-05": "Independence Day (observed)", "2027-09-06": "Labor Day",
    "2027-11-25": "Thanksgiving Day", "2027-12-24": "Christmas Day (observed)",
}
V2_EARLY = {"2026-11-27", "2026-12-24", "2027-11-26"}


def _years(mapping, first, last):
    return {k: v for k, v in mapping.items() if first <= int(k[:4]) <= last}


class CalendarTest(unittest.TestCase):
    def test_every_script_carries_the_same_calendar_block(self):
        blocks = []
        for folder, name in SCRIPTS:
            with open(os.path.join(ROOT, folder, name + ".py"), encoding="utf-8") as f:
                m = BLOCK.search(f.read())
            self.assertIsNotNone(m, folder)
            blocks.append(m.group(0))
        self.assertEqual(len(set(blocks)), 1, "calendar blocks differ: copy the one in trader-alerts")

    def test_rules_reproduce_the_v2_tables(self):
        self.assertEqual(_years(cal.NYSE_HOLIDAYS, 2026, 2027), V2_HOLIDAYS)
        self.assertEqual(set(_years(cal.NYSE_EARLY_CLOSE, 2026, 2027)), V2_EARLY)

    def test_matches_exchange_calendars_2022_to_2035(self):
        with open(os.path.join(FIX, "calendar", "xnys-2022-2035.json"), encoding="utf-8") as f:
            ref = json.load(f)
        mine = {k for k in _years(cal.NYSE_HOLIDAYS, 2022, 2035)
                if datetime.date.fromisoformat(k).weekday() < 5}
        self.assertEqual(mine, set(ref["closed_weekdays"]) - set(ref["one_off_closures"]))
        self.assertEqual(set(_years(cal.NYSE_EARLY_CLOSE, 2022, 2035)), set(ref["early_closes_1pm"]))

    def test_2028_is_known_and_its_holidays_are_closed(self):
        self.assertIn(2028, cal.CALENDAR_YEARS)
        self.assertEqual(cal.trading_day(datetime.date(2028, 4, 14)), (False, "NYSE holiday: Good Friday"))
        self.assertEqual(cal.trading_day(datetime.date(2028, 7, 4)), (False, "NYSE holiday: Independence Day"))
        self.assertEqual(cal.session(datetime.date(2028, 7, 3))[1], cal.EARLY)
        self.assertTrue(cal.trading_day(datetime.date(2028, 4, 13))[0])

    def test_saturday_new_year_is_not_moved_to_friday(self):
        # 2028-01-01 and 2033-01-01 are Saturdays: NYSE trades on the Friday before
        self.assertNotIn("2027-12-31", cal.NYSE_HOLIDAYS)
        self.assertNotIn("2032-12-31", cal.NYSE_HOLIDAYS)


if __name__ == "__main__":
    unittest.main()
