from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/',  admin.site.urls),
    path('',        include('waste_app.urls')),   # main web app
    path('auth/',   include('waste_app.auth_urls')),  # login / register
    path('api/',    include('api.urls')),          # REST API
]
