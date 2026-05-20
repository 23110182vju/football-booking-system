from django.contrib import admin
from .models import Pitch, Booking

@admin.register(Pitch)
class PitchAdmin(admin.ModelAdmin):
    list_display = ('name', 'pitch_type', 'price_per_hour', 'owner', 'address')
    list_filter = ('pitch_type',)
    search_fields = ('name', 'address')

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('customer', 'pitch', 'booking_date', 'start_time', 'end_time', 'status')
    list_filter = ('status', 'booking_date')