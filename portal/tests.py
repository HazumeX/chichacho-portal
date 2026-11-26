from django.contrib.auth.models import User
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from portal.models import Announcement, StudentProfile, Subject


class ChiChaChoPortalTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_portal')

    def test_welcome_and_auth_pages_render(self):
        for name in ('welcome', 'student_login', 'student_signup', 'admin_login'):
            resp = self.client.get(reverse(name))
            self.assertEqual(resp.status_code, 200)
            self.assertContains(resp, 'ChiChaCho Academy')

    def test_student_login_and_all_student_pages(self):
        resp = self.client.post(reverse('student_login'), {
            'email': 'sofia.reyes@chichacho.edu.ph',
            'password': 'password123',
            'remember': 'on',
        })
        self.assertRedirects(resp, reverse('student_dashboard'))

        dash = self.client.get(reverse('student_dashboard'))
        self.assertEqual(dash.status_code, 200)
        self.assertContains(dash, 'Good morning, Sofia!')
        self.assertContains(dash, '88%')

        for day in ('Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'):
            sched = self.client.get(reverse('student_schedule') + f'?day={day}')
            self.assertEqual(sched.status_code, 200)
            self.assertContains(sched, day)

        grades = self.client.get(reverse('student_grades'))
        self.assertEqual(grades.status_code, 200)
        self.assertContains(grades, 'Mathematics')
        self.assertContains(grades, 'Computer Science')

        anns = self.client.get(reverse('student_announcements'))
        self.assertEqual(anns.status_code, 200)
        self.assertContains(anns, 'Midterm Examination Schedule Released')

    def test_student_three_step_signup(self):
        r1 = self.client.post(reverse('student_signup'), {
            'step': '1',
            'first_name': 'Elena',
            'last_name': 'Cruz',
            'lrn': '999888777666',
            'email': 'elena.cruz@chichacho.edu.ph',
            'phone': '+63 917 555 0199',
            'section': '10-B',
        })
        self.assertEqual(r1.status_code, 200)
        self.assertContains(r1, 'Account Setup')

        r2 = self.client.post(reverse('student_signup'), {
            'step': '2',
            'action': 'next',
            'password': 'securepassword123',
            'confirm_password': 'securepassword123',
        })
        self.assertEqual(r2.status_code, 200)
        self.assertContains(r2, 'Account Activated!')
        self.assertTrue(User.objects.filter(email='elena.cruz@chichacho.edu.ph').exists())
        self.assertTrue(StudentProfile.objects.filter(user__email='elena.cruz@chichacho.edu.ph').exists())

    def test_admin_portal_pages_and_actions(self):
        resp = self.client.post(reverse('admin_login'), {
            'email': 'admin@chichacho.edu.ph',
            'password': 'password123',
        })
        self.assertRedirects(resp, reverse('admin_dashboard'))

        dash = self.client.get(reverse('admin_dashboard'))
        self.assertEqual(dash.status_code, 200)
        self.assertContains(dash, 'Admin Dashboard')

        # Students filter & search
        studs = self.client.get(reverse('admin_students') + '?status=At+Risk')
        self.assertEqual(studs.status_code, 200)
        self.assertContains(studs, 'Rafael Garcia')

        # Student drawer API
        sofia = StudentProfile.objects.get(student_id='2024-0001')
        api_res = self.client.get(reverse('admin_student_detail_api', args=[sofia.pk]))
        self.assertEqual(api_res.status_code, 200)
        payload = api_res.json()
        self.assertEqual(payload['full_name'], 'Sofia Reyes')
        self.assertEqual(payload['gpa'], 88)

        # Grades page, Add Grade, Subject Drawer API, CSV Export
        grades_res = self.client.get(reverse('admin_grades'))
        self.assertEqual(grades_res.status_code, 200)

        add_res = self.client.post(reverse('admin_add_grade'), {
            'subject_name': 'Biology',
            'teacher': 'Dr. Morales',
            'sections': ['10-A', '10-B'],
            'class_avg': '89',
            'status': 'Submitted',
        })
        self.assertRedirects(add_res, reverse('admin_grades'))
        bio = Subject.objects.get(name='Biology')
        self.assertEqual(bio.teacher, 'Dr. Morales')

        subj_api = self.client.get(reverse('admin_subject_detail_api', args=[bio.pk]) + '?section=10-A')
        self.assertEqual(subj_api.status_code, 200)
        self.assertEqual(subj_api.json()['name'], 'Biology')

        csv_res = self.client.get(reverse('admin_export_grades'))
        self.assertEqual(csv_res.status_code, 200)
        self.assertIn('text/csv', csv_res['Content-Type'])
        self.assertIn(b'Biology', csv_res.content)

        # Announcements create & delete
        ann_res = self.client.post(reverse('admin_create_announcement'), {
            'title': 'Intramurals Kickoff',
            'category': 'Events',
            'is_urgent': 'on',
            'body': 'Join us this Friday at the main quadrangle!',
        })
        self.assertEqual(ann_res.status_code, 302)
        created_ann = Announcement.objects.get(title='Intramurals Kickoff')

        del_res = self.client.post(reverse('admin_delete_announcement', args=[created_ann.pk]))
        self.assertRedirects(del_res, reverse('admin_announcements'))
        self.assertFalse(Announcement.objects.filter(pk=created_ann.pk).exists())
