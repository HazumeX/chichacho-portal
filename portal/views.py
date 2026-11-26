import csv
from datetime import date
from functools import wraps

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.db.models import Q
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .models import Announcement, GradeRecord, ScheduleItem, StudentProfile, Subject


def student_required(view_func):
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('student_login')
        if not hasattr(request.user, 'student_profile'):
            if request.user.is_staff:
                return redirect('admin_dashboard')
            return redirect('student_login')
        return view_func(request, *args, **kwargs)
    return _wrapped


def admin_required(view_func):
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.is_staff:
            return redirect('admin_login')
        return view_func(request, *args, **kwargs)
    return _wrapped


def welcome(request):
    return render(request, 'portal/welcome.html')


def portal_logout(request):
    logout(request)
    return redirect('welcome')


def student_login(request):
    if request.user.is_authenticated and hasattr(request.user, 'student_profile'):
        return redirect('student_dashboard')

    error = None
    email_val = 'sofia.reyes@chichacho.edu.ph'
    if request.method == 'POST':
        email_val = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        remember = request.POST.get('remember') == 'on'

        user = authenticate(request, username=email_val, password=password)
        if user is None:
            # Try looking up by email field
            matched = User.objects.filter(email__iexact=email_val).first()
            if matched:
                user = authenticate(request, username=matched.username, password=password)

        if user is not None and hasattr(user, 'student_profile'):
            login(request, user)
            if not remember:
                request.session.set_expiry(0)
            return redirect('student_dashboard')
        elif user is not None and user.is_staff:
            error = 'This is an administrator account. Please sign in through the Admin Portal.'
        else:
            error = 'Invalid email address or password. Try sofia.reyes@chichacho.edu.ph / password123.'

    return render(request, 'portal/auth_student_login.html', {
        'error': error,
        'email_val': email_val,
        'enrolled_count': StudentProfile.objects.count(),
        'subjects_count': Subject.objects.count(),
    })


def student_signup(request):
    step = int(request.POST.get('step', request.GET.get('step', 1)))
    if step not in (1, 2, 3):
        step = 1

    form_data = request.session.get('signup_data', {
        'first_name': '',
        'last_name': '',
        'lrn': '',
        'email': '',
        'phone': '',
        'section': '10-A',
    })
    error = None

    if request.method == 'POST':
        action = request.POST.get('action', 'next')
        if action == 'back':
            step = 1
        elif step == 1:
            first_name = request.POST.get('first_name', '').strip()
            last_name = request.POST.get('last_name', '').strip()
            lrn = request.POST.get('lrn', '').strip()
            email = request.POST.get('email', '').strip().lower()
            phone = request.POST.get('phone', '').strip()
            section = request.POST.get('section', '10-A').strip() or '10-A'

            form_data = {
                'first_name': first_name,
                'last_name': last_name,
                'lrn': lrn,
                'email': email,
                'phone': phone,
                'section': section,
            }
            request.session['signup_data'] = form_data

            if not first_name or not last_name or not email:
                error = 'Please fill in your First Name, Last Name, and Email Address.'
            elif User.objects.filter(Q(username__iexact=email) | Q(email__iexact=email)).exists():
                error = 'An account with this email address already exists. Please sign in instead.'
            else:
                step = 2

        elif step == 2:
            password = request.POST.get('password', '')
            confirm_password = request.POST.get('confirm_password', '')
            if len(password) < 8:
                error = 'Password must be at least 8 characters long.'
            elif password != confirm_password:
                error = 'Passwords do not match. Please try again.'
            elif not form_data.get('email'):
                step = 1
                error = 'Please complete Step 1 first.'
            else:
                email = form_data['email']
                user = User.objects.create_user(
                    username=email,
                    email=email,
                    password=password,
                    first_name=form_data['first_name'],
                    last_name=form_data['last_name'],
                )
                next_num = StudentProfile.objects.count() + 1
                sid = f'2026-{next_num:04d}'
                while StudentProfile.objects.filter(student_id=sid).exists():
                    next_num += 1
                    sid = f'2026-{next_num:04d}'

                section = form_data.get('section', '10-A')
                grade_lvl = f'Grade {section.split("-")[0]}' if '-' in section else 'Grade 10'
                profile = StudentProfile.objects.create(
                    user=user,
                    student_id=sid,
                    lrn=form_data.get('lrn', ''),
                    phone=form_data.get('phone', ''),
                    grade_level=grade_lvl,
                    section=section,
                    attendance_rate=100,
                    status=StudentProfile.STATUS_ACTIVE,
                    class_rank=next_num,
                )
                # Assign initial starter subjects so dashboard is immediately populated
                for subj in Subject.objects.all()[:5]:
                    GradeRecord.objects.get_or_create(
                        student=profile,
                        subject=subj,
                        defaults={'q1': 88, 'q2': 89, 'q3': 90, 'q4': 90, 'status': subj.status},
                    )

                request.session.pop('signup_data', None)
                request.session['activated_student_email'] = email
                request.session['activated_student_id'] = sid
                step = 3

    return render(request, 'portal/auth_student_signup.html', {
        'step': step,
        'form_data': form_data,
        'error': error,
        'activated_email': request.session.get('activated_student_email', ''),
        'activated_id': request.session.get('activated_student_id', ''),
    })


