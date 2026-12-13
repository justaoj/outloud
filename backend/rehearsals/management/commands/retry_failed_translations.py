"""Requeue display translations that failed for good, e.g. after a validation fix is deployed (Build 146)."""
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from rehearsals.models import DisplayTranslation
from rehearsals.services import prepared_display


class Command(BaseCommand):
    help = 'Give finally failed display translations from the last N days a fresh set of correction retries.'

    def add_arguments(self, parser):
        parser.add_argument('--days', type=int, default=7)
        parser.add_argument('--dry-run', action='store_true')

    def handle(self, *args, days, dry_run, **options):
        now = timezone.now()
        # A row with no scheduled retry is final; a scheduled one is already being retried.
        final = DisplayTranslation.objects.filter(state='failed', prepared_retry_at__isnull=True,
                                                  updated_at__gte=now - timedelta(days=days))
        count = final.count()
        if dry_run:
            self.stdout.write(f'{count} failed translations would be requeued')
            return
        ids = list(final.values_list('pk', flat=True))
        DisplayTranslation.objects.filter(pk__in=ids).update(prepared_retries=0, prepared_retry_kind='correction',
                                                             prepared_retry_at=now, transient_failures=0)
        # Rows behind a prepared bundle are started now; others restart when a phone next asks for them.
        for _ in range(0, len(ids), 8):
            prepared_display._retry(DisplayTranslation.objects.filter(pk__in=ids))
        self.stdout.write(f'{count} failed translations requeued')
