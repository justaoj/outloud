"""One-time update (Build 152, John 2026-12-13): give an overall score to talks that the more-than-half rule now covers.

A finished feedback run whose whole-talk part was withheld as 'presentation_incomplete' is queued again when its inputs
are unchanged and more than half of the gradable slides are done. Only the whole-talk part is made; slide results are
kept. Runs that already have an overall score are never touched.
"""
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from rehearsals.feedback_v3 import llm, pipeline
from rehearsals.models import FeedbackRun


class Command(BaseCommand):
    help = 'Queue the whole-talk part for finished runs that now meet the more-than-half rule.'

    def add_arguments(self, parser):
        parser.add_argument('--dry-run', action='store_true', help='List the runs without changing anything.')

    def handle(self, *args, dry_run=False, **options):
        config = llm.Config.from_env()
        found = []
        for run in FeedbackRun.objects.filter(status=FeedbackRun.Status.COMPLETED).select_related('attempt__deck', 'context'):
            whole = (run.result or {}).get('whole') or {}
            if whole.get('reason') != 'presentation_incomplete':
                continue
            latest = pipeline.latest_run(run.attempt, run.context, run.selected_scope_key)
            if not latest or latest.pk != run.pk:
                continue
            try:
                inputs = pipeline.load_inputs(run.attempt, run.context, config.model, scope=run.selected_scope)
            except Exception as error:  # A source that no longer loads is left as it is.
                self.stdout.write(f'skip {run.pk}: {getattr(error, "code", type(error).__name__)}')
                continue
            if inputs.fingerprint != run.fingerprint or not pipeline.presentation_complete(inputs):
                continue
            found.append(run)
            self.stdout.write(f'{"would queue" if dry_run else "queue"} {run.pk} deck={run.attempt.deck_id} '
                              f'slides={len(inputs.slides)}')
        if not dry_run:
            for run in found:
                with transaction.atomic():
                    locked = FeedbackRun.objects.select_for_update().get(pk=run.pk)
                    if locked.status != FeedbackRun.Status.COMPLETED:
                        continue
                    result = dict(locked.result or {})
                    result['whole'] = {'status': 'pending'}
                    locked.result = result
                    locked.status, locked.error, locked.queued_at = FeedbackRun.Status.QUEUED, None, timezone.now()
                    locked.started_at = locked.finished_at = None
                    locked.worker_attempts = 0
                    locked.save(update_fields=['result', 'status', 'error', 'queued_at', 'started_at', 'finished_at',
                                               'worker_attempts'])
                    transaction.on_commit(lambda run_id=locked.pk: pipeline.publish(run_id))
        self.stdout.write(f'{len(found)} run(s) {"found" if dry_run else "queued"}')
