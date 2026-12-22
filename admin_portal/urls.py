from django.urls import path
from . import views

urlpatterns = [
    path('profile/', views.admin_profile, name='admin_profile'),
    path('dashboard/', views.dashboard, name='admin_dashboard'),
    path('teachers/', views.teacher_management, name='teacher_management'),
    path('students/', views.student_management, name='student_management'),
    path('buses/', views.bus_management, name='bus_management'),
    path('routes/', views.route_management, name='route_management'),
    path('reports/', views.reports, name='reports'),
    path('reports/<int:report_id>/download/', views.download_report, name='download_report'),
    path('import/', views.import_data, name='import_data'),
    path('export/', views.export_data, name='export_data'),
    
    # Teacher management URLs
    path('teachers/<int:teacher_id>/edit/', views.edit_teacher, name='edit_teacher'),
    path('teachers/<int:teacher_id>/delete/', views.delete_teacher, name='delete_teacher'),
    
    # Student management URLs
    path('students/<int:student_id>/edit/', views.edit_student, name='edit_student'),
    path('students/<int:student_id>/delete/', views.delete_student, name='delete_student'),
    
    # Bus management URLs
    path('buses/<int:bus_id>/edit/', views.edit_bus, name='edit_bus'),
    path('buses/<int:bus_id>/delete/', views.delete_bus, name='delete_bus'),
    path('buses/<int:bus_id>/students/', views.get_bus_students, name='get_bus_students'),
    path('buses/<int:bus_id>/assign-teacher/', views.assign_teacher_to_bus, name='assign_teacher_to_bus'),
    path('buses/<int:bus_id>/assign-students/', views.assign_students_to_bus, name='assign_students_to_bus'),
    path('api/bus/<int:bus_id>/location/', views.get_bus_location, name='get_bus_location'),
    
    # Teacher Portal URLs
    path('teacher/dashboard/', views.teacher_dashboard, name='teacher_dashboard'),
    path('teacher/profile/', views.teacher_profile, name='teacher_profile'),
    path('teacher/attendance/', views.manage_attendance, name='manage_attendance'),
    path('teacher/attendance/report/', views.attendance_report, name='attendance_report'),
    
    # Student Portal URLs
    path('student/dashboard/', views.student_dashboard, name='student_dashboard'),
    path('student/profile/', views.student_profile, name='student_profile'),
    path('student/bus-pass/', views.bus_pass, name='student_bus_pass'),
    path('student/attendance/', views.attendance_history, name='attendance_history'),
]