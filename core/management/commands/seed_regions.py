import json
import os
from django.core.management.base import BaseCommand
from django.conf import settings
from core.models import Region


class Command(BaseCommand):
    help = 'Seed the database with Tanzania region data from GeoJSON'

    def handle(self, *args, **kwargs):
        filepath = os.path.join(settings.BASE_DIR, 'data', 'tz_regions.geojson')

        with open(filepath, 'r', encoding='utf-8') as f:
            geojson_data = json.load(f)

        created_count = 0
        skipped_count = 0

        for feature in geojson_data['features']:
            properties = feature['properties']
            geometry = feature['geometry']

            # HDX files usually name the region field something like
            # 'ADM1_EN' — print(properties) once if this key doesn't match
            name = properties.get('ADM1_EN') or properties.get('shapeName')

            if not name:
                self.stdout.write(self.style.WARNING(f"Skipped a feature with no name: {properties}"))
                skipped_count += 1
                continue

            centroid_lat, centroid_lon = self.calculate_centroid(geometry)

            region, created = Region.objects.update_or_create(
                name=name,
                defaults={
                    'latitude': centroid_lat,
                    'longitude': centroid_lon,
                    'geojson_boundary': geometry,
                }
            )

            if created:
                created_count += 1

        self.stdout.write(self.style.SUCCESS(
            f"Done. Created/updated {created_count} regions. Skipped {skipped_count}."
        ))

    def calculate_centroid(self, geometry):
        """Rough centroid calculation — averages all points in the polygon.
        Good enough for placing a label/marker, not for precise GIS work."""
        coords = geometry['coordinates']
        geom_type = geometry['type']

        points = []
        if geom_type == 'Polygon':
            points = coords[0]
        elif geom_type == 'MultiPolygon':
            for polygon in coords:
                points.extend(polygon[0])

        lats = [point[1] for point in points]
        lons = [point[0] for point in points]

        return sum(lats) / len(lats), sum(lons) / len(lons)