def admin_login(request):
    if request.user.is_authenticated and request.user.is_staff:
        return redirect('admin_dashboard')

    error = None
    email_val = 'admin@chichacho.edu.ph'
    if request.method == 'POST':
        email_val = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        remember = request.POST.get('remember') == 'on'

        user = authenticate(request, username=email_val, password=password)
        if user is None:
            matched = User.objects.filter(email__iexact=email_val).first()
            if matched:
                user = authenticate(request, username=matched.username, password=password)

        if user is not None and user.is_staff:
            login(request, user)
            if not remember:
                request.session.set_expiry(0)
            return redirect('admin_dashboard')
        elif user is not None:
            error = 'This account does not have administrator privileges. Use the Student Portal instead.'
        else:
            error = 'Invalid administrator credentials. Try admin@chichacho.edu.ph / password123.'

    students = list(StudentProfile.objects.all())
    avg_attendance = round(sum(s.attendance_rate for s in students) / len(students), 1) if students else 0
    return render(request, 'portal/auth_admin_login.html', {
        'error': error,
        'email_val': email_val,
        'student_count': len(students),
        'avg_attendance': avg_attendance,
    })


# -------------------------
# STUDENT PORTAL VIEWS
# -------------------------

@student_required
def student_dashboard(request):
    student = request.user.student_profile
    grades = list(student.grades.select_related('subject').all())
    overview_grades = grades[:5]
    today_schedule = list(ScheduleItem.objects.filter(day='Monday', section='10-A'))
    latest_announcements = list(Announcement.objects.all()[:3])

    highest_subject = max(grades, key=lambda g: g.average) if grades else None
    lowest_subject = min(grades, key=lambda g: g.average) if grades else None
    passing_count = sum(1 for g in grades if g.passed)

    return render(request, 'portal/student_dashboard.html', {
        'active_nav': 'dashboard',
        'student': student,
        'grades': grades,
        'overview_grades': overview_grades,
        'today_schedule': today_schedule,
        'latest_announcements': latest_announcements,
        'highest_subject': highest_subject,
        'lowest_subject': lowest_subject,
        'passing_count': passing_count,
        'total_classmates': 42,
    })


@student_required
def student_schedule(request):
    student = request.user.student_profile
    days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']
    selected_day = request.GET.get('day', 'Monday')
    if selected_day not in days:
        selected_day = 'Monday'

    items = list(ScheduleItem.objects.filter(day=selected_day, section='10-A'))
    return render(request, 'portal/student_schedule.html', {
        'active_nav': 'schedule',
        'student': student,
        'days': days,
        'selected_day': selected_day,
        'items': items,
        'subjects_per_day': len(items),
        'school_hours': '6.5 hrs',
        'break_count': '3 breaks',
    })


