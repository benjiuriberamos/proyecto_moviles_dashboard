"""
API URL Configuration

Maps URLs to their corresponding views.
Following REST conventions and Clean Architecture presentation layer patterns.
"""

from django.urls import path
from api.views import HealthCheckView, TestFirestoreView
from api.chat_views import ChatView
from api.payment_views import (
    CreatePaymentView,
    PaymentDetailView,
    RefundPaymentView,
    UserPaymentsView,
)

app_name = 'api'

urlpatterns = [
    # Health check endpoint
    path('health/', HealthCheckView.as_view(), name='health-check'),
    
    # Test Firestore connection
    path('test-firestore/', TestFirestoreView.as_view(), name='test-firestore'),
    
    # Chat endpoint
    path('chat/', ChatView.as_view(), name='chat'),
    
    # Payment endpoints
    path('payments/', CreatePaymentView.as_view(), name='payment-create'),
    path('payments/<str:payment_id>/', PaymentDetailView.as_view(), name='payment-detail'),
    path('payments/<str:payment_id>/refund/', RefundPaymentView.as_view(), name='payment-refund'),
    path('payments/user/<str:user_id>/', UserPaymentsView.as_view(), name='user-payments'),
]
