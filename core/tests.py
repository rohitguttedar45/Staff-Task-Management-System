from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from tasks.models import Staff, Task


class MyTasksTests(TestCase):

    def test_missing_staff_profile_displays_helpful_message(self):
        user = User.objects.create_user(
            username='unlinked-user',
            password='test-password',
        )
        self.client.force_login(user)

        response = self.client.get(reverse('my_tasks'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            'Your account is not linked to a staff profile.',
        )
        self.assertTrue(response.context['staff_profile_missing'])

    def test_staff_profile_displays_assigned_tasks(self):
        user = User.objects.create_user(
            username='staff-user',
            password='test-password',
        )
        staff = Staff.objects.create(
            user=user,
            name='Staff User',
            department='IT',
            designation='Developer',
            phone='1234567890',
            email='staff@example.com',
        )
        task = Task.objects.create(
            title='Assigned task',
            description='Task description',
            assigned_to=staff,
            created_by=user,
            deadline=timezone.now(),
        )
        self.client.force_login(user)

        response = self.client.get(reverse('my_tasks'))

        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.context['staff_profile_missing'])
        self.assertEqual(list(response.context['tasks']), [task])
