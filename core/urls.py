from django.urls import path
from . import views

urlpatterns = [
    path('', views.login_view, name='login'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    path(
        'admin-dashboard/',
        views.admin_dashboard,
        name='admin_dashboard'
    ),

    path(
        'staff-dashboard/',
        views.staff_dashboard,
        name='staff_dashboard'
    ),

    path(
        'staff/',
        views.staff_list,
        name='staff_list'
    ),

    path(
        'staff/add/',
        views.add_staff,
        name='add_staff'
    ),

    path(
        'staff/edit/<int:staff_id>/',
        views.edit_staff,
        name='edit_staff'
    ),

    path(
        'staff/delete/<int:staff_id>/',
        views.delete_staff,
        name='delete_staff'
    ),
    path(
        'tasks/',
        views.task_list,
        name='task_list'
    ),

    path(
        'tasks/create/',
        views.create_task,
        name='create_task'
    ),

path(
    'tasks/edit/<int:task_id>/',
    views.edit_task,
    name='edit_task'
),

path(
    'tasks/delete/<int:task_id>/',
    views.delete_task,
    name='delete_task'
),

    path(
        'my-tasks/',
        views.my_tasks,
        name='my_tasks'
    ),

    path(
        'task/<int:task_id>/update-status/',
        views.update_task_status,
        name='update_task_status'
    ),

    path(
        'notifications/',
        views.notifications,
        name='notifications'
    ),

    path(
        'reports/',
        views.reports,
        name='reports'
    ),

    path(
    'check-deadlines/',
    views.check_deadline_notifications,
    name='check_deadline_notifications'
    ),
]