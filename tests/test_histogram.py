import csv
import tempfile
import unittest
from pathlib import Path

from associations import Histogram


class HistogramInputTests(unittest.TestCase):

	def test_csv_and_rows(self):
		rows = [('day', 'ignore', 'weather'), ('Mon', 'x', 'fine'),
		        ('Tue', 'y', ''), ('Mon', 'z', 'fine')]
		fields = ['weather', 'day']
		with tempfile.TemporaryDirectory() as folder:
			path = Path(folder) / 'observations.csv'
			with path.open('w', newline='') as file:
				csv.writer(file).writerows(rows)
			expected = Histogram(path, fields)
			expected.count()

		for table in (rows, iter(rows), [dict(zip(rows[0], r)) for r in rows[1:]]):
			hist = Histogram(fields=fields)
			hist.count(table)
			self.assertEqual(hist.ordered_fields, expected.ordered_fields)
			for day in ('Mon', 'Tue'):
				for weather in ('fine', ''):
					self.assertEqual(hist.get(day, weather), expected.get(day, weather))
			self.assertEqual(hist.get('Mon', 'fine'), 2)

	def test_recount_and_missing_key(self):
		hist = Histogram(fields=['day', 'weather'])
		hist.count([{'day': 'Mon', 'weather': 'rain'}, {'day': 'Tue'}])
		self.assertEqual(hist.get('Tue', None), 1)
		hist.count([['day', 'weather'], ['Wed', 'fine']])
		self.assertEqual(hist.get('Wed', 'fine'), 1)
		self.assertNotIn('Mon', hist.field_index)

	def test_row_hook_and_input_ownership(self):
		class Normalised(Histogram):
			def fix_row(self, row):
				return [word.lower() for word in row]

		rows = [['day'], ['MON'], ['Mon']]
		hist = Normalised(fields=['day'])
		hist.count(rows)
		self.assertEqual(hist.get('mon'), 2)
		self.assertEqual(rows[1], ['MON'])

	def test_empty_input(self):
		with self.assertRaisesRegex(ValueError, 'header'):
			Histogram(fields=['day']).count([])

	def test_header_only(self):
		hist = Histogram(fields=['day'])
		hist.count([['day']])
		self.assertEqual(hist.histogram.shape, (0,))
