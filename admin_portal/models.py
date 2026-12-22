from django.db import models
from django.contrib.auth.models import User
from django.core.validators import RegexValidator
from django.utils import timezone

class AdminProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    contact = models.CharField(max_length=15, validators=[
        RegexValidator(regex=r'^\+?1?\d{9,15}$', message="Enter a valid phone number")
    ])
    email = models.EmailField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

class Teacher(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    uid = models.CharField(max_length=50, unique=True)
    branch = models.CharField(max_length=100)
    admission_number = models.CharField(max_length=50, unique=True)
    contact = models.CharField(max_length=15, validators=[
        RegexValidator(regex=r'^\+?1?\d{9,15}$', message="Enter a valid phone number")
    ])
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} - {self.uid}"

class Student(models.Model):
    STUDENT_TYPE_CHOICES = [
        ('dayscholar', 'Day Scholar'),
        ('hosteler', 'Hosteler'),
    ]
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    uid = models.CharField(max_length=50, unique=True)
    branch = models.CharField(max_length=100)
    admission_number = models.CharField(max_length=50, unique=True)
    student_type = models.CharField(max_length=20, choices=STUDENT_TYPE_CHOICES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    contact = models.CharField(max_length=15, validators=[
        RegexValidator(regex=r'^\+?1?\d{9,15}$', message="Enter a valid phone number")
    ])
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} - {self.uid}"

class BusPass(models.Model):
    PAYMENT_STATUS_CHOICES = [
        ('paid', 'Paid'),
        ('pending', 'Pending'),
        ('expired', 'Expired'),
    ]

    student = models.OneToOneField(Student, on_delete=models.CASCADE, related_name='bus_pass')
    bus = models.ForeignKey('Bus', on_delete=models.SET_NULL, null=True, related_name='bus_passes')
    boarding_point = models.CharField(max_length=100, null=True, blank=True)
    valid_from = models.DateField()
    valid_until = models.DateField()
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default='pending')
    amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    payment_history = models.JSONField(default=list)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Bus Pass for {self.student.name}"

    @property
    def is_valid(self):
        today = timezone.now().date()
        return self.valid_from <= today <= self.valid_until and self.payment_status == 'paid'

class Bus(models.Model):
    route_name = models.CharField(max_length=100)
    vehicle_number = models.CharField(max_length=20)
    boarding_points = models.TextField()
    driver_name = models.CharField(max_length=100)
    driver_contact = models.CharField(max_length=15, validators=[
        RegexValidator(regex=r'^\+?1?\d{9,15}$', message="Enter a valid phone number")
    ])
    pass_price = models.DecimalField(max_digits=10, decimal_places=2, default=1000)
    assigned_teacher = models.OneToOneField(Teacher, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_bus')
    students = models.ManyToManyField(Student, blank=True, related_name='assigned_bus')
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    last_location_update = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.route_name} - {self.vehicle_number}"

class BusReport(models.Model):
    bus = models.ForeignKey(Bus, on_delete=models.CASCADE)
    report_date = models.DateField()
    departure_time = models.TimeField()
    arrival_time = models.TimeField()
    total_students_onboard = models.IntegerField()
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Report for {self.bus} on {self.report_date}"

class Attendance(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='attendance_records')
    bus = models.ForeignKey(Bus, on_delete=models.CASCADE)
    date = models.DateField()
    is_present = models.BooleanField(default=False)
    marked_by = models.ForeignKey(Teacher, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['student', 'bus', 'date']

    def __str__(self):
        return f"Attendance for {self.student.name} on {self.date}"
