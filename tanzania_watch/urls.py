"""
URL configuration for tanzania_watch project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from core.views import map_view, review_list, review_article, dismiss_article, review_victim_list, review_victim_detail, dismiss_victim_record, trends_view
from core.views import methodology_view, contact_view, api_docs_view

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('core.urls')),
    path('', map_view, name='map'),
    path('review/', review_list, name='review_list'),
    path('trends/', trends_view, name='trends'),
    path('contact/', contact_view, name='contact'),
    path('api-docs/', api_docs_view, name='api_docs'),
    path('methodology/', methodology_view, name='methodology'),
    path('review/<int:article_id>/', review_article, name='review_article'),
    path('review/<int:article_id>/dismiss/', dismiss_article, name='dismiss_article'),
    path('review/victims/', review_victim_list, name='review_victim_list'),
    path('review/victims/<int:record_id>/', review_victim_detail, name='review_victim_detail'),
    path('review/victims/<int:record_id>/dismiss/', dismiss_victim_record, name='dismiss_victim_record'),
]
