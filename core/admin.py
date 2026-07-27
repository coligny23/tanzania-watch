from django.contrib import admin
from .models import Region, Event, PendingArticle, PendingVictimRecord


@admin.register(Region)
class RegionAdmin(admin.ModelAdmin):
    list_display = ('name', 'latitude', 'longitude')
    search_fields = ('name',)


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'region', 'date_occurred', 'verified')
    list_filter = ('category', 'verified', 'region')
    search_fields = ('title', 'description')


@admin.register(PendingArticle)
class PendingArticleAdmin(admin.ModelAdmin):
    list_display = ('title', 'source', 'published_date', 'processed')
    list_filter = ('source', 'processed')
    search_fields = ('title', 'summary')

@admin.register(PendingVictimRecord)
class PendingVictimRecordAdmin(admin.ModelAdmin):
    list_display = ('first_name', 'surname_initial', 'region_name', 'status', 'processed')
    list_filter = ('status', 'processed', 'region_name')