from django.contrib import admin
from tasks.models import Staff, Task, Notification

admin.site.register(Staff)
admin.site.register(Task)
admin.site.register(Notification)

# Register your models here.