@student_required
def student_grades(request):
    student = request.user.student_profile
    grades = list(student.grades.select_related('subject').all())

    def quarter_avg(attr):
        if not grades:
            return 0
        return round(sum(getattr(g, attr) for g in grades) / len(grades))

    def rating_label(score):
        if score >= 90:
            return 'Excellent'
        if score >= 85:
            return 'Very Good'
        if score >= 80:
            return 'Good'
        return 'Needs Improvement'

    quarters = []
    for idx, attr in enumerate(('q1', 'q2', 'q3', 'q4'), start=1):
        val = quarter_avg(attr)
        quarters.append({
            'label': f'Q{idx}',
            'average': val,
            'rating': rating_label(val),
        })

    return render(request, 'portal/student_grades.html', {
        'active_nav': 'grades',
        'student': student,
        'grades': grades,
        'quarters': quarters,
    })


@student_required
def student_announcements(request):
    student = request.user.student_profile
    announcements = list(Announcement.objects.all())
    selected_id = request.GET.get('selected')
    selected = None
    if selected_id and selected_id.isdigit():
        selected = next((a for a in announcements if a.id == int(selected_id)), None)

    return render(request, 'portal/student_announcements.html', {
        'active_nav': 'announcements',
        'student': student,
        'announcements': announcements,
        'selected': selected,
    })


# -------------------------
# ADMIN PORTAL VIEWS
# -------------------------

@admin_required
def admin_dashboard(request):
    students = list(StudentProfile.objects.select_related('user').prefetch_related('grades').all())
    subjects = list(Subject.objects.prefetch_related('grades').all())
    announcements_count = Announcement.objects.count()

    total_students = len(students)
    active_count = sum(1 for s in students if s.status == StudentProfile.STATUS_ACTIVE)
    probation_count = sum(1 for s in students if s.status == StudentProfile.STATUS_PROBATION)
    at_risk_count = sum(1 for s in students if s.status == StudentProfile.STATUS_AT_RISK)
    avg_attendance = round(sum(s.attendance_rate for s in students) / total_students) if total_students else 0
    avg_gpa = round(sum(s.gpa for s in students) / total_students) if total_students else 0
    submitted_subjects = sum(1 for subj in subjects if subj.status == Subject.STATUS_SUBMITTED)

    return render(request, 'portal/admin_dashboard.html', {
        'active_nav': 'dashboard',
        'students': students[:6],
        'total_students': total_students,
        'active_count': active_count,
        'probation_count': probation_count,
        'at_risk_count': at_risk_count,
        'avg_attendance': avg_attendance,
        'avg_gpa': avg_gpa,
        'subjects': subjects,
        'submitted_subjects': submitted_subjects,
        'announcements_count': announcements_count,
    })


@admin_required
def admin_students(request):
    q = request.GET.get('q', '').strip()
    status_filter = request.GET.get('status', 'All').strip()

    qs = StudentProfile.objects.select_related('user').prefetch_related('grades').all()
    total_enrolled = qs.count()

    if status_filter in (StudentProfile.STATUS_ACTIVE, StudentProfile.STATUS_PROBATION, StudentProfile.STATUS_AT_RISK):
        qs = qs.filter(status=status_filter)
    else:
        status_filter = 'All'

    if q:
        qs = qs.filter(
            Q(user__first_name__icontains=q)
            | Q(user__last_name__icontains=q)
            | Q(student_id__icontains=q)
            | Q(section__icontains=q)
        )

    return render(request, 'portal/admin_students.html', {
        'active_nav': 'students',
        'students': list(qs),
        'total_enrolled': total_enrolled,
        'q': q,
        'status_filter': status_filter,
        'status_options': ['All', 'Active', 'Probation', 'At Risk'],
    })


