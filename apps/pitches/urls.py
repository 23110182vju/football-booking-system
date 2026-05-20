from django.urls import path
from .views import (
    PitchListView, PitchDetailView, CustomerBookingsView, 
    OwnerDashboardView, UpdateBookingStatusView
)

urlpatterns = [
    path('', PitchListView.as_view(), name='pitch_list'),
    path('pitch/<int:pk>/', PitchDetailView.as_view(), name='pitch_detail'),
    path('my-bookings/', CustomerBookingsView.as_view(), name='customer_bookings'),
    path('dashboard/', OwnerDashboardView.as_view(), name='owner_dashboard'),
    path('booking/<int:booking_id>/<str:action>/', UpdateBookingStatusView.as_view(), name='update_booking'),
]