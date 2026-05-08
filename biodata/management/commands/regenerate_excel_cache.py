"""
Management command to regenerate cache for all uploaded Excel files.

Usage:
    python manage.py regenerate_excel_cache
    python manage.py regenerate_excel_cache --file-id 5      # Regenerate specific file
    python manage.py regenerate_excel_cache --clear           # Clear all cache first
"""

from django.core.management.base import BaseCommand, CommandError
from biodata.models import ExcelFile
import os
import logging

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Regenerate cache for Excel files used in serial search'

    def add_arguments(self, parser):
        parser.add_argument(
            '--file-id',
            type=int,
            help='Regenerate cache for specific Excel file by ID',
        )
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear all cached files before regenerating',
        )

    def handle(self, *args, **options):
        from django.conf import settings
        cache_dir = os.path.join(settings.MEDIA_ROOT, 'excel_cache')

        # Clear cache if requested
        if options['clear']:
            if os.path.exists(cache_dir):
                import shutil
                try:
                    shutil.rmtree(cache_dir)
                    self.stdout.write(
                        self.style.SUCCESS(f'✓ Cleared cache directory: {cache_dir}')
                    )
                except Exception as e:
                    self.stdout.write(
                        self.style.ERROR(f'✗ Failed to clear cache: {e}')
                    )
                    raise CommandError(f'Failed to clear cache: {e}')

        # Get Excel files to process
        if options['file_id']:
            try:
                excel_files = [ExcelFile.objects.get(id=options['file_id'])]
                self.stdout.write(f'Processing Excel file ID: {options["file_id"]}')
            except ExcelFile.DoesNotExist:
                raise CommandError(f'Excel file with ID {options["file_id"]} not found')
        else:
            excel_files = ExcelFile.objects.all()
            self.stdout.write(f'Processing {excel_files.count()} Excel files')

        if not excel_files:
            self.stdout.write(self.style.WARNING('No Excel files found'))
            return

        success_count = 0
        error_count = 0

        for excel_file in excel_files:
            try:
                # Trigger save() which regenerates cache
                self.stdout.write(f'\nRegenerating cache for: {excel_file.file.name}')
                excel_file.save()
                self.stdout.write(
                    self.style.SUCCESS(f'✓ Successfully regenerated cache for {excel_file.file.name}')
                )
                success_count += 1
            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f'✗ Failed to regenerate cache for {excel_file.file.name}: {e}')
                )
                logger.error(f'Error regenerating cache for {excel_file.file.name}: {e}', exc_info=True)
                error_count += 1

        # Summary
        self.stdout.write('\n' + '='*60)
        self.stdout.write(
            self.style.SUCCESS(
                f'Cache regeneration complete! Success: {success_count}, Errors: {error_count}'
            )
        )

        if error_count > 0:
            raise CommandError(f'{error_count} file(s) failed to regenerate cache')
