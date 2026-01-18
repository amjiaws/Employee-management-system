"""
URL configuration for emp project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from django.conf import settings # for media
from django.conf.urls.static import static #for media
from staff import views
from staff.views import SignupView, LoginView, UserLogout,ProfileView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('',views.HomeView.as_view(),name='home'),
    path('emplist/',views.EmployeeList.as_view(),name='emplist'),
    path('empadd/',views.Employeeadd.as_view(),name='empadd'),
    path('empdetail/<int:pk>/',views.EmpDetail.as_view(),name='empdetail'),
    path('empedit/<int:pk>/', views.EmployeeEdit.as_view(), name='empedit'),
    path('emprelieved/<int:pk>/', views.EmpRelieved.as_view(), name='empdelete'),
    path('addattendance/', views.AttendanceAdd.as_view(), name='addattendance'),
    path("attendance/edit/<int:pk>/", views.AttendanceEdit.as_view(), name="attendance_edit"),
    path("attendance/delete/<int:pk>/", views.AttendanceDelete.as_view(), name="attendance_delete"),
    path('salaryadd/', views.SalaryAdd.as_view(), name='salaryadd'),
    path('salarylist/', views.SalaryList.as_view(), name='salarylist'),
    path('salary/complete/<int:pk>/', views.SalaryMarkComplete.as_view(), name='salarycomplete'),
    path('attendance-report/', views.AttendanceReport.as_view(), name='attendance_report'),
    path('dashboard/', views.Dashboard.as_view(), name='hr_dashboard'),
    path('signup/', SignupView.as_view(), name='signup'),
    path('login/', LoginView.as_view(), name='login'),
    path('logout/', UserLogout.as_view(), name='logout'),
    path('profile/', ProfileView.as_view(), name='profile'),
    path('profile/edit/', views.EditProfileView.as_view(), name='edit_profile'),
    path('change-password/', views.ChangePasswordView.as_view(), name='change_password'),
    path('apply-leave/', views.ApplyLeaveView.as_view(), name='apply_leave'),
    path('edit-leave/<int:pk>', views.EditLeaveView.as_view(), name='edit_leave'),
    path('leave-list/', views.LeaveListView.as_view(), name='leave_list'),
    path('approve-leave/<int:leave_id>/', views.ApproveLeaveView.as_view(), name='approve_leave'),
    path('reject-leave/<int:leave_id>/', views.RejectLeaveView.as_view(), name='reject_leave'),
    path('changerole/<int:pk>/',views.Changerole.as_view(), name = 'changerole'),
    path("employee/home/", views.EmpHome.as_view(), name="emphome"),
    path('relieved-employees/', views.RelievedEmployeeList.as_view(), name='relieved_list'),
    path('relieved-employees/<int:pk>/', views.RelievedEmployeeDetail.as_view(), name='relieved_detail'),

]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT) # for media