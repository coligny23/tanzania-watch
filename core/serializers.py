from rest_framework import serializers
from .models import Region, Event


class RegionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Region
        fields = ['id', 'name', 'latitude', 'longitude', 'geojson_boundary']


class EventSerializer(serializers.ModelSerializer):
    region_name = serializers.CharField(source='region.name', read_only=True)
    category_display = serializers.CharField(source='get_category_display', read_only=True)

    class Meta:
        model = Event
        fields = [
            'id', 'title', 'description', 'category', 'category_display',
            'region', 'region_name', 'latitude', 'longitude',
            'source_url', 'secondary_source_url', 'date_occurred', 'date_reported', 'verified'
        ]