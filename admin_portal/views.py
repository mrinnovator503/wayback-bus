from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.contrib.auth.models import User
from .models import AdminProfile, Teacher, Student, Bus, BusReport, Attendance, BusPass
from authentication.views import generate_credentials
from django.http import JsonResponse, HttpResponse
import folium
import pandas as pd
from datetime import datetime
import json
from django.utils import timezone
from datetime import date, timedelta

def is_admin(user):
    return hasattr(user, 'adminprofile') if user.is_authenticated else False

def is_teacher(user):
    return hasattr(user, 'teacher') if user.is_authenticated else False

def is_student(user):
    return hasattr(user, 'student') if user.is_authenticated else False

@login_required
@user_passes_test(is_admin, login_url='login')
def admin_profile(request):
    profile = request.user.adminprofile
    if request.method == 'POST':
        profile.name = request.POST.get('name')
        profile.contact = request.POST.get('contact')
        profile.email = request.POST.get('email')
        profile.save()
        messages.success(request, 'Profile updated successfully.')
    return render(request, 'admin_portal/profile.html', {'profile': profile})

@login_required
@user_passes_test(is_admin, login_url='login')
def dashboard(request):
    context = {
        'total_teachers': Teacher.objects.count(),
        'total_students': Student.objects.count(),
        'total_buses': Bus.objects.count(),
        'active_students': Student.objects.filter(status='active').count(),
        'recent_reports': BusReport.objects.order_by('-created_at')[:5],
    }
    return render(request, 'admin_portal/dashboard.html', context)

@login_required
@user_passes_test(is_admin, login_url='login')
def teacher_management(request):
    if request.method == 'POST':
        try:
            name = request.POST.get('name')
            uid = request.POST.get('uid')
            branch = request.POST.get('branch')
            admission_number = request.POST.get('admission_number')
            contact = request.POST.get('contact')
            
            # Check if UID already exists
            if Teacher.objects.filter(uid=uid).exists():
                messages.error(request, 'A teacher with this UID already exists.')
                return redirect('teacher_management')
            
            # Check if admission number already exists
            if Teacher.objects.filter(admission_number=admission_number).exists():
                messages.error(request, 'A teacher with this admission number already exists.')
                return redirect('teacher_management')
            
            username, password = generate_credentials(name)
            user = User.objects.create_user(username=username, password=password)
            
            Teacher.objects.create(
                user=user,
                name=name,
                uid=uid,
                branch=branch,
                admission_number=admission_number,
                contact=contact
            )
            
            messages.success(request, f'Teacher created successfully. Username: {username}, Password: {password}')
            return redirect('teacher_management')
        except Exception as e:
            messages.error(request, f'Error creating teacher: {str(e)}')
            return redirect('teacher_management')
    
    teachers = Teacher.objects.all()
    return render(request, 'admin_portal/teacher_management.html', {'teachers': teachers})

@login_required
@user_passes_test(is_admin, login_url='login')
def student_management(request):
    if request.method == 'POST':
        try:
            name = request.POST.get('name')
            uid = request.POST.get('uid')
            branch = request.POST.get('branch')
            admission_number = request.POST.get('admission_number')
            student_type = request.POST.get('student_type')
            status = request.POST.get('status')
            contact = request.POST.get('contact')
            
            # Check if UID already exists
            if Student.objects.filter(uid=uid).exists():
                messages.error(request, 'A student with this UID already exists.')
                return redirect('student_management')
            
            # Check if admission number already exists
            if Student.objects.filter(admission_number=admission_number).exists():
                messages.error(request, 'A student with this admission number already exists.')
                return redirect('student_management')
            
            username, password = generate_credentials(name)
            user = User.objects.create_user(username=username, password=password)
            
            Student.objects.create(
                user=user,
                name=name,
                uid=uid,
                branch=branch,
                admission_number=admission_number,
                student_type=student_type,
                status=status,
                contact=contact
            )
            
            messages.success(request, f'Student created successfully. Username: {username}, Password: {password}')
            return redirect('student_management')
        except Exception as e:
            messages.error(request, f'Error creating student: {str(e)}')
            return redirect('student_management')
    
    students = Student.objects.all()
    return render(request, 'admin_portal/student_management.html', {'students': students})

