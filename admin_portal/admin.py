from django.contrib import admin
from .models import AdminProfile, Teacher, Student, Bus, BusReport

@admin.register(AdminProfile)
class AdminProfileAdmin(admin.ModelAdmin):
    list_display = ('name', 'user', 'contact', 'email')
    search_fields = ('name', 'user__username', 'email')

@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = ('name', 'uid', 'branch', 'admission_number', 'contact')
    search_fields = ('name', 'uid', 'branch', 'admission_number')

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('name', 'uid', 'branch', 'admission_number', 'student_type', 'status')
    list_filter = ('student_type', 'status', 'branch')
    search_fields = ('name', 'uid', 'branch', 'admission_number')

@admin.register(Bus)
class BusAdmin(admin.ModelAdmin):
    list_display = ('route_name', 'vehicle_number', 'driver_name', 'assigned_teacher')
    search_fields = ('route_name', 'vehicle_number', 'driver_name')
    filter_horizontal = ('students',)

@admin.register(BusReport)
class BusReportAdmin(admin.ModelAdmin):
    list_display = ('bus', 'report_date', 'departure_time', 'arrival_time', 'total_students_onboard')
    list_filter = ('report_date', 'bus')
    search_fields = ('bus__route_name', 'bus__vehicle_number')
