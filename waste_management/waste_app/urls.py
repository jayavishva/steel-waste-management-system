from django.urls import path
from . import views

urlpatterns = [
    path('',                 views.home,         name='home'),
    path('dashboard/',        views.dashboard,     name='dashboard'),
    path('predict/',         views.predict,       name='predict'),
    path('history/',         views.history,       name='history'),
    path('analytics/',       views.analytics,      name='analytics'),
    path('profile/',         views.profile,        name='profile'),
    path('delete/<int:pk>/', views.delete_record, name='delete_record'),
    path('api-docs/',        views.api_docs,      name='api_docs'),
    path('api/stats/',       views.api_stats,     name='api_stats'),
]
