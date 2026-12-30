from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from tasks.models import Staff, Task, Notification
from django.contrib.auth.models import User
from django.contrib.auth.hashers import make_password
from django.shortcuts import get_object_or_404
from .forms import StaffForm
from datetime import timedelta

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)

            if user.is_staff:
                return redirect('admin_dashboard')
            else:
                return redirect('staff_dashboard')

        return render(request, 'registration/login.html', {
            'error': 'Invalid username or password'
        })

    return render(request, 'registration/login.html')


@login_required
def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def admin_dashboard(request):
    if not request.user.is_staff:
        return redirect('staff_dashboard')

    total_staff = Staff.objects.count()
    total_tasks = Task.objects.count()

    pending_tasks = Task.objects.filter(status='Pending').count()

    in_progress_tasks = Task.objects.filter(
        status='In-Progress'
    ).count()

    completed_tasks = Task.objects.filter(
        status='Completed'
    ).count()

    overdue_tasks = Task.objects.filter(
        deadline__lt=timezone.now()
    ).exclude(
        status='Completed'
    ).count()

    recent_tasks = Task.objects.select_related(
        'assigned_to'
    ).order_by('-created_at')[:5]

    context = {
        'total_staff': total_staff,
        'total_tasks': total_tasks,
        'pending_tasks': pending_tasks,
        'in_progress_tasks': in_progress_tasks,
        'completed_tasks': completed_tasks,
        'overdue_tasks': overdue_tasks,
        'recent_tasks': recent_tasks,
    }

    return render(
        request,
        'admin/dashboard.html',
        context
    )


@login_required
def staff_dashboard(request):
    if request.user.is_staff:
        return redirect('admin_dashboard')

    return render(request, 'staff/dashboard.html')

@login_required
def staff_list(request):

    if not request.user.is_staff:
        return redirect('staff_dashboard')

    staff_members = Staff.objects.select_related('user').all()

    return render(
        request,
        'admin/staff_list.html',
        {
            'staff_members': staff_members
        }
    )

@login_required
def add_staff(request):

    if not request.user.is_staff:
        return redirect('staff_dashboard')

    if request.method == 'POST':

        username = request.POST.get('username')
        password = request.POST.get('password')

        name = request.POST.get('name')
        department = request.POST.get('department')
        designation = request.POST.get('designation')
        phone = request.POST.get('phone')
        email = request.POST.get('email')

        user = User.objects.create_user(
            username=username,
            password=password
        )

        Staff.objects.create(
            user=user,
            name=name,
            department=department,
            designation=designation,
            phone=phone,
            email=email
        )

        return redirect('staff_list')

    return render(
        request,
        'admin/add_staff.html'
    )

@login_required
def edit_staff(request, staff_id):

    if not request.user.is_staff:
        return redirect('staff_dashboard')

    staff = get_object_or_404(
        Staff,
        id=staff_id
    )

    if request.method == 'POST':

        staff.name = request.POST.get('name')
        staff.department = request.POST.get('department')
        staff.designation = request.POST.get('designation')
        staff.phone = request.POST.get('phone')
        staff.email = request.POST.get('email')

        staff.save()

        return redirect('staff_list')

    return render(
        request,
        'admin/edit_staff.html',
        {
            'staff': staff
        }
    )

@login_required
def delete_staff(request, staff_id):

    if not request.user.is_staff:
        return redirect('staff_dashboard')

    staff = get_object_or_404(
        Staff,
        id=staff_id
    )

    if request.method == 'POST':
        staff.user.delete()

    return redirect('staff_list')


@login_required
def create_task(request):

    if not request.user.is_staff:
        return redirect('staff_dashboard')

    staff_members = Staff.objects.all()

    if request.method == 'POST':

        title = request.POST.get('title')
        description = request.POST.get('description')
        assigned_to_id = request.POST.get('assigned_to')
        priority = request.POST.get('priority')
        deadline = request.POST.get('deadline')

        assigned_staff = get_object_or_404(
            Staff,
            id=assigned_to_id
        )

        task = Task.objects.create(
            title=title,
            description=description,
            assigned_to=assigned_staff,
            created_by=request.user,
            priority=priority,
            deadline=deadline,
            status='Pending'
        )

        Notification.objects.create(
            user=assigned_staff.user,
            task=task,
            message=f'New task assigned to you: {task.title}'
        )

        return redirect('task_list')

    return render(
        request,
        'admin/create_task.html',
        {
            'staff_members': staff_members
        }
    )

@login_required
def edit_task(request, task_id):

    if not request.user.is_staff:
        return redirect('staff_dashboard')

    task = get_object_or_404(
        Task,
        id=task_id
    )

    staff_members = Staff.objects.all()

    if request.method == 'POST':

        task.title = request.POST.get('title')
        task.description = request.POST.get('description')
        task.assigned_to_id = request.POST.get('assigned_to')
        task.priority = request.POST.get('priority')
        task.status = request.POST.get('status')
        task.deadline = request.POST.get('deadline')

        task.save()

        return redirect('task_list')

    return render(
        request,
        'admin/edit_task.html',
        {
            'task': task,
            'staff_members': staff_members
        }
    )

