from datetime import date
from django.core.management.base import BaseCommand
from django.db.models import Q
from core.models import PendingVictimRecord, Region, Event


class Command(BaseCommand):
    help = 'Auto-promote pending victim records whose region matches a known Region, leaving unmatched ones for manual review'

    def handle(self, *args, **kwargs):
        pending = PendingVictimRecord.objects.filter(processed=False)
        regions = list(Region.objects.all())

        promoted_count = 0
        left_for_review = 0

        for record in pending:
            matched_region = self.match_region(record.region_name, regions)

            if not matched_region:
                left_for_review += 1
                continue

            title = f"{record.first_name} {record.surname_initial} — {record.get_status_display()}"
            description = (
                f"Recorded as {record.get_status_display().lower()} in documentation of the "
                f"October 29, 2025 election period events."
            )

            Event.objects.create(
                title=title,
                description=description,
                category='security',
                casualty_status=record.status,
                region=matched_region,
                latitude=matched_region.latitude,
                longitude=matched_region.longitude,
                source_url='https://tanzaniamassacre.org',
                secondary_source_url=record.detail_url,
                date_occurred=date(2025, 10, 29),
                verified=True,
                auto_promoted=True,
            )

            record.processed = True
            record.save()
            promoted_count += 1

        self.stdout.write(self.style.SUCCESS(
            f"Auto-promoted {promoted_count} records. "
            f"Left {left_for_review} unmatched records for manual review."
        ))

    def match_region(self, region_name, regions):
        """Match the free-text region name from the scraped record against
        known Region objects. Case-insensitive, and tries partial matches
        both directions since naming conventions differ slightly between
        the source site and our seeded region names."""
        if not region_name or not region_name.strip():
            return None

        cleaned = region_name.strip().lower()

        for region in regions:
            region_lower = region.name.lower()
            if cleaned == region_lower or cleaned in region_lower or region_lower in cleaned:
                return region

        return None