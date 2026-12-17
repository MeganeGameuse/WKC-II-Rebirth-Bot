import unittest
from datetime import datetime, timezone
from geonet.core.rebirth_v3_storage import parse_departure

class HoursTests(unittest.TestCase):
    now=datetime(2026,12,13,17,15,tzinfo=timezone.utc).timestamp()
    def test_today(self):
        expected=parse_departure('2026-12-13 21:30','Europe/Paris',self.now)
        for value in ('21h30','21:30','21H30',"aujourd'hui 21h30",'aujourd’hui 21:30'):
            self.assertEqual(parse_departure(value,'Europe/Paris',self.now),expected)
    def test_tomorrow(self):
        self.assertEqual(parse_departure('demain 21:30','Europe/Paris',self.now),parse_departure('14/12/2026 21h30','Europe/Paris',self.now))
    def test_immediate(self):
        self.assertEqual(parse_departure('maintenant','Europe/Paris',self.now),int(self.now))
    def test_past_and_bad(self):
        for value in ('12:00','25h10','21h99','31/02/2027 21:30','abc','2027-07-01 20:00'):
            with self.subTest(value=value),self.assertRaises(ValueError):
                parse_departure(value,'Europe/Paris',self.now)
    def test_timezone_local_day(self):
        self.assertEqual(parse_departure('demain 05:30','Asia/Tokyo',self.now),parse_departure('2026-12-14 05:30','Asia/Tokyo',self.now)+86400)
    def test_dst(self):
        for now, value in [(datetime(2027,3,27,tzinfo=timezone.utc).timestamp(),'2027-03-28 02:30'),(datetime(2027,10,30,tzinfo=timezone.utc).timestamp(),'2027-10-31 02:30')]:
            with self.assertRaisesRegex(ValueError,'changement d’heure'):
                parse_departure(value,'Europe/Paris',now)
    def test_discord_timestamp(self):
        stamp=int(self.now)+3600
        self.assertEqual(parse_departure(f'<t:{stamp}:F>','Europe/Paris',self.now),stamp)
if __name__=='__main__': unittest.main()
