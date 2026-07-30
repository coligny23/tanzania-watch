from rest_framework import viewsets
from rest_framework.filters import SearchFilter
from django_filters.rest_framework import DjangoFilterBackend
from .models import Region, Event
from .serializers import RegionSerializer, EventSerializer
from django.shortcuts import render
from django.shortcuts import render, redirect, get_object_or_404
from .models import PendingArticle, PendingVictimRecord, YearlyStatistic
from .forms import EventReviewForm
from .forms import EventReviewForm, VictimPromotionForm, ContactMessageForm
from datetime import date
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.db.models import Count
from .models import Event
import time
from django_filters import rest_framework as django_filters



def map_view(request):
    return render(request, 'index.html')

class RegionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Region.objects.all()
    serializer_class = RegionSerializer


class EventFilter(django_filters.FilterSet):
    date_from = django_filters.DateFilter(field_name='date_occurred', lookup_expr='gte')
    date_to = django_filters.DateFilter(field_name='date_occurred', lookup_expr='lte')

    class Meta:
        model = Event
        fields = ['category', 'region', 'casualty_status']


class EventViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Event.objects.filter(verified=True).select_related('region')
    serializer_class = EventSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_class = EventFilter
    search_fields = ['title', 'description']

def review_list(request):
    articles = PendingArticle.objects.filter(processed=False).order_by('-published_date')
    return render(request, 'review_list.html', {'articles': articles})


def review_article(request, article_id):
    article = get_object_or_404(PendingArticle, id=article_id)

    if request.method == 'POST':
        form = EventReviewForm(request.POST)
        if form.is_valid():
            form.save()
            article.processed = True
            article.save()
            return redirect('review_list')
    else:
        # Pre-fill the form with what we already know from the article
        form = EventReviewForm(initial={
            'title': article.title,
            'description': article.summary,
            'source_url': article.link,
        })

    return render(request, 'review_detail.html', {'form': form, 'article': article})


def dismiss_article(request, article_id):
    # For articles that aren't actually relevant events (sports, politics, etc.)
    article = get_object_or_404(PendingArticle, id=article_id)
    article.processed = True
    article.save()
    return redirect('review_list')



def review_victim_list(request):
    records = PendingVictimRecord.objects.filter(processed=False)
    return render(request, 'review_victim_list.html', {'records': records})


def review_victim_detail(request, record_id):
    record = get_object_or_404(PendingVictimRecord, id=record_id)

    if request.method == 'POST':
        form = VictimPromotionForm(request.POST)
        if form.is_valid():
            form.save()
            record.processed = True
            record.save()
            return redirect('review_victim_list')
    else:
        display_title = f"{record.first_name} {record.surname_initial} — {record.get_status_display()}"
        display_description = (
            f"Recorded as {record.get_status_display().lower()} in documentation of the "
            f"October 29, 2025 election period events."
        )
        form = VictimPromotionForm(initial={
            'title': display_title,
            'description': display_description,
            'category': 'security',
            'casualty_status': record.status,  # 'killed', 'missing', or 'wounded' — maps directly
            'source_url': 'https://tanzaniamassacre.org',
            'secondary_source_url': record.detail_url,
            'date_occurred': date(2025, 10, 29),
        })

    return render(request, 'review_victim_detail.html', {'form': form, 'record': record})

def dismiss_victim_record(request, record_id):
    record = get_object_or_404(PendingVictimRecord, id=record_id)
    record.processed = True
    record.save()
    return redirect('review_victim_list')

@api_view(['GET'])
def event_stats(request):
    verified_events = Event.objects.filter(verified=True)

    category = request.GET.get('category')
    region = request.GET.get('region')

    if category:
        verified_events = verified_events.filter(category=category)
    if region:
        verified_events = verified_events.filter(region=region)

    category_counts = (
        verified_events.values('category')
        .annotate(count=Count('id'))
        .order_by('-count')
    )

    casualty_counts = (
        verified_events.exclude(casualty_status='')
        .values('casualty_status')
        .annotate(count=Count('id'))
        .order_by('-count')
    )

    return Response({
        'total_events': verified_events.count(),
        'by_category': list(category_counts),
        'by_casualty_status': list(casualty_counts),
    })

@api_view(['GET'])
def yearly_stats(request):
    stats = YearlyStatistic.objects.all().order_by('year')
    data = {}
    for stat in stats:
        if stat.category not in data:
            data[stat.category] = {}
        if stat.source not in data[stat.category]:
            data[stat.category][stat.source] = []
        data[stat.category][stat.source].append({'year': stat.year, 'count': stat.count})
    return Response(data)

def trends_view(request):
    return render(request, 'trends.html')

def methodology_view(request):
    return render(request, 'methodology.html')


def contact_view(request):
    if request.method == 'POST':
        form = ContactMessageForm(request.POST)
        if form.is_valid():
            # Don't save the honeypot/timing fields to the database —
            # they're validation-only, not part of the actual message.
            contact_message = form.save(commit=False)
            contact_message.save()
            fresh_form = ContactMessageForm(initial={'form_rendered_at': time.time()})
            return render(request, 'contact.html', {'form': fresh_form, 'submitted': True})
        else:
            # If it failed only due to spam checks, silently show a generic
            # "thank you" anyway — don't tip off bots about what tripped it.
            spam_only = set(form.errors.keys()).issubset({'website', 'form_rendered_at'})
            if spam_only:
                fresh_form = ContactMessageForm(initial={'form_rendered_at': time.time()})
                return render(request, 'contact.html', {'form': fresh_form, 'submitted': True})
    else:
        form = ContactMessageForm(initial={'form_rendered_at': time.time()})

    return render(request, 'contact.html', {'form': form, 'submitted': False})

def api_docs_view(request):
    return render(request, 'api_docs.html')