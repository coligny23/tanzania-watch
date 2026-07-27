import feedparser
from datetime import datetime, timezone
from django.core.management.base import BaseCommand
from core.models import PendingArticle

FEEDS = {
    'thechanzo': 'https://thechanzo.com/feed/',
    'jambotv': 'https://jambo.co.tz/feed/',
}


class Command(BaseCommand):
    help = 'Fetch latest articles from The Chanzo and Jambo TV RSS feeds into PendingArticle staging table'

    def handle(self, *args, **kwargs):
        total_created = 0
        total_skipped = 0

        for source_key, feed_url in FEEDS.items():
            self.stdout.write(f"Fetching {source_key}...")
            feed = feedparser.parse(feed_url)

            for entry in feed.entries:
                link = entry.get('link')
                title = entry.get('title', '(no title)')

                if not link:
                    continue

                # Skip if we've already stored this exact article
                if PendingArticle.objects.filter(link=link).exists():
                    total_skipped += 1
                    continue

                # RSS gives published date as a time struct; convert to a real datetime
                published = None
                if entry.get('published_parsed'):
                    published = datetime(*entry.published_parsed[:6], tzinfo=timezone.utc)

                # Summary sometimes contains HTML tags, strip the basics later during review;
                # for now just store the raw summary text if present
                summary = entry.get('summary', '')

                PendingArticle.objects.create(
                    source=source_key,
                    title=title,
                    link=link,
                    summary=summary,
                    published_date=published,
                )
                total_created += 1

        self.stdout.write(self.style.SUCCESS(
            f"Done. Created {total_created} new articles. Skipped {total_skipped} duplicates."
        ))