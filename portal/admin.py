from django.contrib import admin
from .models import Announcement, GradeRecord, ScheduleItem, StudentProfile, Subject

admin.site.register(StudentProfile)
admin.site.register(Subject)
admin.site.register(GradeRecord)
admin.site.register(ScheduleItem)
admin.site.register(Announcement)
