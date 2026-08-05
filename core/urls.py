# Django URL Configuration for the World Cup project, defining routes for matches, match details, dashboard, and team comparison.
# core/urls.py
from django.urls import path
from . import views

urlpatterns = [
    # 專題簡報主頁面（精簡為 2 個主模組）
    path('overview/', views.overview, name='overview'),
    path('insights/', views.insights, name='insights'),
    
    # 動態互動系統
    path('dashboard/', views.dashboard, name='dashboard'),
    path('compare/', views.compare, name='compare'),
    path('matches/', views.matches_list, name='matches_list'),
    path('matches/<int:match_id>/', views.match_detail, name='match_detail'),
    
    # 預設首頁直接導向專案總覽
    path('', views.overview, name='index'),
]