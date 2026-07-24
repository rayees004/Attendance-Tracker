from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.login_page, name='login'),
    path('', views.home, name='home'),
    path('batch/add/', views.add_batch, name='add_batch'),
    path('batch/<int:batch_id>/', views.batch_detail, name='batch_detail'),
    path('student/add/', views.add_student, name='add_student'),
    path('student/<int:student_id>/delete/', views.delete_student, name='delete_student'),
    path('batch/<int:batch_id>/attendance/', views.mark_attendance, name='mark_attendance'),
    path('batch/<int:batch_id>/attendance/save/', views.save_attendance, name='save_attendance'),
    path('batch/<int:batch_id>/report/', views.attendance_report, name='attendance_report'),
    path('batch/<int:batch_id>/report/export/', views.export_attendance_report, name='export_attendance_report'),
    path('batch/<int:batch_id>/student/<int:student_id>/report/', views.student_attendance_report, name='student_attendance_report'),
    path('batch/<int:batch_id>/student/<int:student_id>/report/export/', views.export_student_attendance_report, name='export_student_attendance_report'),
    path('logout/', views.logout_user, name='logout'),
]
