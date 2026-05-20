from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.views import View
from django.views.generic import ListView, DetailView
from django.contrib.auth.mixins import UserPassesTestMixin
from django.contrib.auth.mixins import LoginRequiredMixin
from .models import Pitch, Booking
from .forms import BookingForm
from decimal import Decimal
from datetime import datetime

# 1. View xem danh sách tất cả sân bóng (Dành cho cả khách vãng lai và thành viên)
class PitchListView(ListView):
    model = Pitch
    template_name = 'pitches/pitch_list.html'
    context_object_name = 'pitches'

# 2. View xem chi tiết sân và xử lý đặt sân
class PitchDetailView(LoginRequiredMixin, View):
    def get(self, request, pk):
        pitch = get_object_or_404(Pitch, pk=pk)
        form = BookingForm()
        # Lấy các lịch đã được duyệt của sân này để hiển thị cho người dùng né khung giờ đó ra
        approved_bookings = pitch.bookings.filter(status='approved').order_by('booking_date', 'start_time')
        
        context = {
            'pitch': pitch,
            'form': form,
            'approved_bookings': approved_bookings
        }
        return render(request, 'pitches/pitch_detail.html', context)

    def post(self, request, pk):
        pitch = get_object_or_404(Pitch, pk=pk)
        form = BookingForm(request.POST)
        
        if form.is_valid():
            booking = form.save(commit=False)
            booking.customer = request.user
            booking.pitch = pitch
            
            # Tính toán tổng tiền dựa trên số giờ thuê
            start_dt = datetime.combine(booking.booking_date, booking.start_time)
            end_dt = datetime.combine(booking.booking_date, booking.end_time)
            duration_hours = Decimal((end_dt - start_dt).total_seconds() / 3600)
            booking.total_price = duration_hours * pitch.price_per_hour
            
            # Kiểm tra trùng lịch trực tiếp trong DB trước khi lưu (Chặn Overbooking tuyệt đối)
            overlapping = Booking.objects.filter(
                pitch=pitch,
                booking_date=booking.booking_date,
                status='approved',
                start_time__lt=booking.end_time,
                end_time__gt=booking.start_time
            )
            
            if overlapping.exists():
                form.add_error(None, "Khung giờ này đã có người đặt và được duyệt trước đó! Vui lòng chọn giờ khác.")
            else:
                booking.save()
                return redirect('customer_bookings')
                
        approved_bookings = pitch.bookings.filter(status='approved').order_by('booking_date', 'start_time')
        return render(request, 'pitches/pitch_detail.html', {'pitch': pitch, 'form': form, 'approved_bookings': approved_bookings})

# 3. View hiển thị danh sách đơn đặt của Khách hàng (Customer)
class CustomerBookingsView(LoginRequiredMixin, ListView):
    model = Booking
    template_name = 'pitches/customer_bookings.html'
    context_object_name = 'bookings'

    def get_queryset(self):
        # Chỉ lấy các đơn hàng do chính User đang đăng nhập đặt
        return Booking.objects.filter(customer=self.request.user).order_by('-created_at')

# 4. View Dashboard dành cho Chủ sân (Owner) để duyệt hoặc hủy đơn đặt
class OwnerDashboardView(LoginRequiredMixin, UserPassesTestMixin, ListView):
    model = Booking
    template_name = 'pitches/owner_dashboard.html'
    context_object_name = 'bookings'

    def test_func(self):
        # Chỉ cho phép user có role 'owner' truy cập
        try:
            return self.request.user.profile.role == 'owner'
        except Exception:
            return False

    def get_queryset(self):
        # Lấy tất cả đơn đặt của các sân thuộc sở hữu của chủ sân này
        return Booking.objects.filter(pitch__owner=self.request.user).order_by('-created_at')

# 5. Xử lý đổi trạng thái đơn hàng nhanh (Duyệt/Hủy)
class UpdateBookingStatusView(LoginRequiredMixin, View):
    def post(self, request, booking_id, action):
        booking = get_object_or_404(Booking, id=booking_id, pitch__owner=request.user)
        if action == 'approve':
            # Trước khi duyệt, kiểm tra xem đã có đơn nào được duyệt trùng khung giờ chưa
            overlapping = Booking.objects.filter(
                pitch=booking.pitch,
                booking_date=booking.booking_date,
                status='approved',
                start_time__lt=booking.end_time,
                end_time__gt=booking.start_time
            ).exclude(id=booking.id)

            if overlapping.exists():
                messages.error(request, 'Không thể duyệt đơn: trùng khung giờ với đơn đã được duyệt trước đó.')
                return redirect('owner_dashboard')

            booking.status = 'approved'
        elif action == 'cancel':
            booking.status = 'canceled'
        booking.save()
        return redirect('owner_dashboard')