@login_required
def delete_task(request, task_id):

    if not request.user.is_staff:
        return redirect('staff_dashboard')

    task = get_object_or_404(
        Task,
        id=task_id
    )

    if request.method == 'POST':
        task.delete()
        return redirect('task_list')

    return render(
        request,
        'admin/delete_task.html',
        {
            'task': task
        }
    )

@login_required
def task_list(request):

    if not request.user.is_staff:
        return redirect('staff_dashboard')

    tasks = Task.objects.select_related(
        'assigned_to',
        'created_by'
    ).order_by('-created_at')

    # Search
    search = request.GET.get('search', '')

    if search:
        tasks = tasks.filter(
            title__icontains=search
        )

    # Status filter
    status = request.GET.get('status', '')

    if status:
        tasks = tasks.filter(
            status=status
        )

    # Priority filter
    priority = request.GET.get('priority', '')

    if priority:
        tasks = tasks.filter(
            priority=priority
        )

    # Staff filter
    staff_id = request.GET.get('staff', '')

    if staff_id:
        tasks = tasks.filter(
            assigned_to_id=staff_id
        )

    staff_members = Staff.objects.all()

    current_time = timezone.now()

    return render(
        request,
        'admin/task_list.html',
        {
            'tasks': tasks,
            'staff_members': staff_members,
            'now': current_time,
            'search': search,
            'selected_status': status,
            'selected_priority': priority,
            'selected_staff': staff_id,
        }
    )

@login_required
def my_tasks(request):

    if request.user.is_staff:
        return redirect('admin_dashboard')

    staff = Staff.objects.filter(user=request.user).first()
    tasks = (
        Task.objects.filter(assigned_to=staff).order_by('deadline')
        if staff
        else Task.objects.none()
    )

    current_time = timezone.now()

    return render(
        request,
        'staff/my_tasks.html',
        {
            'tasks': tasks,
            'now': current_time,
            'staff_profile_missing': staff is None,
        }
    )
@login_required
def update_task_status(request, task_id):

    if request.user.is_staff:
        return redirect('admin_dashboard')

    staff = get_object_or_404(
        Staff,
        user=request.user
    )

    task = get_object_or_404(
        Task,
        id=task_id,
        assigned_to=staff
    )

    if request.method == 'POST':

        new_status = request.POST.get('status')

        if new_status in [
            'Pending',
            'In-Progress',
            'Completed'
        ]:
            task.status = new_status
            task.save()

    return redirect('my_tasks')

@login_required
def notifications(request):

    if request.user.is_staff:
        user_notifications = Notification.objects.all().order_by('-created_at')
    else:
        user_notifications = Notification.objects.filter(
            user=request.user
        ).order_by('-created_at')

    return render(
        request,
        'staff/notifications.html',
        {
            'notifications': user_notifications
        }
    )

@login_required
def reports(request):

    if not request.user.is_staff:
        return redirect('staff_dashboard')

    total_tasks = Task.objects.count()

    completed_tasks = Task.objects.filter(
        status='Completed'
    ).count()

    pending_tasks = Task.objects.filter(
        status='Pending'
    ).count()

    in_progress_tasks = Task.objects.filter(
        status='In-Progress'
    ).count()

    overdue_tasks = Task.objects.filter(
        deadline__lt=timezone.now()
    ).exclude(
        status='Completed'
    ).count()

    staff_members = Staff.objects.all()

    staff_performance = []

    for staff in staff_members:

        assigned = Task.objects.filter(
            assigned_to=staff
        ).count()

        completed = Task.objects.filter(
            assigned_to=staff,
            status='Completed'
        ).count()

        pending = Task.objects.filter(
            assigned_to=staff,
            status='Pending'
        ).count()

        in_progress = Task.objects.filter(
            assigned_to=staff,
            status='In-Progress'
        ).count()

        staff_performance.append({
            'staff': staff,
            'assigned': assigned,
            'completed': completed,
            'pending': pending,
            'in_progress': in_progress,
        })

    context = {
        'total_tasks': total_tasks,
        'completed_tasks': completed_tasks,
        'pending_tasks': pending_tasks,
        'in_progress_tasks': in_progress_tasks,
        'overdue_tasks': overdue_tasks,
        'staff_performance': staff_performance,
    }

    return render(
        request,
        'admin/reports.html',
        context
    )

@login_required
def check_deadline_notifications(request):

    if request.user.is_staff:
        return redirect('admin_dashboard')

    staff = get_object_or_404(
        Staff,
        user=request.user
    )

    tasks = Task.objects.filter(
        assigned_to=staff
    ).exclude(
        status='Completed'
    )

    current_time = timezone.now()

    for task in tasks:

        # Overdue notification
        if task.deadline < current_time:

            overdue_message = f'Task "{task.title}" is overdue.'

            existing = Notification.objects.filter(
                user=request.user,
                task=task,
                message=overdue_message
            ).exists()

            if not existing:
                Notification.objects.create(
                    user=request.user,
                    task=task,
                    message=overdue_message
                )

        # Deadline within 24 hours
        elif task.deadline <= current_time + timedelta(hours=24):

            reminder_message = (
                f'Reminder: Task "{task.title}" '
                f'deadline is within 24 hours.'
            )

            existing = Notification.objects.filter(
                user=request.user,
                task=task,
                message=reminder_message
            ).exists()

            if not existing:
                Notification.objects.create(
                    user=request.user,
                    task=task,
                    message=reminder_message
                )

    return redirect('notifications')