@login_required
@user_passes_test(is_admin, login_url='login')
def bus_management(request):
    if request.method == 'POST':
        route_name = request.POST.get('route_name')
        vehicle_number = request.POST.get('vehicle_number')
        boarding_points = request.POST.get('boarding_points')
        driver_name = request.POST.get('driver_name')
        driver_contact = request.POST.get('driver_contact')
        
        Bus.objects.create(
            route_name=route_name,
            vehicle_number=vehicle_number,
            boarding_points=boarding_points,
            driver_name=driver_name,
            driver_contact=driver_contact
        )
        messages.success(request, 'Bus added successfully.')
        return redirect('bus_management')
    
    buses = Bus.objects.all()
    teachers = Teacher.objects.all()
    students = Student.objects.all()
    return render(request, 'admin_portal/bus_management.html', {
        'buses': buses,
        'teachers': teachers,
        'students': students
    })

@login_required
@user_passes_test(is_admin, login_url='login')
def edit_bus(request, bus_id):
    bus = get_object_or_404(Bus, id=bus_id)
    if request.method == 'POST':
        bus.route_name = request.POST.get('route_name')
        bus.vehicle_number = request.POST.get('vehicle_number')
        bus.boarding_points = request.POST.get('boarding_points')
        bus.driver_name = request.POST.get('driver_name')
        bus.driver_contact = request.POST.get('driver_contact')
        bus.save()
        messages.success(request, 'Bus updated successfully.')
        return JsonResponse({'status': 'success'})
    
    return JsonResponse({
        'id': bus.id,
        'route_name': bus.route_name,
        'vehicle_number': bus.vehicle_number,
        'boarding_points': bus.boarding_points,
        'driver_name': bus.driver_name,
        'driver_contact': bus.driver_contact
    })

@login_required
@user_passes_test(is_admin, login_url='login')
def delete_bus(request, bus_id):
    if request.method == 'POST':
        bus = get_object_or_404(Bus, id=bus_id)
        bus.delete()
        messages.success(request, 'Bus deleted successfully.')
        return JsonResponse({'status': 'success'})
    return JsonResponse({'status': 'error'}, status=400)

@login_required
@user_passes_test(is_admin, login_url='login')
def get_bus_students(request, bus_id):
    bus = get_object_or_404(Bus, id=bus_id)
    return JsonResponse({
        'student_ids': list(bus.students.values_list('id', flat=True))
    })

@login_required
@user_passes_test(is_admin, login_url='login')
def assign_teacher_to_bus(request, bus_id):
    if request.method == 'POST':
        bus = get_object_or_404(Bus, id=bus_id)
        teacher_id = request.POST.get('teacher_id')
        teacher = get_object_or_404(Teacher, id=teacher_id)
        bus.assigned_teacher = teacher
        bus.save()
        return JsonResponse({'status': 'success'})
    return JsonResponse({'status': 'error'}, status=400)

@login_required
@user_passes_test(is_admin, login_url='login')
def assign_students_to_bus(request, bus_id):
    if request.method == 'POST':
        bus = get_object_or_404(Bus, id=bus_id)
        student_ids = request.POST.getlist('student_ids[]')
        students = Student.objects.filter(id__in=student_ids)
        bus.students.set(students)
        return JsonResponse({'status': 'success'})
    return JsonResponse({'status': 'error'}, status=400)

@login_required
@user_passes_test(is_admin, login_url='login')
def route_management(request):
    buses = Bus.objects.all()
    m = folium.Map(location=[20.5937, 78.9629], zoom_start=5)
    
    for bus in buses:
        if bus.latitude and bus.longitude:
            folium.Marker(
                [bus.latitude, bus.longitude],
                popup=f"Bus: {bus.route_name}<br>Vehicle: {bus.vehicle_number}<br>Last Update: {bus.last_location_update}"
            ).add_to(m)
    
    return render(request, 'admin_portal/route_management.html', {
        'buses': buses,
        'map': m._repr_html_()
    })

@login_required
@user_passes_test(is_admin, login_url='login')
def reports(request):
    reports = BusReport.objects.all().order_by('-report_date', '-created_at')
    buses = Bus.objects.all()
    return render(request, 'admin_portal/reports.html', {
        'reports': reports,
        'buses': buses
    })

