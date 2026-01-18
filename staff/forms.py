from django import forms
from django.contrib.auth.models import User
from django.db import transaction, IntegrityError
from .models import Employee, UserRole,Attendance, Salary
class EmployeeCreateForm(forms.ModelForm):
    class Meta:
        model = Employee
        fields = [
            'name', 'gender','dob', 'address', 'phone',
            'department', 'designation', 'emp_type',
            'join_date', 'photo', 'about','rating','email',
                 ]

        widgets = {
            'dob': forms.DateInput(attrs={'type': 'date'}),
            'join_date': forms.DateInput(attrs={'type': 'date'}),
        }
    username = forms.CharField(max_length=10)
    password = forms.CharField(widget=forms.PasswordInput)

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError("Username already taken.")
        return username

    def save(self, commit=True):
        # Use atomic transaction to avoid partial creation
        with transaction.atomic():
            user = User.objects.create_user(
                username=self.cleaned_data['username'],
                email=self.cleaned_data['email'],
                password=self.cleaned_data['password'],
            )
            UserRole.objects.create(user=user, role='employee')

            employee = super().save(commit=False)
            employee.user = user
            if commit:
                employee.save()
        return employee


from django import forms
from .models import Leave
class LeaveForm(forms.ModelForm):

    class Meta:
        model = Leave
        exclude = ['employee', 'applied_on', 'status']

        widgets = {
            'from_date': forms.DateInput(attrs={'type': 'date'}),
            'to_date' : forms.DateInput(attrs={'type': 'date'}),}


MONTH_CHOICES = [
    ('January', 'January'), ('February', 'February'), ('March', 'March'),
    ('April', 'April'), ('May', 'May'), ('June', 'June'),
    ('July', 'July'), ('August', 'August'), ('September', 'September'),
    ('October', 'October'), ('November', 'November'), ('December', 'December'),
]

class SalaryForm(forms.ModelForm):
    month = forms.ChoiceField(choices=MONTH_CHOICES, widget=forms.Select())
    year = forms.IntegerField(min_value=1900, max_value=2100, widget=forms.NumberInput())

    class Meta:
        model = Salary
        # designation or total will compute in view
        fields = ['employee', 'month', 'year', 'deduction']


from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
class SignupForm(UserCreationForm):
    class Meta:
        model   = User
        fields  = ['username','password1','password2','email','first_name','last_name']

class LoginForm(forms.Form):
    username = forms.CharField()
    password = forms.CharField(widget=forms.PasswordInput)



from .models import Employee

class EmployeeEditForm(forms.ModelForm):
    class Meta:
        model = Employee
        fields = [
            'name','gender','dob','address','phone',
            'department','designation','emp_type',
            'join_date','photo','about','rating','email',
        ]
        widgets = {
            'dob': forms.DateInput(attrs={'type':'date'}),
            'join_date': forms.DateInput(attrs={'type':'date'}),
        }
