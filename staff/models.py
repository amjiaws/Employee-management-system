from time import timezone

from django.db import models
from django.contrib.auth.models import User

# Create your models here.
class EmpType(models.Model):
    emp_type = models.CharField(max_length=30)

    def __str__(self):
        return self.emp_type



class UserRole(models.Model):
    ROLE_CHOICES = [
        ('admin','Admin'),
        ('hrstaff','HR Staff'),
        ('employee','Employee'),
    ]
    user = models.OneToOneField(User, on_delete = models.CASCADE)
    role = models.CharField(max_length=20,choices = ROLE_CHOICES)



class Designation(models.Model):
    designation = models.CharField(max_length=30)
    basic_salary = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    allowance   = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    def __str__(self):
        return self.designation

class Department(models.Model):
    dept_name = models.CharField(max_length=30)

    def __str__(self):
        return self.dept_name


from django.db import models
from django.contrib.auth.models import User
from datetime import timedelta

class Employee(models.Model):
    gender_choices = (
        ('male', 'MALE'),
        ('female', 'FEMALE'),
        ('other', 'OTHER'),
    )

    user            = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    name            = models.CharField(max_length=30)
    gender          = models.CharField(max_length=6, choices=gender_choices)
    dob             = models.DateField(null=True, blank=True)
    address         = models.TextField(null=True, blank=True)
    phone           = models.CharField(max_length=12)
    email           = models.EmailField()
    department      = models.ForeignKey('Department', on_delete=models.SET_NULL, null=True)
    designation     = models.ForeignKey('Designation', on_delete=models.SET_NULL, null=True)
    emp_type        = models.ForeignKey('EmpType', on_delete=models.SET_NULL, null=True)
    join_date       = models.DateField()
    relieve_date    = models.DateField(null=True, blank=True)
    photo           = models.ImageField(upload_to="employees/", null=True, blank=True)
    rating          = models.IntegerField(default=0)
    about           = models.TextField(null=True, blank=True)
    credit_leave    = models.IntegerField(default=12)


    def save(self):
        # Convert name to uppercase
        if self.name:
            self.name = self.name.upper()

        # Auto-calculate relieve date (retirement at age 60)
        if self.dob and not self.relieve_date:
            try:
                # Normal case: just add 60 years
                self.relieve_date = self.dob.replace(year=self.dob.year + 60)
            except ValueError:
                # Handles Feb 29 DOB
                self.relieve_date = self.dob + timedelta(days=60 * 365)

        # Save the record normally
        super().save()

    def __str__(self):
        return self.name



class Leave(models.Model):
    LEAVE_TYPES = [
        ("Sick Leave", "Sick Leave"),
        ("Casual Leave", "Casual Leave"),
        ("Paid Leave", "Paid Leave"),
        ("Unpaid Leave", "Unpaid Leave"),
    ]
    STATUS_CHOICES = [
        ("Pending", "Pending"),
        ("Send for approval","Send for approval"),
        ("Approved", "Approved"),
        ("Rejected", "Rejected"),
    ]

    employee = models.ForeignKey(Employee, on_delete=models.CASCADE)
    leave_type = models.CharField(max_length=50, choices=LEAVE_TYPES)
    from_date = models.DateField()
    to_date = models.DateField()
    reason = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="Pending")
    applied_on = models.DateField(null=True, blank=True)

    def __str__(self):
        return f"{self.employee.name} - {self.leave_type}"

    @property
    def total_days(self):
        return (self.to_date - self.from_date).days + 1


class Salary(models.Model):
    employee    = models.ForeignKey(Employee, on_delete=models.CASCADE)
    designation = models.ForeignKey(Designation, on_delete = models.SET_NULL, null=True)
    deduction   = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total       = models.DecimalField(max_digits=10, decimal_places=2)
    salary_status = models.CharField(max_length=20, default="Pending")
    month       = models.CharField(max_length=20)
    year        = models.IntegerField()
    given_date = models.DateField(null=True, blank=True)

    def __str__(self):
        return f"{self.employee.name} - {self.month} {self.year}"

# staff/models.py
from django.db import models
from django.utils import timezone

class Attendance(models.Model):
    employee = models.ForeignKey(
        "Employee",
        on_delete=models.CASCADE,
        related_name="attendances"
    )
    date = models.DateField(default=timezone.localdate)
    check_in = models.DateTimeField(null=True, blank=True)
    check_out = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ("employee", "date")
        ordering = ["-date"]

    def __str__(self):
        return f"{self.employee} - {self.date}"


class RelievedEmployee(models.Model):

    name            = models.CharField(max_length=30)
    user            = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    gender          = models.CharField(max_length=6)
    dob             = models.DateField(null=True, blank=True)
    address         = models.TextField(null=True, blank=True)
    phone           = models.CharField(max_length=12)
    email           = models.EmailField()
    department      = models.ForeignKey('Department', on_delete=models.SET_NULL, null=True)
    designation     = models.ForeignKey('Designation', on_delete=models.SET_NULL, null=True)
    emp_type        = models.ForeignKey('EmpType', on_delete=models.SET_NULL, null=True)
    join_date       = models.DateField()
    relieve_date    = models.DateField()
    rating          = models.IntegerField(default=0)
    about           = models.TextField(null=True, blank=True)
    credit_leave    = models.IntegerField(default=0)
    relieved_on     = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} (Relieved)"