@login_required
@user_passes_test(is_admin, login_url='login')
def download_report(request, report_id):
    report = get_object_or_404(BusReport, id=report_id)
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="report_{report.bus.route_name}_{report.report_date}.csv"'
    
    writer = pd.DataFrame([{
        'Bus Route': report.bus.route_name,
        'Vehicle Number': report.bus.vehicle_number,
        'Report Date': report.report_date,
        'Departure Time': report.departure_time,
        'Arrival Time': report.arrival_time,
        'Total Students': report.total_students_onboard,
        'Notes': report.notes
    }]).to_csv(index=False)
    
    response.write(writer)
    return response

@login_required
@user_passes_test(is_admin, login_url='login')
def import_data(request):
    if request.method == 'POST' and request.FILES.get('file'):
        file = request.FILES['file']
        data_type = request.POST.get('data_type')
        
        try:
            df = pd.read_excel(file)
            
            if data_type == 'teachers':
                for _, row in df.iterrows():
                    username, password = generate_credentials(row['name'])
                    user = User.objects.create_user(username=username, password=password)
                    Teacher.objects.create(
                        user=user,
                        name=row['name'],
                        uid=row['uid'],
                        branch=row['branch'],
                        admission_number=row['admission_number'],
                        contact=row['contact']
                    )
            
            elif data_type == 'students':
                for _, row in df.iterrows():
                    username, password = generate_credentials(row['name'])
                    user = User.objects.create_user(username=username, password=password)
                    Student.objects.create(
                        user=user,
                        name=row['name'],
                        uid=row['uid'],
                        branch=row['branch'],
                        admission_number=row['admission_number'],
                        student_type=row['student_type'],
                        status=row['status'],
                        contact=row['contact']
                    )
            
            messages.success(request, 'Data imported successfully.')
        except Exception as e:
            messages.error(request, f'Error importing data: {str(e)}')
        
        return redirect('import_data')
    
    return render(request, 'admin_portal/import_data.html')

@login_required
@user_passes_test(is_admin, login_url='login')
def export_data(request):
    data_type = request.GET.get('data_type')
    
    if data_type == 'teachers':
        data = Teacher.objects.all().values('name', 'uid', 'branch', 'admission_number', 'contact')
        filename = 'teachers_export.xlsx'
    elif data_type == 'students':
        data = Student.objects.all().values('name', 'uid', 'branch', 'admission_number', 'student_type', 'status', 'contact')
        filename = 'students_export.xlsx'
    else:
        messages.error(request, 'Invalid data type selected.')
        return redirect('export_data')
    
    df = pd.DataFrame(data)
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    df.to_excel(response, index=False)
    
    return response

@login_required
@user_passes_test(is_admin, login_url='login')
def edit_teacher(request, teacher_id):
    teacher = get_object_or_404(Teacher, id=teacher_id)
    if request.method == 'POST':
        try:
            # Check if UID is being changed and if it's already taken
            new_uid = request.POST.get('uid')
            if new_uid != teacher.uid and Teacher.objects.filter(uid=new_uid).exists():
                return JsonResponse({'status': 'error', 'message': 'A teacher with this UID already exists.'})
            
            # Check if admission number is being changed and if it's already taken
            new_admission = request.POST.get('admission_number')
            if new_admission != teacher.admission_number and Teacher.objects.filter(admission_number=new_admission).exists():
                return JsonResponse({'status': 'error', 'message': 'A teacher with this admission number already exists.'})
            
            teacher.name = request.POST.get('name')
            teacher.uid = new_uid
            teacher.branch = request.POST.get('branch')
            teacher.admission_number = new_admission
            teacher.contact = request.POST.get('contact')
            
            # Update username if provided
            new_username = request.POST.get('username')
            if new_username and new_username != teacher.user.username:
                if User.objects.filter(username=new_username).exclude(id=teacher.user.id).exists():
                    return JsonResponse({'status': 'error', 'message': 'This username is already taken.'})
                teacher.user.username = new_username
                teacher.user.save()
            
            # Update password if provided
            new_password = request.POST.get('new_password')
            if new_password:
                teacher.user.set_password(new_password)
                teacher.user.save()
            
            teacher.save()
            return JsonResponse({'status': 'success', 'message': 'Teacher updated successfully.'})
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)})
    
    return JsonResponse({
        'id': teacher.id,
        'name': teacher.name,
        'uid': teacher.uid,
        'branch': teacher.branch,
        'admission_number': teacher.admission_number,
        'contact': teacher.contact,
        'username': teacher.user.username
    })