@admin_required
def admin_student_detail_api(request, student_pk):
    student = get_object_or_404(
        StudentProfile.objects.select_related('user').prefetch_related('grades__subject'),
        pk=student_pk,
    )
    grades_payload = [
        {
            'subject': g.subject.name,
            'teacher': g.subject.teacher,
            'score': g.average,
            'letter_grade': g.letter_grade,
            'status': g.status,
            'color_class': g.avg_color,
        }
        for g in student.grades.all()
    ]
    avg_score = round(sum(item['score'] for item in grades_payload) / len(grades_payload)) if grades_payload else 0
    return JsonResponse({
        'id': student.pk,
        'full_name': student.full_name,
        'initials': student.initials,
        'student_id': student.student_id,
        'section': student.section,
        'email': student.user.email,
        'phone': student.phone,
        'status': student.status,
        'gpa': student.gpa,
        'attendance_rate': student.attendance_rate,
        'subjects_count': len(grades_payload),
        'avg_score': avg_score,
        'grades': grades_payload,
    })


@admin_required
@require_POST
def admin_update_student_status(request, student_pk):
    student = get_object_or_404(StudentProfile, pk=student_pk)
    new_status = request.POST.get('status', '')
    if new_status in (StudentProfile.STATUS_ACTIVE, StudentProfile.STATUS_PROBATION, StudentProfile.STATUS_AT_RISK):
        student.status = new_status
        student.save(update_fields=['status'])
        messages.success(request, f'Updated {student.full_name} status to {new_status}.')
    return redirect('admin_students')


@admin_required
def admin_grades(request):
    subjects = list(Subject.objects.prefetch_related('grades__student__user').all())
    total_subjects = len(subjects)
    submitted_count = sum(1 for s in subjects if s.status == Subject.STATUS_SUBMITTED)
    pending_count = sum(1 for s in subjects if s.status == Subject.STATUS_PENDING)

    return render(request, 'portal/admin_grades.html', {
        'active_nav': 'grades',
        'subjects': subjects,
        'total_subjects': total_subjects,
        'submitted_count': submitted_count,
        'pending_count': pending_count,
        'all_sections': ['10-A', '10-B', '10-C', '11-A', '11-B', '11-C'],
    })


@admin_required
@require_POST
def admin_add_grade(request):
    name = request.POST.get('subject_name', '').strip()
    teacher = request.POST.get('teacher', '').strip()
    sections = request.POST.getlist('sections')
    class_avg_raw = request.POST.get('class_avg', '').strip()
    status = request.POST.get('status', Subject.STATUS_PENDING)

    if not name or not teacher:
        messages.error(request, 'Subject name and Teacher are required.')
        return redirect('admin_grades')

    sections_str = ', '.join(sections) if sections else '10-A'
    if status not in (Subject.STATUS_SUBMITTED, Subject.STATUS_PENDING):
        status = Subject.STATUS_PENDING

    try:
        class_avg = max(50, min(100, int(class_avg_raw))) if class_avg_raw else 85
    except ValueError:
        class_avg = 85

    subject, created = Subject.objects.update_or_create(
        name=name,
        defaults={
            'teacher': teacher,
            'sections': sections_str,
            'status': status,
            'manual_class_avg': class_avg,
        },
    )

    # Seed grade records for enrolled students in the selected sections if none exist yet
    if created:
        matching_students = StudentProfile.objects.filter(section__in=sections) if sections else StudentProfile.objects.all()[:3]
        for idx, student in enumerate(matching_students):
            offset = (idx % 5) - 2
            score = max(60, min(99, class_avg + offset * 2))
            GradeRecord.objects.get_or_create(
                student=student,
                subject=subject,
                defaults={
                    'q1': max(60, score - 1),
                    'q2': score,
                    'q3': min(100, score + 1),
                    'q4': score,
                    'status': status,
                },
            )
        messages.success(request, f'Added "{subject.name}" ({teacher}) to Grade Management.')
    else:
        messages.success(request, f'Updated "{subject.name}" grade details.')

    return redirect('admin_grades')


