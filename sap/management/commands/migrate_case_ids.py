from django.core.management.base import BaseCommand
from django.db import connection
from sap.models import DetectedAnomaly
import hashlib

class Command(BaseCommand):
    help = 'Migrate existing DetectedAnomaly records from FRD- to C- format case IDs'

    def handle(self, *args, **options):
        """Clear all existing records and prepare for fresh data with new C- format IDs"""
        try:
            count = DetectedAnomaly.objects.all().count()
            if count > 0:
                self.stdout.write(f"Found {count} existing records with old format")
                self.stdout.write("Deleting all DetectedAnomaly records to prepare for new C- format...")
                DetectedAnomaly.objects.all().delete()
                self.stdout.write(self.style.SUCCESS('✓ All old records deleted successfully'))
                self.stdout.write(self.style.WARNING('Next step: Call /sap/anomalies/detected/ endpoint to populate with new C-xxxx format IDs'))
            else:
                self.stdout.write(self.style.SUCCESS('✓ No existing records found - database is clean'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'✗ Error during migration: {str(e)}'))
