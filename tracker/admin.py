from django.contrib import admin
from .models import Batch, Student, AttendanceRecord


@admin.register(Batch)
class BatchAdmin(admin.ModelAdmin):
    list_display = ('name', 'description', 'total_students', 'created_at')
    search_fields = ('name',)


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('roll_number', 'name', 'batch', 'email', 'phone')
    list_filter = ('batch',)
    search_fields = ('name', 'roll_number')


@admin.register(AttendanceRecord)
class AttendanceRecordAdmin(admin.ModelAdmin):
    list_display = ('student', 'batch', 'date', 'status')
    list_filter = ('batch', 'date', 'status')