@admin_required
def admin_subject_detail_api(request, subject_pk):
    subject = get_object_or_404(
        Subject.objects.prefetch_related('grades__student__user'),
        pk=subject_pk,
    )
    section_filter = request.GET.get('section', 'All').strip()
    records = list(subject.grades.select_related('student__user').all())

    if section_filter and section_filter != 'All':
        filtered = [r for r in records if r.student.section == section_filter]
    else:
        filtered = records

    rows = [
        {
            'student_name': r.student.full_name,
            'initials': r.student.initials,
            'section': r.student.section,
            'score': r.average,
            'letter_grade': r.letter_grade,
            'passed': r.passed,
            'color_class': r.avg_color,
        }
        for r in filtered
    ]

    scores = [r['score'] for r in rows]
    class_avg = round(sum(scores) / len(scores)) if scores else (subject.manual_class_avg or 0)
    highest = max(scores) if scores else class_avg
    lowest = min(scores) if scores else class_avg

    available_sections = sorted(
        set(subject.section_list) | {r.student.section for r in records if r.student.section}
    )

    return JsonResponse({
        'id': subject.pk,
        'name': subject.name,
        'teacher': subject.teacher,
        'sections': available_sections,
        'status': subject.status,
        'class_avg': class_avg,
        'highest': highest,
        'lowest': lowest,
        'student_count': len(rows),
        'rows': rows,
    })


@admin_required
@require_POST
def admin_toggle_subject_status(request, subject_pk):
    subject = get_object_or_404(Subject, pk=subject_pk)
    new_status = Subject.STATUS_PENDING if subject.status == Subject.STATUS_SUBMITTED else Subject.STATUS_SUBMITTED
    subject.status = new_status
    subject.save(update_fields=['status'])
    subject.grades.update(status=new_status)
    messages.success(request, f'Marked {subject.name} as {new_status}.')
    return redirect('admin_grades')


@admin_required
def admin_export_grades(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="chichacho_grade_report.csv"'
    writer = csv.writer(response)
    writer.writerow(['Subject', 'Teacher', 'Sections', 'Class Average (%)', 'Status', 'Students Tracked'])
    for subj in Subject.objects.prefetch_related('grades').all():
        writer.writerow([
            subj.name,
            subj.teacher,
            subj.sections,
            subj.class_average,
            subj.status,
            subj.student_count,
        ])
    return response


@admin_required
def admin_announcements(request):
    announcements = list(Announcement.objects.all())
    selected_id = request.GET.get('selected')
    selected = None
    if selected_id and selected_id.isdigit():
        selected = next((a for a in announcements if a.id == int(selected_id)), None)

    return render(request, 'portal/admin_announcements.html', {
        'active_nav': 'announcements',
        'announcements': announcements,
        'selected': selected,
        'categories': [c[0] for c in Announcement.CATEGORY_CHOICES],
    })


@admin_required
@require_POST
def admin_create_announcement(request):
    title = request.POST.get('title', '').strip()
    category = request.POST.get('category', 'Academic')
    is_urgent = request.POST.get('is_urgent') == 'on'
    body = request.POST.get('body', '').strip()

    if not title or not body:
        messages.error(request, 'Title and message body are required.')
        return redirect('admin_announcements')

    author_name = f'{request.user.first_name} {request.user.last_name}'.strip() or 'Admin Rivera'
    ann = Announcement.objects.create(
        title=title,
        category=category,
        is_urgent=is_urgent,
        body=body,
        author=author_name,
        posted_date=date.today(),
    )
    messages.success(request, f'Published announcement "{ann.title}".')
    return redirect(f'/admin-portal/announcements/?selected={ann.id}')


@admin_required
@require_POST
def admin_delete_announcement(request, announcement_pk):
    ann = get_object_or_404(Announcement, pk=announcement_pk)
    title = ann.title
    ann.delete()
    messages.success(request, f'Deleted announcement "{title}".')
    return redirect('admin_announcements')
