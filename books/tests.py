import os
import tempfile
from unittest import mock

from django.test import SimpleTestCase

from books.management.commands import updatecatalog


class UpdateCatalogTempDirectoryTests(SimpleTestCase):
    def test_existing_temp_directory_is_not_deleted(self):
        with tempfile.TemporaryDirectory() as scratch:
            temp_path = os.path.join(scratch, 'tmp')
            log_dir = os.path.join(scratch, 'log')
            os.makedirs(temp_path)
            os.makedirs(log_dir)
            sentinel = os.path.join(temp_path, 'leftover.txt')
            with open(sentinel, 'w') as handle:
                handle.write('keep me')

            with mock.patch.object(updatecatalog, 'TEMP_PATH', temp_path), \
                 mock.patch.object(updatecatalog, 'LOG_DIRECTORY', log_dir), \
                 mock.patch.object(
                     updatecatalog, 'LOG_PATH',
                     os.path.join(log_dir, 'test.txt')), \
                 mock.patch.object(updatecatalog, 'send_log_email'):
                updatecatalog.Command().handle()

            self.assertTrue(os.path.exists(sentinel))
