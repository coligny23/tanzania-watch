import re
import time
import requests
from bs4 import BeautifulSoup
from django.core.management.base import BaseCommand
from core.models import PendingVictimRecord

BASE_URL = "https://tanzaniamassacre.org/"

STATUS_MAP = {
    'Aliuwawa': 'killed',
    'Hajulikani Alipo': 'missing',
    'Alijeruhiwa': 'wounded',
}


class Command(BaseCommand):
    help = 'Scrape victim records from tanzaniamassacre.org into staging table'

    def handle(self, *args, **kwargs):
        session = requests.Session()
        page = 1
        max_pages = 25  # site has ~756 entries / 50 per page ≈ 16 pages; 25 is a safe ceiling
        total_created = 0
        total_skipped = 0

        while page <= max_pages:
            response = session.get(BASE_URL, params={'pg': page}, timeout=15)
            self.stdout.write(f"Fetched page {page}, status {response.status_code}")
            if response.status_code != 200:
                self.stdout.write(self.style.WARNING(f"Page {page} returned {response.status_code}, stopping."))
                break

            soup = BeautifulSoup(response.text, 'html.parser')
            rows = soup.select('table tr')[1:]  # skip header row

            if not rows:
                self.stdout.write(f"No more rows found at page {page}, stopping.")
                break

            for row in rows:
                cells = row.find_all('td')
                if len(cells) < 6:
                    continue

                last_name = cells[0].get_text(strip=True)
                first_name = cells[1].get_text(strip=True)
                region = cells[2].get_text(strip=True)
                age = cells[3].get_text(strip=True)
                status_text = cells[4].get_text(strip=True)
                link_tag = cells[5].find('a')
                detail_url = link_tag['href'] if link_tag else None

                if not detail_url or not first_name:
                    continue

                if PendingVictimRecord.objects.filter(detail_url=detail_url).exists():
                    total_skipped += 1
                    continue

                status_code = STATUS_MAP.get(status_text, 'killed')
                surname_initial = f"{last_name[0]}." if last_name else ''

                PendingVictimRecord.objects.create(
                    first_name=first_name,
                    surname_initial=surname_initial,
                    region_name=region,
                    age=age,
                    status=status_code,
                    detail_url=detail_url,
                )
                total_created += 1

            page += 1
            time.sleep(1)

        self.stdout.write(self.style.SUCCESS(
            f"Done. Created {total_created} new records. Skipped {total_skipped} duplicates."
        ))