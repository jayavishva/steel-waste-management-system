from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .views import (
    RegisterAPIView, LoginAPIView, LogoutAPIView, MeAPIView,
    PredictAPIView,
    WasteRecordListAPIView, WasteRecordDetailAPIView,
    StatsAPIView,
)

urlpatterns = [

    # ── Auth ──────────────────────────────────────────────────────────────────
    path('auth/register/', RegisterAPIView.as_view(), name='api-register'),
    path('auth/login/',    LoginAPIView.as_view(),    name='api-login'),
    path('auth/logout/',   LogoutAPIView.as_view(),   name='api-logout'),
    path('auth/refresh/',  TokenRefreshView.as_view(), name='api-token-refresh'),
    path('auth/me/',       MeAPIView.as_view(),        name='api-me'),

    # ── Prediction ────────────────────────────────────────────────────────────
    path('predict/',       PredictAPIView.as_view(),          name='api-predict'),

    # ── Records ───────────────────────────────────────────────────────────────
    path('records/',       WasteRecordListAPIView.as_view(),   name='api-records'),
    path('records/<int:pk>/', WasteRecordDetailAPIView.as_view(), name='api-record-detail'),

    # ── Stats ─────────────────────────────────────────────────────────────────
    path('stats/',         StatsAPIView.as_view(),            name='api-stats'),
]
