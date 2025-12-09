"""
URL configuration for core project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
"""

from django.urls import path, include

from api.admin import custom_admin_site

urlpatterns = [
    # Custom Admin with Firestore support
    path('admin/', custom_admin_site.urls),
    
    # API endpoints
    path('api/v1/', include('api.urls', namespace='api')),
]
