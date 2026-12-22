from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from admin_portal.models import AdminProfile, Teacher, Student
import random
import string

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            if hasattr(user, 'adminprofile'):
                return redirect('admin_dashboard')
            elif hasattr(user, 'teacher'):
                return redirect('teacher_dashboard')
            elif hasattr(user, 'student'):
                return redirect('student_dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    
    return render(request, 'authentication/login.html')

def generate_credentials(name):
    # Generate username from name (first letter of first name + last name)
    name_parts = name.lower().split()
    if len(name_parts) > 1:
        username = name_parts[0][0] + name_parts[-1]
    else:
        username = name_parts[0]
    
    # Add random numbers to make username unique
    username += ''.join(random.choices(string.digits, k=4))
    
    # Generate random password
    password = ''.join(random.choices(string.ascii_letters + string.digits, k=8))
    
    return username, password

@login_required
def change_password(request):
    if request.method == 'POST':
        user = request.user
        old_password = request.POST.get('old_password')
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')
        
        if not user.check_password(old_password):
            messages.error(request, 'Current password is incorrect.')
        elif new_password != confirm_password:
            messages.error(request, 'New passwords do not match.')
        else:
            user.set_password(new_password)
            user.save()
            messages.success(request, 'Password changed successfully.')
            return redirect('login')
    
    return render(request, 'authentication/change_password.html')
