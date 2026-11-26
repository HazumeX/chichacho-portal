from datetime import date
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from portal.models import Announcement, GradeRecord, ScheduleItem, StudentProfile, Subject


class Command(BaseCommand):
    help = 'Seed ChiChaCho Academy Portal with demo admin, students, subjects, grades, schedules, and announcements.'

    def handle(self, *args, **options):
        # 1. Admin account
        admin_user, created = User.objects.get_or_create(
            username='admin@chichacho.edu.ph',
            defaults={
                'email': 'admin@chichacho.edu.ph',
                'first_name': 'Admin',
                'last_name': 'Rivera',
                'is_staff': True,
                'is_superuser': True,
            },
        )
        if created:
            admin_user.set_password('password123')
            admin_user.save()

        # 2. Subjects (8 total: 6 Submitted, 2 Pending)
        subjects_data = [
            ('Mathematics', 'Mr. Reyes', '10-A, 10-B, 11-A', Subject.STATUS_SUBMITTED),
            ('English Literature', 'Ms. Carter', '10-A, 10-B, 10-C', Subject.STATUS_SUBMITTED),
            ('Physics', 'Dr. Okonkwo', '10-A, 10-B, 11-A', Subject.STATUS_PENDING),
            ('Chemistry', 'Dr. Liu', '10-A, 10-C, 11-B', Subject.STATUS_SUBMITTED),
            ('History', 'Mr. Villanueva', '10-A, 10-B, 10-C', Subject.STATUS_PENDING),
            ('Filipino', 'Mrs. Santos', '10-A, 10-B, 10-C', Subject.STATUS_SUBMITTED),
            ('Computer Science', 'Ms. Park', '10-A, 11-A, 11-B', Subject.STATUS_SUBMITTED),
            ('Physical Education', 'Coach Dela Cruz', '10-A, 10-B, 10-C', Subject.STATUS_SUBMITTED),
        ]
        subjects = {}
        for name, teacher, sections, status in subjects_data:
            subj, _ = Subject.objects.update_or_create(
                name=name,
                defaults={'teacher': teacher, 'sections': sections, 'status': status},
            )
            subjects[name] = subj

        # 3. Students (10 enrolled students)
        students_data = [
            ('sofia.reyes@chichacho.edu.ph', 'Sofia', 'Reyes', '2024-0001', '123456789012', '+63 912 345 6789', 'Grade 10', '10-A', 97, StudentProfile.STATUS_ACTIVE, 3),
            ('marcus.tan@chichacho.edu.ph', 'Marcus', 'Tan', '2024-0002', '123456789013', '+63 917 221 4401', 'Grade 10', '10-A', 94, StudentProfile.STATUS_ACTIVE, 5),
            ('aisha.mendoza@chichacho.edu.ph', 'Aisha', 'Mendoza', '2024-0003', '123456789014', '+63 918 332 5512', 'Grade 10', '10-B', 91, StudentProfile.STATUS_ACTIVE, 9),
            ('liam.villanueva@chichacho.edu.ph', 'Liam', 'Villanueva', '2024-0004', '123456789015', '+63 919 443 6623', 'Grade 10', '10-B', 96, StudentProfile.STATUS_ACTIVE, 2),
            ('priya.santos@chichacho.edu.ph', 'Priya', 'Santos', '2024-0005', '123456789016', '+63 920 554 7734', 'Grade 10', '10-C', 98, StudentProfile.STATUS_ACTIVE, 1),
            ('diego.cruz@chichacho.edu.ph', 'Diego', 'Cruz', '2024-0006', '123456789017', '+63 921 665 8845', 'Grade 10', '10-C', 78, StudentProfile.STATUS_PROBATION, 28),
            ('bianca.santos@chichacho.edu.ph', 'Bianca', 'Santos', '2024-0007', '123456789018', '+63 922 776 9956', 'Grade 10', '10-A', 93, StudentProfile.STATUS_ACTIVE, 6),
            ('gabriel.aquino@chichacho.edu.ph', 'Gabriel', 'Aquino', '2024-0008', '123456789019', '+63 923 887 1067', 'Grade 10', '10-B', 95, StudentProfile.STATUS_ACTIVE, 4),
            ('hannah.bautista@chichacho.edu.ph', 'Hannah', 'Bautista', '2024-0009', '123456789020', '+63 924 998 2178', 'Grade 11', '11-A', 74, StudentProfile.STATUS_AT_RISK, 35),
            ('rafael.garcia@chichacho.edu.ph', 'Rafael', 'Garcia', '2024-0010', '123456789021', '+63 925 109 3289', 'Grade 11', '11-B', 71, StudentProfile.STATUS_AT_RISK, 39),
        ]

        profiles = {}
        for email, first, last, sid, lrn, phone, gl, sec, att, st, rank in students_data:
            u, u_created = User.objects.get_or_create(
                username=email,
                defaults={'email': email, 'first_name': first, 'last_name': last},
            )
            if u_created:
                u.set_password('password123')
                u.save()
            prof, _ = StudentProfile.objects.update_or_create(
                user=u,
                defaults={
                    'student_id': sid,
                    'lrn': lrn,
                    'phone': phone,
                    'grade_level': gl,
                    'section': sec,
                    'attendance_rate': att,
                    'status': st,
                    'class_rank': rank,
                },
            )
            profiles[sid] = prof

        # 4. Sofia Reyes exact 7-subject grades (matching Student Grades screen: 88% General Average)
        sofia_grades = {
            'Mathematics': (92, 88, 91, 94),
            'English Literature': (85, 89, 87, 90),
            'Physics': (78, 82, 84, 86),
            'Chemistry': (80, 76, 83, 81),
            'History': (88, 91, 89, 93),
            'Filipino': (90, 88, 92, 91),
            'Computer Science': (95, 97, 96, 98),
        }
        for sname, (q1, q2, q3, q4) in sofia_grades.items():
            subj = subjects[sname]
            GradeRecord.objects.update_or_create(
                student=profiles['2024-0001'],
                subject=subj,
                defaults={'q1': q1, 'q2': q2, 'q3': q3, 'q4': q4, 'status': subj.status},
            )

        # Grades for the other 9 students
        other_grades = {
            '2024-0002': {'Mathematics': (87, 89, 88, 90), 'English Literature': (86, 88, 87, 89), 'Physics': (85, 84, 86, 88), 'History': (89, 90, 88, 91), 'Filipino': (88, 87, 90, 89), 'Computer Science': (91, 90, 92, 93)},
            '2024-0003': {'Mathematics': (78, 80, 79, 81), 'English Literature': (82, 81, 83, 84), 'Physics': (75, 76, 78, 79), 'History': (80, 81, 79, 82), 'Filipino': (79, 80, 81, 80), 'Physical Education': (85, 86, 87, 88)},
            '2024-0004': {'Mathematics': (91, 92, 90, 93), 'English Literature': (89, 90, 91, 92), 'Physics': (90, 88, 91, 93), 'History': (92, 93, 91, 94), 'Filipino': (90, 91, 92, 90), 'Physical Education': (94, 93, 95, 94)},
            '2024-0005': {'Mathematics': (95, 96, 94, 97), 'English Literature': (94, 95, 96, 95), 'Chemistry': (93, 95, 94, 96), 'History': (95, 94, 96, 97), 'Filipino': (94, 95, 95, 96), 'Physical Education': (96, 95, 97, 96)},
            '2024-0006': {'Mathematics': (70, 72, 74, 73), 'English Literature': (73, 71, 74, 72), 'Chemistry': (69, 71, 72, 73), 'History': (74, 72, 73, 75), 'Filipino': (72, 73, 71, 74)},
            '2024-0007': {'Mathematics': (88, 86, 87, 89), 'English Literature': (89, 90, 88, 91), 'Physics': (84, 85, 86, 87), 'History': (87, 88, 89, 88), 'Computer Science': (90, 91, 89, 92)},
            '2024-0008': {'Mathematics': (90, 91, 92, 91), 'English Literature': (88, 89, 90, 89), 'Physics': (89, 90, 88, 91), 'History': (91, 90, 92, 93), 'Filipino': (89, 91, 90, 92)},
            '2024-0009': {'Mathematics': (70, 69, 71, 72), 'Physics': (68, 70, 69, 71), 'History': (73, 72, 74, 71), 'Computer Science': (74, 75, 73, 74)},
            '2024-0010': {'Mathematics': (66, 68, 67, 69), 'Chemistry': (67, 69, 68, 70), 'History': (70, 68, 69, 71), 'Computer Science': (69, 68, 70, 69)},
        }
        for sid, smap in other_grades.items():
            prof = profiles[sid]
            for sname, (q1, q2, q3, q4) in smap.items():
                subj = subjects[sname]
                GradeRecord.objects.update_or_create(
                    student=prof,
                    subject=subj,
                    defaults={'q1': q1, 'q2': q2, 'q3': q3, 'q4': q4, 'status': subj.status},
                )

        # 5. Schedule Items (Monday through Friday)
        ScheduleItem.objects.all().delete()
        schedule_data = [
            # Monday
            ('Monday', '8:00', '9:00', 1, 'Mathematics', 'Mr. Reyes', '101', '10-A', False),
            ('Monday', '9:10', '10:10', 2, 'English Literature', 'Ms. Carter', '205', '10-A', True),
            ('Monday', '10:20', '11:20', 3, 'Physics', 'Dr. Okonkwo', 'Lab 3', '10-A', False),
            ('Monday', '11:30', '12:30', 4, 'Filipino', 'Mrs. Santos', '108', '10-A', False),
            ('Monday', '1:30', '2:30', 5, 'P.E.', 'Coach Dela Cruz', 'Gym', '10-A', False),
            # Tuesday
            ('Tuesday', '8:00', '9:00', 1, 'Chemistry', 'Dr. Liu', 'Lab 2', '10-A', False),
            ('Tuesday', '9:10', '10:10', 2, 'History', 'Mr. Villanueva', '204', '10-A', False),
            ('Tuesday', '10:20', '11:20', 3, 'Computer Science', 'Ms. Park', 'Comp Lab 1', '10-A', False),
            ('Tuesday', '11:30', '12:30', 4, 'Mathematics', 'Mr. Reyes', '101', '10-A', False),
            ('Tuesday', '1:30', '2:30', 5, 'English Literature', 'Ms. Carter', '205', '10-A', False),
            # Wednesday
            ('Wednesday', '8:00', '9:00', 1, 'Physics', 'Dr. Okonkwo', 'Lab 3', '10-A', False),
            ('Wednesday', '9:10', '10:10', 2, 'Mathematics', 'Mr. Reyes', '101', '10-A', False),
            ('Wednesday', '10:20', '11:20', 3, 'Filipino', 'Mrs. Santos', '108', '10-A', False),
            ('Wednesday', '11:30', '12:30', 4, 'Chemistry', 'Dr. Liu', 'Lab 2', '10-A', False),
            ('Wednesday', '1:30', '2:30', 5, 'Computer Science', 'Ms. Park', 'Comp Lab 1', '10-A', False),
            # Thursday
            ('Thursday', '8:00', '9:00', 1, 'English Literature', 'Ms. Carter', '205', '10-A', False),
            ('Thursday', '9:10', '10:10', 2, 'History', 'Mr. Villanueva', '204', '10-A', False),
            ('Thursday', '10:20', '11:20', 3, 'Mathematics', 'Mr. Reyes', '101', '10-A', False),
            ('Thursday', '11:30', '12:30', 4, 'Physics', 'Dr. Okonkwo', 'Lab 3', '10-A', False),
            ('Thursday', '1:30', '2:30', 5, 'P.E.', 'Coach Dela Cruz', 'Gym', '10-A', False),
            # Friday
            ('Friday', '8:00', '9:00', 1, 'Computer Science', 'Ms. Park', 'Comp Lab 1', '10-A', False),
            ('Friday', '9:10', '10:10', 2, 'Chemistry', 'Dr. Liu', 'Lab 2', '10-A', False),
            ('Friday', '10:20', '11:20', 3, 'Filipino', 'Mrs. Santos', '108', '10-A', False),
            ('Friday', '11:30', '12:30', 4, 'History', 'Mr. Villanueva', '204', '10-A', False),
            ('Friday', '1:30', '2:30', 5, 'English Literature', 'Ms. Carter', '205', '10-A', False),
        ]
        ScheduleItem.objects.bulk_create([
            ScheduleItem(
                day=d, start_time=st, end_time=et, order=o,
                subject_name=sn, teacher=t, room=r, section=sec, is_current=curr
            )
            for d, st, et, o, sn, t, r, sec, curr in schedule_data
        ])

        # 6. Announcements (5 matching prototype)
        announcements_data = [
            (
                'Midterm Examination Schedule Released',
                'Academic',
                True,
                date(2026, 8, 18),
                'The Second Quarter Midterm Examination schedule for Academic Year 2026–2027 is now officially published.\n\n'
                'Examinations will run from August 26 to August 28, 2026 across all Grade 10 and Grade 11 sections. '
                'Students must arrive 15 minutes before their first scheduled exam wearing complete school uniform and carrying their valid ChiChaCho Academy ID.\n\n'
                '• Day 1 (Aug 26): Mathematics, English Literature, Filipino\n'
                '• Day 2 (Aug 27): Physics, Chemistry, History\n'
                '• Day 3 (Aug 28): Computer Science & Practical Assessments\n\n'
                'Please check with your homeroom adviser for room assignments and examination permits.',
            ),
            (
                'Science Fair Registration Now Open',
                'Events',
                False,
                date(2026, 8, 17),
                'Calling all aspiring researchers and innovators! Registration for the annual ChiChaCho Academy Science & Innovation Fair is now open.\n\n'
                'Students may join individually or in teams of up to three members under any of the following tracks: Renewable Energy, Applied Robotics, Environmental Science, and Health Technology.\n\n'
                'Submit your project abstract to Dr. Okonkwo (Lab 3) or Ms. Park (Comp Lab 1) on or before September 4, 2026. Winning projects will represent the academy at the Regional Science Expo.',
            ),
            (
                'Library Extended Hours — Exam Week',
                'Facility',
                False,
                date(2026, 8, 15),
                'To support students preparing for the upcoming midterm examinations, the ChiChaCho Academy Main Library will operate on extended hours from August 20 through August 28, 2026.\n\n'
                '• Monday – Friday: 7:00 AM – 7:30 PM\n'
                '• Saturday: 8:00 AM – 4:00 PM\n\n'
                'Quiet study carrels and group discussion rooms on the second floor can be reserved at the circulation desk. Please observe silence in all reading zones.',
            ),
            (
                'Scholarship Applications for SY 2026–2027',
                'Scholarship',
                True,
                date(2026, 8, 12),
                'Applications for the ChiChaCho Academic Excellence Grant and Financial Assistance Program for School Year 2026–2027 are now open.\n\n'
                'Eligible students with a general average of 90% or higher and an attendance rate of at least 92% may apply for merit scholarships covering up to 100% of tuition fees.\n\n'
                'Required documents (report card, certificate of good moral character, and endorsement form) must be submitted to the Registrar Office by August 30, 2026.',
            ),
            (
                'Updated School Uniform Policy',
                'Policy',
                False,
                date(2026, 8, 10),
                'Beginning September 1, 2026, updated uniform guidelines will take effect across campus to ensure comfort and consistency during the rainy season.\n\n'
                '• Monday–Thursday: Official ChiChaCho Academy navy-and-white daily uniform with school ID lanyard.\n'
                '• Friday / P.E. Days: Approved ChiChaCho P.E. uniform and athletic shoes.\n'
                '• Navy or plain white jackets may be worn during inclement weather.\n\n'
                'Thank you for upholding the standards of ChiChaCho Academy.',
            ),
        ]
        for title, cat, urgent, pdate, body in announcements_data:
            Announcement.objects.update_or_create(
                title=title,
                defaults={
                    'category': cat,
                    'is_urgent': urgent,
                    'posted_date': pdate,
                    'body': body,
                    'author': 'Admin Rivera',
                },
            )

        self.stdout.write(self.style.SUCCESS('Successfully seeded ChiChaCho Academy Portal data.'))
