"""
python manage.py add_commercial_listings

Adds the demo commercial listings (shops, offices, showrooms, warehouses,
multi-storey buildings) with real photos to an existing database WITHOUT
deleting anything. Listings whose title already exists are skipped, so it is
safe to run more than once.
"""
import random
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from listings.models import Listing
from locations.models import Locality
from submissions.constants import COMMERCIAL_TYPES

from .seed_demo import Command as SeedDemo


class Command(BaseCommand):
    help = "Add demo commercial listings without touching existing data."

    def handle(self, *args, **options):
        seeder = SeedDemo(stdout=self.stdout, stderr=self.stderr)
        seeder.rng = random.Random(42)
        seeder.now = timezone.now()
        seeder.media_demo = Path(settings.MEDIA_ROOT) / "demo"
        seeder.load_photo_library()  # copies photos into media; never deletes
        seeder.localities = list(Locality.objects.all())
        before = Listing.objects.filter(property_type__in=COMMERCIAL_TYPES).count()
        with transaction.atomic():
            seeder.create_commercial_listings()
        after = Listing.objects.filter(property_type__in=COMMERCIAL_TYPES).count()
        self.stdout.write(self.style.SUCCESS(f"Added {after - before} commercial listings ({after} commercial in total)."))
