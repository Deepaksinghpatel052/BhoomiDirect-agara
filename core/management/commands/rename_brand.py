"""
python manage.py rename_brand

Replaces the old brand name "BhoomiDirect" with "Nagi Realty" in text that is
stored in the database (blog posts, FAQs, testimonials, listings ...).
Only text is changed; no rows are added or deleted. Safe to run more than once.
"""
from django.apps import apps
from django.core.management.base import BaseCommand
from django.db import models, transaction

OLD, NEW = "BhoomiDirect", "Nagi Realty"


class Command(BaseCommand):
    help = "Replace the old brand name in stored text."

    def handle(self, *args, **options):
        changed = 0
        with transaction.atomic():
            for model in apps.get_models():
                fields = [f.name for f in model._meta.get_fields()
                          if isinstance(f, (models.CharField, models.TextField)) and not f.choices and f.concrete]
                for field in fields:
                    for obj in model.objects.filter(**{f"{field}__contains": OLD}).only("pk", field):
                        current = getattr(obj, field)
                        value = current.replace(OLD, NEW)
                        if value == current:  # SQLite LIKE is case-insensitive; skip non-matches
                            continue
                        model.objects.filter(pk=obj.pk).update(**{field: value})
                        changed += 1
        self.stdout.write(self.style.SUCCESS(f"Updated {changed} stored text values."))
