

from .models import Employee

def logged_employee(request):
    if request.user.is_authenticated:
        try:
            employee = Employee.objects.get(user=request.user)
            return {
                'logged_employee': employee,
                'logged_designation': employee.designation.designation
            }
        except Employee.DoesNotExist:
            pass

    # MUST always return a dictionary
    return {
        'logged_employee': None,
        'logged_designation': None
    }
#
# from .models import Employee
#
# def logged_employee(request):
#     employee = None
#     if request.user.is_authenticated:
#         employee = Employee.objects.filter(user=request.user).first()
#
#     return {
#         "logged_employee": employee
#     }
