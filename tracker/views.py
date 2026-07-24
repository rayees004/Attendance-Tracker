import json
import datetime

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.db.models import Count, Q
from openpyxl import Workbook

from .models import Batch, Student, AttendanceRecord
from .forms import BatchForm, StudentForm
from django.contrib.auth import authenticate, login, logout

def login_page(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        user = authenticate(request, username=email, password=password)
        if user:
            login(request, user)
            return redirect('home')
        else:
            messages.error(request, 'Invalid email or password.')
    return render(request, 'tracker/login.html')


def logout_user(request):
    logout(request)
    return redirect('login')


def home(request):
    if request.user.is_authenticated:
        batches = Batch.objects.filter(user=request.user).annotate(student_count=Count('students'))
        return render(request, 'tracker/home.html', {'batches': batches})
    else:
        return redirect('login')

def add_batch(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        description = request.POST.get('description')
        user = request.user
        if user.is_authenticated:
            batch = Batch.objects.create(name=name, description=description, user=user)
            messages.success(request, 'Batch created successfully.')
            return redirect('home')
    else:
        form = BatchForm()
    return render(request, 'tracker/add_batch.html', {'form': form})


def add_student(request):
    batch_id = request.GET.get('batch')
    initial = {}
    form = StudentForm(user=request.user)

    if batch_id:
        initial['batch'] = batch_id
        batch = get_object_or_404(Batch, id=batch_id, user=request.user)
        initial['batch'] = batch.id
    else:
        batch = None

    if request.method == 'POST':
        form = StudentForm(request.POST, user=request.user)
        if form.is_valid():
            student = form.save(commit=False)
            if not request.user.is_authenticated:
                messages.error(request, 'Please log in first.')
                return redirect('login')
            batch_from_form = form.cleaned_data.get('batch')
            if batch_from_form and batch_from_form.user != request.user:
                messages.error(request, 'You can only add students to your own batches.')
                return redirect('home')
            student.batch = batch_from_form
            student.save()
            messages.success(request, f'Student {student.name} added to {student.batch.name}.')
            return redirect('batch_detail', batch_id=student.batch.id)
        else:
            messages.info(request, 'Please fill in the student details.')

    if batch_id and batch is None:
        return redirect('home')

    form.initial = initial
    return render(request, 'tracker/add_student.html', {'form': form})


def batch_detail(request, batch_id):
    batch = get_object_or_404(Batch, id=batch_id, user=request.user)
    students = batch.students.all()
    return render(request, 'tracker/batch_detail.html', {'batch': batch, 'students': students})


def delete_student(request, student_id):
    student = get_object_or_404(Student, id=student_id, batch__user=request.user)
    batch_id = student.batch.id
    student.delete()
    messages.success(request, 'Student removed.')
    return redirect('batch_detail', batch_id=batch_id)


def mark_attendance(request, batch_id):
    batch = get_object_or_404(Batch, id=batch_id, user=request.user)
    date_str = request.GET.get('date') or datetime.date.today().isoformat()
    students = batch.students.all()

    existing = {
        rec.student_id: rec.status
        for rec in AttendanceRecord.objects.filter(batch=batch, date=date_str)
    }

    student_data = [
        {
            'id': s.id,
            'roll_number': s.roll_number,
            'name': s.name,
            'status': existing.get(s.id, 'P'),
        }
        for s in students
    ]

    context = {
        'batch': batch,
        'date': date_str,
        'students_json': json.dumps(student_data),
        'students': students,
    }
    return render(request, 'tracker/mark_attendance.html', context)


@csrf_exempt
@require_POST
def save_attendance(request, batch_id):
    batch = get_object_or_404(Batch, id=batch_id, user=request.user)
    try:
        payload = json.loads(request.body)
        date_str = payload['date']
        records = payload['records']  # list of {student_id, status}
    except (KeyError, json.JSONDecodeError):
        return JsonResponse({'ok': False, 'error': 'Invalid payload'}, status=400)

    saved = 0
    for item in records:
        student_id = item.get('student_id')
        status = item.get('status', 'P')
        if status not in dict(AttendanceRecord.STATUS_CHOICES):
            continue
        try:
            student = Student.objects.get(id=student_id, batch=batch)
        except Student.DoesNotExist:
            continue
        AttendanceRecord.objects.update_or_create(
            student=student,
            date=date_str,
            defaults={'status': status, 'batch': batch},
        )
        saved += 1

    return JsonResponse({'ok': True, 'saved': saved, 'date': date_str})


def _build_attendance_summary(batch, start=None, end=None):
    students = batch.students.all()
    records = AttendanceRecord.objects.filter(batch=batch)
    if start:
        records = records.filter(date__gte=start)
    if end:
        records = records.filter(date__lte=end)

    summary = []
    for student in students:
        student_records = records.filter(student=student)
        total = student_records.count()
        present = student_records.filter(status='P').count()
        absent = student_records.filter(status='A').count()
        late = student_records.filter(status='L').count()
        percentage = round((present + late) / total * 100, 1) if total else 0
        summary.append({
            'student': student,
            'total': total,
            'present': present,
            'absent': absent,
            'late': late,
            'percentage': percentage,
        })
    return summary


def attendance_report(request, batch_id):
    batch = get_object_or_404(Batch, id=batch_id, user=request.user)
    start = request.GET.get('start')
    end = request.GET.get('end')
    summary = _build_attendance_summary(batch, start=start, end=end)

    context = {
        'batch': batch,
        'summary': summary,
        'start': start or '',
        'end': end or '',
    }
    return render(request, 'tracker/attendance_report.html', context)


def export_attendance_report(request, batch_id):
    batch = get_object_or_404(Batch, id=batch_id, user=request.user)
    start = request.GET.get('start')
    end = request.GET.get('end')
    summary = _build_attendance_summary(batch, start=start, end=end)

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = 'Attendance Report'
    headers = ['Roll No.', 'Name', 'Present', 'Absent', 'Late', 'Total Marked', '%']
    sheet.append(headers)

    for row in summary:
        sheet.append([
            row['student'].roll_number,
            row['student'].name,
            row['present'],
            row['absent'],
            row['late'],
            row['total'],
            f"{row['percentage']}%",
        ])

    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    safe_name = ''.join(ch if ch.isalnum() else '_' for ch in batch.name.lower())
    filename = f'attendance_report_{safe_name}.xlsx'
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    workbook.save(response)
    return response


def student_attendance_report(request, batch_id, student_id):
    batch = get_object_or_404(Batch, id=batch_id, user=request.user)
    student = get_object_or_404(Student, id=student_id, batch=batch)
    start = request.GET.get('start')
    end = request.GET.get('end')

    records = AttendanceRecord.objects.filter(batch=batch, student=student)
    if start:
        records = records.filter(date__gte=start)
    if end:
        records = records.filter(date__lte=end)

    history = []
    for record in records.order_by('date'):
        history.append({
            'date': record.date,
            'status': record.get_status_display(),
            'status_code': record.status,
        })

    context = {
        'batch': batch,
        'student': student,
        'history': history,
        'start': start or '',
        'end': end or '',
    }
    return render(request, 'tracker/student_attendance_report.html', context)


def export_student_attendance_report(request, batch_id, student_id):
    batch = get_object_or_404(Batch, id=batch_id, user=request.user)
    student = get_object_or_404(Student, id=student_id, batch=batch)
    start = request.GET.get('start')
    end = request.GET.get('end')

    records = AttendanceRecord.objects.filter(batch=batch, student=student)
    if start:
        records = records.filter(date__gte=start)
    if end:
        records = records.filter(date__lte=end)

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = 'Student Attendance'
    sheet.append(['Batch', batch.name])
    sheet.append(['Student', student.name])
    sheet.append(['Roll No.', student.roll_number])
    sheet.append([])
    sheet.append(['Date', 'Status'])

    for record in records.order_by('date'):
        sheet.append([record.date, record.get_status_display()])

    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    safe_name = ''.join(ch if ch.isalnum() else '_' for ch in student.name.lower())
    filename = f'student_attendance_{safe_name}.xlsx'
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    workbook.save(response)
    return response
