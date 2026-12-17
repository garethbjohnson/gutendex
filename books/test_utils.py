import os
import tempfile
import unittest

from books import utils


RDF_TEMPLATE = '''<?xml version="1.0" encoding="utf-8"?>
<rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"
         xmlns:pg="http://www.gutenberg.org/2009/pgterms/"
         xmlns:dc="http://purl.org/dc/terms/"
         xmlns:dcam="http://purl.org/dc/dcam/">
  <pg:ebook rdf:about="https://www.gutenberg.org/ebooks/1">
    <dc:title>Test Book</dc:title>
    <pg:downloads>10</pg:downloads>
    {extra}
  </pg:ebook>
</rdf:RDF>
'''


class GetBookMissingFieldsTests(unittest.TestCase):
    def get_book(self, extra):
        with tempfile.NamedTemporaryFile('w', suffix='.rdf', delete=False) as handle:
            handle.write(RDF_TEMPLATE.format(extra=extra))
            path = handle.name
        try:
            return utils.get_book(1, path)
        finally:
            os.unlink(path)

    def test_missing_rights_sets_copyright_none(self):
        result = self.get_book('')
        self.assertIsNone(result['copyright'])

    def test_subject_without_value_is_skipped(self):
        result = self.get_book(
            '<dc:subject><rdf:Description>'
            '<dcam:memberOf rdf:resource="http://purl.org/dc/terms/LCSH"/>'
            '</rdf:Description></dc:subject>')
        self.assertEqual(result['subjects'], [])

    def test_file_without_format_is_skipped(self):
        result = self.get_book(
            '<pg:file rdf:about="https://example.org/1.txt"/>')
        self.assertEqual(result['formats'], {})

    def test_empty_birthdate_is_none(self):
        result = self.get_book(
            '<dc:creator><pg:agent><pg:name>Doe, Jane</pg:name>'
            '<pg:birthdate></pg:birthdate></pg:agent></dc:creator>')
        self.assertEqual(result['authors'][0]['birth'], None)
