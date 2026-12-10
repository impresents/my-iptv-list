import unittest
import gzip
from datetime import datetime, timezone
import xml.etree.ElementTree as ET
import epg_scraper as e
class Tests(unittest.TestCase):
 def test_time_unchanged(self):
  self.assertEqual(e.fix_time('20261001090000 +0000',3),'20261001120000 +0300')
  self.assertEqual(e.fix_time('20261001090000 +0300',3),'20261001090000 +0300')
 def test_compressed_and_plain_feed(self):
  xml=b'<tv><programme><title>Test</title></programme></tv>'
  for data in (xml,gzip.compress(xml)):
   self.assertEqual(e.parse_feed(data).findtext('programme/title'),'Test')
  with self.assertRaises(ValueError):e.parse_feed(b'<tv/>')
  with self.assertRaises(Exception):e.parse_feed(b'\x1f\x8bbroken')
 def test_suffix(self):
  self.assertEqual(e.normalize('TRT SPOR YILDIZ HD.tr'),e.normalize('TRT Spor Yıldız'))
  self.assertNotEqual(e.normalize('Konya TV'),e.normalize('ATV'))
 def test_programs_required(self):
  root=ET.fromstring('<tv><channel id="ATV"><display-name>ATV</display-name></channel></tv>')
  self.assertEqual(e.schedules(root,datetime.now(timezone.utc)),{})
 def test_failure_rejects_output(self):
  def fail(url):raise OSError('offline')
  with self.assertRaises(ValueError):e.build(datetime.now(timezone.utc),fetch=fail)
 def test_old_times_not_shifted_twice(self):
  root=ET.fromstring('<tv><channel id="NOW"><display-name>NOW</display-name></channel><programme channel="NOW" start="20261001120000 +0300" stop="20261001130000 +0300"><title>Test</title></programme></tv>')
  rows=e.schedules(root,datetime(2026,10,1,9,30,tzinfo=timezone.utc),convert=False)
  self.assertEqual(rows['NOW'][0].get('start'),'20261001120000 +0300')
if __name__=='__main__':unittest.main()
