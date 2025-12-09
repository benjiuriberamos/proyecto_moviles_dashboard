"""
Admin Configuration Module

Configures custom admin site with Firestore product management.
"""

from django.contrib import admin
from django.urls import path

from api.admin_views import (
    ProductListView,
    ProductCreateView,
    ProductUpdateView,
    ProductDeleteView,
    ProductDetailView,
)


class CustomAdminSite(admin.AdminSite):
    """
    Custom Admin Site with Firestore product management.
    
    Extends Django's AdminSite to include custom views for
    managing products stored in Firebase Firestore.
    """
    
    site_header = 'Panel de Administración'
    site_title = 'Dashboard Admin'
    index_title = 'Bienvenido al Panel de Control'
    
    def get_urls(self):
        """Add custom product management URLs to admin."""
        urls = super().get_urls()
        
        custom_urls = [
            # Product CRUD URLs
            path(
                'firestore/products/',
                self.admin_view(ProductListView.as_view()),
                name='product_list'
            ),
            path(
                'firestore/products/create/',
                self.admin_view(ProductCreateView.as_view()),
                name='product_create'
            ),
            path(
                'firestore/products/<str:product_id>/',
                self.admin_view(ProductDetailView.as_view()),
                name='product_detail'
            ),
            path(
                'firestore/products/<str:product_id>/edit/',
                self.admin_view(ProductUpdateView.as_view()),
                name='product_update'
            ),
            path(
                'firestore/products/<str:product_id>/delete/',
                self.admin_view(ProductDeleteView.as_view()),
                name='product_delete'
            ),
        ]
        
        return custom_urls + urls
    
    def index(self, request, extra_context=None):
        """Customize admin index page with Firestore links."""
        extra_context = extra_context or {}
        extra_context['firestore_apps'] = [
            {
                'name': 'Firestore',
                'app_label': 'firestore',
                'models': [
                    {
                        'name': 'Productos',
                        'object_name': 'Product',
                        'admin_url': 'admin:product_list',
                        'add_url': 'admin:product_create',
                    },
                ],
            },
        ]
        return super().index(request, extra_context=extra_context)


# Create custom admin site instance
custom_admin_site = CustomAdminSite(name='admin')

# Copy registered models from default admin
custom_admin_site._registry = admin.site._registry.copy()
