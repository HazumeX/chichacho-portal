from django.urls import path
from . import views

urlpatterns = [
    path('', views.welcome, name='welcome'),
    path('logout/', views.portal_logout, name='portal_logout'),

    # Student Auth
    path('student/login/', views.student_login, name='student_login'),
    path('student/signup/', views.student_signup, name='student_signup'),

    # Student Portal
    path('student/dashboard/', views.student_dashboard, name='student_dashboard'),
    path('student/schedule/', views.student_schedule, name='student_schedule'),
    path('student/grades/', views.student_grades, name='student_grades'),
    path('student/announcements/', views.student_announcements, name='student_announcements'),

    # Admin Auth
    path('admin-portal/login/', views.admin_login, name='admin_login'),

    # Admin Portal
    path('admin-portal/dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin-portal/students/', views.admin_students, name='admin_students'),
    path('admin-portal/students/<int:student_pk>/status/', views.admin_update_student_status, name='admin_update_student_status'),
    path('admin-portal/api/students/<int:student_pk>/', views.admin_student_detail_api, name='admin_student_detail_api'),

    path('admin-portal/grades/', views.admin_grades, name='admin_grades'),
    path('admin-portal/grades/add/', views.admin_add_grade, name='admin_add_grade'),
    path('admin-portal/grades/export/', views.admin_export_grades, name='admin_export_grades'),
    path('admin-portal/api/subjects/<int:subject_pk>/', views.admin_subject_detail_api, name='admin_subject_detail_api'),
    path('admin-portal/subjects/<int:subject_pk>/toggle-status/', views.admin_toggle_subject_status, name='admin_toggle_subject_status'),

    path('admin-portal/announcements/', views.admin_announcements, name='admin_announcements'),
    path('admin-portal/announcements/create/', views.admin_create_announcement, name='admin_create_announcement'),
    path('admin-portal/announcements/<int:announcement_pk>/delete/', views.admin_delete_announcement, name='admin_delete_announcement'),
]