@login_required
@user_passes_test(is_admin, login_url='login')
def delete_teacher(request, teacher_id):
    if request.method == 'POST':
        teacher = get_object_or_404(Teacher, id=teacher_id)
        user = teacher.user
        teacher.delete()
        user.delete()
        messages.success(request, 'Teacher deleted successfully.')
        return JsonResponse({'status': 'success'})
    return JsonResponse({'status': 'error'}, status=400)

@login_required
@user_passes_test(is_admin, login_url='login')
def edit_student(request, student_id):
    student = get_object_or_404(Student, id=student_id)
    if request.method == 'POST':
        try:
            # Check if UID is being changed and if it's already taken
            new_uid = request.POST.get('uid')
            if new_uid != student.uid and Student.objects.filter(uid=new_uid).exists():
                return JsonResponse({'status': 'error', 'message': 'A student with this UID already exists.'})
            
            # Check if admission number is being changed and if it's already taken
            new_admission = request.POST.get('admission_number')
            if new_admission != student.admission_number and Student.objects.filter(admission_number=new_admission).exists():
                return JsonResponse({'status': 'error', 'message': 'A student with this admission number already exists.'})
            
            student.name = request.POST.get('name')
            student.uid = new_uid
            student.branch = request.POST.get('branch')
            student.admission_number = new_admission
            student.student_type = request.POST.get('student_type')
            student.status = request.POST.get('status')
            student.contact = request.POST.get('contact')
            
            # Update username if provided
            new_username = request.POST.get('username')
            if new_username and new_username != student.user.username:
                if User.objects.filter(username=new_username).exclude(id=student.user.id).exists():
                    return JsonResponse({'status': 'error', 'message': 'This username is already taken.'})
                student.user.username = new_username
                student.user.save()
            
            # Update password if provided
            new_password = request.POST.get('new_password')
            if new_password:
                student.user.set_password(new_password)
                student.user.save()
            
            student.save()
            return JsonResponse({'status': 'success', 'message': 'Student updated successfully.'})
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)})
    
    return JsonResponse({
        'id': student.id,
        'name': student.name,
        'uid': student.uid,
        'branch': student.branch,
        'admission_number': student.admission_number,
        'student_type': student.student_type,
        'status': student.status,
        'contact': student.contact,
        'username': student.user.username
    })

@login_required
@user_passes_test(is_admin, login_url='login')
def delete_student(request, student_id):
    if request.method == 'POST':
        student = get_object_or_404(Student, id=student_id)
        user = student.user
        student.delete()
        user.delete()
        messages.success(request, 'Student deleted successfully.')
        return JsonResponse({'status': 'success'})
    return JsonResponse({'status': 'error'}, status=400)

@login_required
@user_passes_test(is_teacher, login_url='login')
def teacher_dashboard(request):
    teacher = request.user.teacher
    assigned_bus = Bus.objects.filter(assigned_teacher=teacher).first()
    
    if not assigned_bus:
        messages.warning(request, 'You are not assigned to any bus yet.')
        return render(request, 'teacher_portal/dashboard.html', {'assigned_bus': None})
    
    context = {
        'assigned_bus': assigned_bus,
        'total_students': assigned_bus.students.count(),
        'active_students': assigned_bus.students.filter(status='active').count(),
        'recent_attendance': Attendance.objects.filter(
            bus=assigned_bus,
            marked_by=teacher
        ).order_by('-date')[:5]
    }
    return render(request, 'teacher_portal/dashboard.html', context)

@login_required
@user_passes_test(is_teacher, login_url='login')
def teacher_profile(request):
    teacher = request.user.teacher
    if request.method == 'POST':
        teacher.name = request.POST.get('name')
        teacher.contact = request.POST.get('contact')
        teacher.save()
        messages.success(request, 'Profile updated successfully.')
    return render(request, 'teacher_portal/profile.html', {'teacher': teacher})

