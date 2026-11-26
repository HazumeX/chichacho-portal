from django.contrib.auth.models import User
from django.db import models


class StudentProfile(models.Model):
    STATUS_ACTIVE = 'Active'
    STATUS_PROBATION = 'Probation'
    STATUS_AT_RISK = 'At Risk'
    STATUS_CHOICES = [
        (STATUS_ACTIVE, 'Active'),
        (STATUS_PROBATION, 'Probation'),
        (STATUS_AT_RISK, 'At Risk'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='student_profile')
    student_id = models.CharField(max_length=20, unique=True)
    lrn = models.CharField(max_length=20, blank=True)
    phone = models.CharField(max_length=30, blank=True)
    grade_level = models.CharField(max_length=20, default='Grade 10')
    section = models.CharField(max_length=20, default='10-A')
    attendance_rate = models.PositiveSmallIntegerField(default=95)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_ACTIVE)
    class_rank = models.PositiveSmallIntegerField(default=1)

    class Meta:
        ordering = ['student_id']

    def __str__(self):
        return f'{self.full_name} ({self.student_id})'

    @property
    def full_name(self):
        name = f'{self.user.first_name} {self.user.last_name}'.strip()
        return name or self.user.username

    @property
    def initials(self):
        parts = self.full_name.split()
        if len(parts) >= 2:
            return f'{parts[0][0]}{parts[-1][0]}'.upper()
        return self.full_name[:2].upper()

    @property
    def section_display(self):
        if '-' in self.section:
            grade, sec = self.section.split('-', 1)
            return f'Grade {grade} - Section {sec}'
        return f'{self.grade_level} - {self.section}'

    @property
    def gpa(self):
        records = list(self.grades.all())
        if not records:
            return 0
        return round(sum(r.average for r in records) / len(records))

    @property
    def subject_count(self):
        return self.grades.count()

    @property
    def gpa_color_class(self):
        val = self.gpa
        if val >= 90:
            return 'score-green'
        if val >= 80:
            return 'score-blue'
        if val >= 75:
            return 'score-orange'
        return 'score-red'

    @property
    def attendance_color_class(self):
        val = self.attendance_rate
        if val >= 90:
            return 'score-green'
        if val >= 80:
            return 'score-blue'
        if val >= 75:
            return 'score-orange'
        return 'score-red'


class Subject(models.Model):
    STATUS_SUBMITTED = 'Submitted'
    STATUS_PENDING = 'Pending'
    STATUS_CHOICES = [
        (STATUS_SUBMITTED, 'Submitted'),
        (STATUS_PENDING, 'Pending'),
    ]

    name = models.CharField(max_length=100, unique=True)
    teacher = models.CharField(max_length=100)
    sections = models.CharField(max_length=120, default='10-A, 10-B, 11-A')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_SUBMITTED)
    manual_class_avg = models.PositiveSmallIntegerField(null=True, blank=True)

    class Meta:
        ordering = ['id']

    def __str__(self):
        return self.name

    @property
    def section_list(self):
        return [s.strip() for s in self.sections.split(',') if s.strip()]

    @property
    def class_average(self):
        records = list(self.grades.all())
        if records:
            return round(sum(r.average for r in records) / len(records))
        return self.manual_class_avg or 0

    @property
    def highest_score(self):
        records = list(self.grades.all())
        if records:
            return max(r.average for r in records)
        return self.manual_class_avg or 0

    @property
    def lowest_score(self):
        records = list(self.grades.all())
        if records:
            return min(r.average for r in records)
        return self.manual_class_avg or 0

    @property
    def student_count(self):
        return self.grades.count()

    @property
    def avg_color_class(self):
        val = self.class_average
        if val >= 90:
            return 'score-green'
        if val >= 80:
            return 'score-blue'
        if val >= 75:
            return 'score-orange'
        return 'score-red'


class GradeRecord(models.Model):
    STATUS_SUBMITTED = 'Submitted'
    STATUS_PENDING = 'Pending'
    STATUS_CHOICES = [
        (STATUS_SUBMITTED, 'Submitted'),
        (STATUS_PENDING, 'Pending'),
    ]

    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='grades')
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='grades')
    q1 = models.PositiveSmallIntegerField(default=85)
    q2 = models.PositiveSmallIntegerField(default=85)
    q3 = models.PositiveSmallIntegerField(default=85)
    q4 = models.PositiveSmallIntegerField(default=85)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_SUBMITTED)

    class Meta:
        unique_together = ('student', 'subject')
        ordering = ['subject__id', 'student__student_id']

    def __str__(self):
        return f'{self.student.full_name} - {self.subject.name}: {self.average}%'

    @property
    def average(self):
        return round((self.q1 + self.q2 + self.q3 + self.q4) / 4)

    @property
    def letter_grade(self):
        avg = self.average
        if avg >= 95:
            return 'A+'
        if avg >= 90:
            return 'A'
        if avg >= 85:
            return 'B+'
        if avg >= 80:
            return 'B'
        if avg >= 75:
            return 'C+'
        if avg >= 70:
            return 'C'
        return 'D'

    @property
    def passed(self):
        return self.average >= 75

    @staticmethod
    def color_for_score(val):
        if val >= 90:
            return 'score-green'
        if val >= 80:
            return 'score-blue'
        if val >= 75:
            return 'score-orange'
        return 'score-red'

    @property
    def q1_color(self):
        return self.color_for_score(self.q1)

    @property
    def q2_color(self):
        return self.color_for_score(self.q2)

    @property
    def q3_color(self):
        return self.color_for_score(self.q3)

    @property
    def q4_color(self):
        return self.color_for_score(self.q4)

    @property
    def avg_color(self):
        return self.color_for_score(self.average)


class ScheduleItem(models.Model):
    DAY_CHOICES = [
        ('Monday', 'Monday'),
        ('Tuesday', 'Tuesday'),
        ('Wednesday', 'Wednesday'),
        ('Thursday', 'Thursday'),
        ('Friday', 'Friday'),
    ]

    day = models.CharField(max_length=15, choices=DAY_CHOICES)
    start_time = models.CharField(max_length=10)
    end_time = models.CharField(max_length=10)
    order = models.PositiveSmallIntegerField(default=1)
    subject_name = models.CharField(max_length=100)
    teacher = models.CharField(max_length=100)
    room = models.CharField(max_length=40)
    section = models.CharField(max_length=20, default='10-A')
    is_current = models.BooleanField(default=False)

    class Meta:
        ordering = ['day', 'order']

    def __str__(self):
        return f'{self.day} {self.start_time}-{self.end_time} {self.subject_name}'

    @property
    def time_range(self):
        return f'{self.start_time}–{self.end_time}'


class Announcement(models.Model):
    CATEGORY_CHOICES = [
        ('Academic', 'Academic'),
        ('Events', 'Events'),
        ('Facility', 'Facility'),
        ('Scholarship', 'Scholarship'),
        ('Policy', 'Policy'),
    ]

    title = models.CharField(max_length=200)
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES, default='Academic')
    is_urgent = models.BooleanField(default=False)
    body = models.TextField()
    author = models.CharField(max_length=100, default='Admin Rivera')
    posted_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-posted_date', '-created_at']

    def __str__(self):
        return self.title
