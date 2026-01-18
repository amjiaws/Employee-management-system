from django.shortcuts import render,redirect, get_object_or_404
from django.views import View
from django.contrib import messages
from .models import Employee,Attendance,Salary,EmpType,Leave,Department
from .models import Employee,Attendance,Salary,EmpType,Leave,Department
from .forms import EmployeeCreateForm,SalaryForm,LeaveForm,SignupForm,LoginForm
from decimal import Decimal
from django.db.models import Sum

from datetime import date

# Create your views here.


class HomeView(View):
    def get(self,request):
        return render(request,'home.html')

from django.views import View
from django.shortcuts import render
from django.core.paginator import Paginator
from .models import Employee

class EmployeeList(View):
    def get(self, request):
        employees = Employee.objects.all().order_by("-id")

        paginator = Paginator(employees, 10)  # 10 per page
        page_number = request.GET.get("page")
        emplist = paginator.get_page(page_number)

        return render(request, "emplist.html", {"emplist": emplist})


class Employeeadd(View):
    def get(self,request):
        form = EmployeeCreateForm()
        return render(request,'empadd.html',{'form':form})
    def post(self,request):
        form = EmployeeCreateForm(request.POST,request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Employee created with login access!")
            return redirect('emplist')
        return render(request,'empadd.html',{'form':form})

class EmpDetail(View):
    def get(self, request, pk):
        e = Employee.objects.get(id=pk)
        return render(request,'detail.html',{'data':e})

from django.views import View
from .models import Employee, RelievedEmployee

class EmpRelieved(View):
    def get(self, request, pk):
        employee = Employee.objects.get(id=pk)

        #  Copy data to RelievedEmployee table
        RelievedEmployee.objects.create(
            name=employee.name,
            user=employee.user,
            gender=employee.gender,
            dob=employee.dob,
            address=employee.address,
            phone=employee.phone,
            email=employee.email,
            department=employee.department,
            designation=employee.designation,
            emp_type=employee.emp_type,
            join_date=employee.join_date,
            relieve_date=timezone.now().date(),
            rating=employee.rating,
            about=employee.about,
            credit_leave=employee.credit_leave,
        )

        # Deactivate user login (important)
        if employee.user:
            employee.user.is_active = False
            employee.user.save()

        # Delete employee from Employee table
        employee.delete()

        messages.success(request, "Employee relieved and moved to relieved employees list.")

        return redirect('emplist')

# views.py
from django.utils import timezone
from django.views import View
from django.shortcuts import render, redirect
from .models import Attendance


class AttendanceAdd(View):

    def get(self, request):
        employee = request.user.employee
        today = timezone.localdate()

        attendance, created = Attendance.objects.get_or_create(
            employee=employee,
            date=today
        )

        attendance_list = Attendance.objects.filter(
            employee=employee
        ).order_by("-date")

        return render(
            request,
            "addattendance.html",
            {
                "attendance": attendance,
                "attendance_list": attendance_list
            }
        )

    def post(self, request):
        employee = request.user.employee
        today = timezone.localdate()
        now = timezone.localtime()

        attendance, created = Attendance.objects.get_or_create(
            employee=employee,
            date=today
        )

        if "check_in" in request.POST and not attendance.check_in:
            attendance.check_in = now

        elif (
            "check_out" in request.POST
            and attendance.check_in
            and not attendance.check_out
        ):
            attendance.check_out = now

        attendance.save()

        # 🔥 CRITICAL FIX
        return redirect("addattendance")

from django.shortcuts import render, redirect, get_object_or_404
from django.views import View
from django.utils import timezone
from decimal import Decimal
from .forms import SalaryForm


class SalaryAdd(View):
    def get(self, request):
        form = SalaryForm()
        return render(request, "salaryadd.html", {"form": form})

    def post(self, request):
        form = SalaryForm(request.POST)

        # Button: Calculate
        if "calculate" in request.POST and form.is_valid():
            emp = form.cleaned_data['employee']
            deduction = form.cleaned_data.get("deduction") or Decimal("0")

            designation = emp.designation
            basic = Decimal(designation.basic_salary or 0)
            allowance = Decimal(designation.allowance or 0)
            total = basic + allowance - deduction

            return render(request, "salaryadd.html", {
                "form": form,
                "preview": {
                    "employee": emp,
                    "basic": basic,
                    "allowance": allowance,
                    "deduction": deduction,
                    "total": total
                }
            })

        # Button: Submit
        if form.is_valid():
            obj = form.save(commit=False)
            emp = obj.employee
            obj.designation = emp.designation

            basic = Decimal(emp.designation.basic_salary or 0)
            allowance = Decimal(emp.designation.allowance or 0)
            deduction = Decimal(obj.deduction or 0)

            obj.total = basic + allowance - deduction
            obj.save()
            return redirect("salarylist")

        return render(request, "salaryadd.html", {"form": form})


class SalaryList(View):
    def get(self, request):
        salaries = Salary.objects.all().order_by("-year", "-month")
        return render(request, "salarylist.html", {"list": salaries})


class SalaryMarkComplete(View):
    def post(self, request, pk):
        salary = get_object_or_404(Salary, id=pk)
        salary.salary_status ="Paid"
        salary.given_date = timezone.now().date()
        salary.save()
        return redirect("salarylist")

import datetime
from django.views import View
from django.shortcuts import render, redirect, get_object_or_404
from django.core.paginator import Paginator
from django.utils import timezone
from .models import Attendance, Employee


class AttendanceReport(View):

    def get(self, request):
        qs = Attendance.objects.select_related("employee")

        # filters
        emp_id = request.GET.get("employee")
        month = request.GET.get("month")
        year = request.GET.get("year")

        if emp_id:
            qs = qs.filter(employee_id=emp_id)

        if month:
            qs = qs.filter(date__month=month)

        if year:
            qs = qs.filter(date__year=year)

        attendance_list = Paginator(
            qs.order_by("-date"), 10
        ).get_page(request.GET.get("page"))

        current_year = datetime.date.today().year

        return render(request, "attendance_report.html", {
            "attendance_list": attendance_list,
            "employees": Employee.objects.all(),
            "months": range(1, 13),
            "years": range(current_year - 5, current_year + 1),
            "selected_employee": emp_id,
            "selected_month": month,
            "selected_year": year,
        })


class AttendanceEdit(View):

    def get(self, request, pk):
        return render(
            request,
            "editattendance.html",
            {"attendance": get_object_or_404(Attendance, pk=pk)}
        )

    def post(self, request, pk):
        attendance = get_object_or_404(Attendance, pk=pk)

        for field in ("check_in", "check_out"):
            value = request.POST.get(field)
            if value:
                time_obj = datetime.datetime.strptime(value, "%H:%M").time()
                setattr(
                    attendance,
                    field,
                    timezone.make_aware(
                        datetime.datetime.combine(attendance.date, time_obj)
                    )
                )

        attendance.save()
        return redirect("attendance_report")

from django.views import View
from django.shortcuts import redirect, get_object_or_404
from .models import Attendance

class AttendanceDelete(View):

    def post(self, request, pk):
        attendance = get_object_or_404(Attendance, pk=pk)
        attendance.delete()
        return redirect("attendance_report")

from django.views import View
from django.shortcuts import render, redirect
from django.contrib import messages
from django.utils import timezone
from .models import Leave
from .forms import LeaveForm


class ApplyLeaveView(View):

    def get(self, request):
        employee = request.user.employee
        lists = Leave.objects.filter(employee=employee).order_by('-applied_on')
        form = LeaveForm()

        return render(request, 'apply_leave.html', {
            'form': form,
            'employee': employee,
            'lists': lists
        })

    def post(self, request):
        employee = request.user.employee
        lists = Leave.objects.filter(employee=employee)
        form = LeaveForm(request.POST)

        if form.is_valid():
            leave = form.save(commit=False)
            leave.employee = employee
            leave.applied_on = timezone.now().date()

            # Leave credit validation
            if leave.total_days > employee.credit_leave:
                messages.error(
                    request,
                    f"Not enough leave credit! Available: {employee.credit_leave}"
                )
                return render(request, 'apply_leave.html', {
                    'form': form,
                    'employee': employee,
                    'lists': lists
                })

            # Deduct leave credit
            employee.credit_leave -= leave.total_days
            employee.save()
            leave.save()

            messages.success(request, "Leave applied successfully!")
            return redirect('apply_leave')

        return render(request, 'apply_leave.html', {
            'form': form,
            'employee': employee,
            'lists': lists
        })


# Leave List
class LeaveListView(View):
    def get(self, request):
        leaves = Leave.objects.select_related('employee').order_by('-applied_on')
        return render(request, "leave_list.html", {'leaves': leaves})


#check leave
from django.views import View
from django.shortcuts import render, redirect
from django.contrib import messages
from .forms import LeaveForm
from .models import Leave, Employee

class EditLeaveView(View):

    def get(self, request, pk):
        e = Leave.objects.get(id=pk)
        employee = Employee.objects.get(user=request.user)

        form = LeaveForm(instance=e)

        return render(request, 'editleave.html', {
            'form': form,
            'employee': employee
        })

    def post(self, request, pk):
        e = Leave.objects.get(id=pk)
        employee = Employee.objects.get(user=request.user)
        old_days = e.total_days

        form = LeaveForm(request.POST, instance=e)

        if form.is_valid():
            updated_leave = form.save(commit=False)

            new_days = updated_leave.total_days

            employee.credit_leave += old_days

            if employee.credit_leave < new_days:
                messages.error(request, "No sufficient leave credit")
                return render(request, 'editleave.html', {
                    'form': form,
                    'employee': employee
                })

            employee.credit_leave -= new_days
            employee.save()
            updated_leave.status="Send for approval"
            updated_leave.save()

            messages.success(request, "Leave updated successfully")
            return redirect('leave_list')

        return render(request, 'editleave.html', {
            'form': form,
            'employee': employee
        })

# Approve Leave
class ApproveLeaveView(View):
    def get(self, request, leave_id):
        leave = get_object_or_404(Leave, id=leave_id)
        leave.status = "Approved"
        leave.save()
        messages.success(request, "Leave approved!")
        return redirect('leave_list')


# Reject Leave
class RejectLeaveView(View):
    def get(self, request, leave_id):
        leave = get_object_or_404(Leave, id=leave_id)
        leave.status = "Rejected"
        # Restore leave credit
        leave.employee.credit_leave += leave.total_days
        leave.employee.save()
        leave.save()
        messages.success(request, "Leave rejected!")
        return redirect('leave_list')





from django.views import View
from django.shortcuts import render
from django.db.models import Sum
from .models import Employee, Attendance, Salary, Leave


class Dashboard(View):
    def get(self, request):

        # 1. Total Active Employees
        total_employees = Employee.objects.all().count()

        # 2. Total Present Today
        today_present = Attendance.objects.filter(status='present').count()

        # 3. Total Leaves
        total_leaves = Leave.objects.all().count()

        # 4. Total Salary Paid (All months because you use string months)
        total_paid_salary = Salary.objects.filter(salary_status="Paid").count()

        context = {
            "total_employees": total_employees,
            "total_present": today_present,
            "total_leaves": total_leaves,
            "total_paid_salary": total_paid_salary,
        }

        return render(request, "dashboard.html", context)
class SignupView(View):
    def get(self, request):
        form_instance = SignupForm()
        return render(request, 'signup.html', {'form': form_instance})

    def post(self, request):
        form_instance = SignupForm(request.POST)
        if form_instance.is_valid():
            form_instance.save()
            messages.success(request, "Account created successfully! Please login.")
            return redirect('login')   # <---- Correct redirect
        return render(request, 'signup.html', {'form': form_instance})

from django.contrib.auth import authenticate, login, logout

class LoginView(View):
    def get(self, request):
        form_instance = LoginForm()
        return render(request, 'login.html', {'form': form_instance})

    def post(self, request):
        form_instance = LoginForm(request.POST)
        if form_instance.is_valid():
            name = form_instance.cleaned_data['username']
            pwd = form_instance.cleaned_data['password']

            user = authenticate(username=name, password=pwd)

            if user is not None:
                if user.userrole.role == 'employee':
                    login(request, user)
                    messages.success(request, "Login successful!")
                    return redirect('emphome')
                else:
                    login(request, user)
                    messages.success(request, "Login successful!")
                    return redirect('home')
            else:
                messages.error(request, "Invalid username or password")
        return render(request, 'login.html', {'form': form_instance})


class UserLogout(View):
    def get(self,requset):
        logout(requset)
        return redirect('login')

from django.views import View
from django.shortcuts import render, redirect
from django.contrib.auth import update_session_auth_hash


class ProfileView(View):
    def get(self, request):
        if not request.user.is_authenticated:
            return redirect('login')

        return render(request, 'profile.html', {"user": request.user})


class EditProfileView(View):
    def get(self, request):
        return render(request, 'editprofile.html', {"user": request.user})

    def post(self, request):
        user = request.user
        user.first_name = request.POST.get("first_name")
        user.last_name = request.POST.get("last_name")
        user.email = request.POST.get("email")
        user.save()

        messages.success(request, "Profile updated successfully.")
        return redirect('profile')

class ChangePasswordView(View):
    def get(self, request):
        if not request.user.is_authenticated:
            messages.error(request, "Please login to change your password.")
            return redirect('login')

        return render(request, 'changepassword.html')

    def post(self, request):
        # Ensure user is logged in
        if not request.user.is_authenticated:
            messages.error(request, "Please login first.")
            return redirect('login')

        current_password = request.POST.get('current_password')
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')

        # Check current password
        if not request.user.check_password(current_password):
            messages.error(request, "Old password is incorrect.")
            return redirect('change_password')

        # Check new password match
        if new_password != confirm_password:
            messages.error(request, "New passwords do not match.")
            return redirect('change_password')

        # Update password
        user = request.user
        user.set_password(new_password)
        user.save()

        # Keep user logged-in
        update_session_auth_hash(request, user)

        messages.success(request, "Password changed successfully.")
        return redirect('home')

from django.shortcuts import redirect, get_object_or_404
from django.views import View
from .models import Employee, UserRole

class Changerole(View):
    def get(self, request, pk):
        # Get the employee object
        employee = get_object_or_404(Employee, id=pk)

        # Get the UserRole for this user
        user_role = UserRole.objects.get(user=employee.user)  # works if UserRole exists

        # Change role to HR Staff
        user_role.role = 'HR Staff'
        user_role.save()

        # Redirect back to employee list
        return redirect('emplist')

from .forms import EmployeeEditForm
class EmployeeEdit(View):
    def get(self,request,pk):
        e = Employee.objects.get(id=pk)
        form = EmployeeEditForm(instance=e)
        return render (request,'empedit.html',{'form':form})

    def post(self,request,pk):
        e = Employee.objects.get(id=pk)
        form = EmployeeEditForm(request.POST,request.FILES, instance = e)
        if form.is_valid():
            form.save()
            return redirect('emplist')

class EmpHome(View):
    def get(self, request):
        return render(request, "emphome.html")

from django.views import View
from django.shortcuts import render
from .models import RelievedEmployee

class RelievedEmployeeList(View):
    def get(self, request):
        employees = RelievedEmployee.objects.all().order_by('-relieved_on')
        return render(request, 'relieved_list.html', {'employees': employees})

from django.views import View
from django.shortcuts import render, get_object_or_404
from .models import RelievedEmployee, Attendance, Leave

class RelievedEmployeeDetail(View):
    def get(self, request, pk):
        employee = get_object_or_404(RelievedEmployee, id=pk)

        attendance_list = Attendance.objects.filter(
            employee_id=employee.original_employee_id
        ).order_by('-date')

        leave_list = Leave.objects.filter(
            employee_id=employee.original_employee_id
        ).order_by('-applied_on')

        context = {
            'employee': employee,
            'attendance_list': attendance_list,
            'leave_list': leave_list,
        }
        return render(request, 'relieved_employee_detail.html', context)
