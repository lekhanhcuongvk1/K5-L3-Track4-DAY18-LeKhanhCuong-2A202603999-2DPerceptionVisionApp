import csv
import io
import json
import unittest

from gauge.app import app
from gauge.data import ROOT, render


class GaugeIntegrationTests(unittest.TestCase):
    def setUp(self): self.client=app.test_client()

    def upload(self,value,low='20',high='70'):
        image=io.BytesIO();render(value,31,9).save(image,format='PNG');image.seek(0)
        return self.client.post('/api/read',data={'image':(image,'gauge.png'),'low':low,'high':high})

    def test_unseen_demo_images_drive_alerts(self):
        for value,expected in ((10,'LOW'),(45,'NORMAL'),(90,'HIGH')):
            with self.subTest(value=value):
                response=self.upload(value)
                self.assertEqual(response.status_code,200)
                self.assertLess(abs(response.json['value']-value),5)
                self.assertEqual(response.json['state'],expected)

    def test_user_threshold_changes_decision(self):
        a=self.upload(60,high='50');b=self.upload(60,high='80')
        self.assertEqual(a.json['value'],b.json['value'])
        self.assertEqual(a.json['state'],'HIGH');self.assertEqual(b.json['state'],'NORMAL')

    def test_invalid_requests_rejected(self):
        self.assertEqual(self.upload(45,low='80',high='20').status_code,400)
        self.assertEqual(self.upload(45,low='nan').status_code,400)
        self.assertEqual(self.client.post('/api/read').status_code,400)
        self.assertEqual(self.client.post('/api/read',data={'image':(io.BytesIO(b'bad'),'x.png')}).status_code,400)
        self.assertEqual(self.client.get('/api/sample?value=bad').status_code,400)
        self.assertEqual(self.client.get('/api/sample?value=nan').status_code,400)

    def test_dataset_sources_and_images_disjoint(self):
        with (ROOT/'dataset/manifest.csv').open() as f: rows=list(csv.DictReader(f))
        groups={}
        for row in rows: groups.setdefault(row['source'],set()).add(row['split'])
        self.assertTrue(all(len(s)==1 for s in groups.values()))
        self.assertEqual(len(rows),len({r['sha256'] for r in rows}))

    def test_measured_model_beats_constant_baseline(self):
        m=json.loads((ROOT/'docs/test-metrics.json').read_text())
        self.assertLess(m['MAE'],m['baseline_constant_MAE'])


if __name__=='__main__': unittest.main()
