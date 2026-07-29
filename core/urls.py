from rest_framework.routers import DefaultRouter
from django.urls import path
from .views import RegionViewSet, EventViewSet, event_stats, yearly_stats

router = DefaultRouter()
router.register('regions', RegionViewSet)
router.register('events', EventViewSet)

urlpatterns = router.urls + [
    path('stats/', event_stats, name='event_stats'),
    path('yearly-stats/', yearly_stats, name='yearly_stats'),
]