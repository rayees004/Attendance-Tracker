from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import AttendanceRecord, Batch, Student


class AttendanceReportExportTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username='tester@example.com',
            email='tester@example.com',
            password='secret123',
        )
        self.other_user = get_user_model().objects.create_user(
            username='other@example.com',
            email='other@example.com',
            password='secret123',
        )
        self.batch = Batch.objects.create(user=self.user, name='Batch 1', description='Demo')
        self.other_batch = Batch.objects.create(user=self.other_user, name='Other Batch', description='Demo')
        self.student = Student.objects.create(batch=self.batch, roll_number='001', name='Alice')
        AttendanceRecord.objects.create(batch=self.batch, student=self.student, date='2024-01-01', status='P')
        AttendanceRecord.objects.create(batch=self.batch, student=self.student, date='2024-01-02', status='A')
        self.client.force_login(self.user)

    def test_export_report_downloads_excel(self):
        response = self.client.get(reverse('export_attendance_report', args=[self.batch.id]))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response['Content-Type'],
            'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        )
        self.assertIn('attachment; filename="attendance_report_batch_1.xlsx"', response['Content-Disposition'])
        self.assertTrue(response.content.startswith(b'PK'))

    def test_student_report_page_renders_student_history(self):
        response = self.client.get(reverse('student_attendance_report', args=[self.batch.id, self.student.id]))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Alice')
        self.assertContains(response, 'Present')
        self.assertContains(response, 'Absent')

    def test_user_cannot_access_other_users_batch(self):
        response = self.client.get(reverse('attendance_report', args=[self.other_batch.id]))

        self.assertEqual(response.status_code, 404)