@login_required
@user_passes_test(is_teacher, login_url='login')
def manage_attendance(request):
    teacher = request.user.teacher
    assigned_bus = Bus.objects.filter(assigned_teacher=teacher).first()
    
    if not assigned_bus:
        messages.warning(request, 'You are not assigned to any bus yet.')
        return render(request, 'teacher_portal/manage_attendance.html', {'assigned_bus': None})
    
    if request.method == 'POST':
        date = request.POST.get('date')
        student_ids = request.POST.getlist('students[]')
        
        # Mark all students as absent first
        Attendance.objects.filter(bus=assigned_bus, date=date).delete()
        
        # Create attendance records for present students
        for student_id in student_ids:
            student = Student.objects.get(id=student_id)
            Attendance.objects.create(
                student=student,
                bus=assigned_bus,
                date=date,
                is_present=True,
                marked_by=teacher
            )
        
        messages.success(request, 'Attendance marked successfully.')
        return JsonResponse({'status': 'success'})
    
    context = {
        'assigned_bus': assigned_bus,
        'students': assigned_bus.students.all().order_by('name')
    }
    return render(request, 'teacher_portal/manage_attendance.html', context)

@login_required
@user_passes_test(is_teacher, login_url='login')
def attendance_report(request):
    teacher = request.user.teacher
    assigned_bus = Bus.objects.filter(assigned_teacher=teacher).first()
    
    if not assigned_bus:
        messages.warning(request, 'You are not assigned to any bus yet.')
        return render(request, 'teacher_portal/attendance_report.html', {'assigned_bus': None})
    
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    
    attendance_records = Attendance.objects.filter(bus=assigned_bus)
    if start_date:
        attendance_records = attendance_records.filter(date__gte=start_date)
    if end_date:
        attendance_records = attendance_records.filter(date__lte=end_date)
    
    attendance_records = attendance_records.order_by('-date')
    
    if request.GET.get('download') == 'true':
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="attendance_report_{start_date}_{end_date}.csv"'
        
        writer = pd.DataFrame([{
            'Date': record.date,
            'Student Name': record.student.name,
            'Student UID': record.student.uid,
            'Present': record.is_present,
            'Marked By': record.marked_by.name
        } for record in attendance_records]).to_csv(index=False)
        
        response.write(writer)
        return response
    
    context = {
        'assigned_bus': assigned_bus,
        'attendance_records': attendance_records,
        'start_date': start_date,
        'end_date': end_date
    }
    return render(request, 'teacher_portal/attendance_report.html', context)

@login_required
@user_passes_test(is_student, login_url='login')
def student_dashboard(request):
    student = request.user.student
    assigned_bus = Bus.objects.filter(students=student).first()
    
    if not assigned_bus:
        messages.warning(request, 'You are not assigned to any bus yet.')
        return render(request, 'student_portal/dashboard.html', {'assigned_bus': None})
    
    context = {
        'assigned_bus': assigned_bus,
        'bus_pass': getattr(student, 'bus_pass', None),
        'recent_attendance': Attendance.objects.filter(
            student=student,
            bus=assigned_bus
        ).order_by('-date')[:5]
    }
    return render(request, 'student_portal/dashboard.html', context)

@login_required
@user_passes_test(is_student, login_url='login')
def student_profile(request):
    student = request.user.student
    if request.method == 'POST':
        student.name = request.POST.get('name')
        student.contact = request.POST.get('contact')
        student.save()
        messages.success(request, 'Profile updated successfully.')
    return render(request, 'student_portal/profile.html', {'student': student})

@login_required
@user_passes_test(is_student, login_url='login')
def bus_pass(request):
    student = request.user.student
    bus_pass = getattr(student, 'bus_pass', None)
    upi_id = 'psadithyan314@okaxis'  # Define UPI ID at the start of the function
    
    if request.method == 'POST':
        if request.POST.get('action') == 'get_pass':
            bus_id = request.POST.get('bus_route')
            boarding_point = request.POST.get('boarding_point')
            bus = get_object_or_404(Bus, id=bus_id)
            
            if not bus_pass:
                bus_pass = BusPass(student=student)
            
            bus_pass.bus = bus
            bus_pass.boarding_point = boarding_point
            bus_pass.valid_from = timezone.now().date()
            bus_pass.valid_until = bus_pass.valid_from + timedelta(days=180)
            bus_pass.payment_status = 'pending'
            bus_pass.amount = bus.pass_price
            bus_pass.save()
            
            messages.success(request, 'Bus pass created successfully. Please complete the payment.')
            return redirect('student_bus_pass')
            
        elif request.POST.get('action') == 'renew':
            if not bus_pass:
                bus_pass = BusPass(student=student)
            
            # Set validity for 6 months from today or from the last expiry date
            start_date = max(timezone.now().date(), bus_pass.valid_until + timedelta(days=1) if bus_pass.valid_until else timezone.now().date())
            bus_pass.valid_from = start_date
            bus_pass.valid_until = start_date + timedelta(days=180)
            bus_pass.payment_status = 'pending'
            bus_pass.save()
            
            messages.success(request, 'Bus pass renewal initiated. Please complete the payment.')
            return redirect('student_bus_pass')
    
    # Get all available buses
    available_buses = Bus.objects.all()
    
    # Generate QR code for payment if bus pass exists and payment is pending
    qr_code = None
    try:
        if bus_pass and bus_pass.payment_status == 'pending':
            try:
                import qrcode
                import base64
                from io import BytesIO
                
                # Create QR code
                qr = qrcode.QRCode(version=1, box_size=10, border=5)
                # Create UPI payment link with proper encoding
                payment_note = f"Bus Pass for {student.name}"
                upi_link = f"upi://pay?pa={upi_id}&pn=Bus%20Pass%20Payment&am={bus_pass.amount}&cu=INR&tn={payment_note.replace(' ', '%20')}"
                qr.add_data(upi_link)
                qr.make(fit=True)
                qr_image = qr.make_image(fill_color="black", back_color="white")
                
                # Convert to base64
                buffered = BytesIO()
                qr_image.save(buffered, format="PNG")
                qr_code = base64.b64encode(buffered.getvalue()).decode()
            except ImportError:
                messages.warning(request, f'QR code generation is temporarily unavailable. Please use the UPI ID: {upi_id}')
            except Exception as e:
                messages.error(request, f'Error generating QR code: {str(e)}')
    except Exception as e:
        messages.error(request, f'Error: {str(e)}')
    
    context = {
        'bus_pass': bus_pass,
        'available_buses': available_buses,
        'can_renew': not bus_pass or bus_pass.valid_until <= (timezone.now().date() + timedelta(days=30)),
        'qr_code': qr_code,
        'payment_history': bus_pass.payment_history if bus_pass else [],
        'upi_id': upi_id
    }
    return render(request, 'student_portal/bus_pass.html', context)

@login_required
@user_passes_test(is_student, login_url='login')
def attendance_history(request):
    student = request.user.student
    assigned_bus = Bus.objects.filter(students=student).first()
    
    if not assigned_bus:
        messages.warning(request, 'You are not assigned to any bus yet.')
        return render(request, 'student_portal/attendance_history.html', {'assigned_bus': None})
    
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    
    attendance_records = Attendance.objects.filter(student=student, bus=assigned_bus)
    if start_date:
        attendance_records = attendance_records.filter(date__gte=start_date)
    if end_date:
        attendance_records = attendance_records.filter(date__lte=end_date)
    
    attendance_records = attendance_records.order_by('-date')
    
    if request.GET.get('download') == 'true':
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="attendance_history_{start_date}_{end_date}.csv"'
        
        writer = pd.DataFrame([{
            'Date': record.date,
            'Present': record.is_present,
            'Marked By': record.marked_by.name if record.marked_by else 'System'
        } for record in attendance_records]).to_csv(index=False)
        
        response.write(writer)
        return response
    
    context = {
        'assigned_bus': assigned_bus,
        'attendance_records': attendance_records,
        'start_date': start_date,
        'end_date': end_date
    }
    return render(request, 'student_portal/attendance_history.html', context)

@login_required
def get_bus_location(request, bus_id):
    bus = get_object_or_404(Bus, id=bus_id)
    
    # Check if user has permission to view this bus's location
    if not (
        hasattr(request.user, 'adminprofile') or
        (hasattr(request.user, 'teacher') and bus.assigned_teacher == request.user.teacher) or
        (hasattr(request.user, 'student') and request.user.student in bus.students.all())
    ):
        return JsonResponse({'error': 'Permission denied'}, status=403)
    
    return JsonResponse({
        'latitude': bus.latitude,
        'longitude': bus.longitude,
        'last_update': bus.last_location_update.isoformat() if bus.last_location_update else None
    })
