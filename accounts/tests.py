from django.contrib.auth.models import User
from django.test import TestCase
from django.core import mail
from django.test.utils import override_settings
from django.urls import reverse
import re

from .models import UserProfile


class UserProfileSignalTests(TestCase):
    def test_new_user_creates_commuter_profile_by_default(self):
        user = User.objects.create_user(
            username='test-user',
            password='test-password',
        )

        profile = UserProfile.objects.get(user=user)
        self.assertEqual(profile.role, 'COMMUTER')


class AuthenticationTests(TestCase):
    def test_commuter_registration_creates_profile_and_commuter(self):
        response = self.client.post('/register/', {
            'username': 'newcommuter',
            'first_name': 'New',
            'last_name': 'Commuter',
            'email': 'new@example.com',
            'phone_number': '+250700000001',
            'password': 'StrongTestPass123!',
            'confirm_password': 'StrongTestPass123!',
        })

        self.assertRedirects(response, '/commuter/')
        user = User.objects.get(username='newcommuter')
        self.assertEqual(user.profile.role, 'COMMUTER')
        self.assertTrue(hasattr(user, 'commuter_profile'))

    def test_login_rejects_wrong_password(self):
        User.objects.create_user(username='member', password='StrongTestPass123!')
        response = self.client.post('/login/', {
            'username': 'member',
            'password': 'wrong',
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Please enter a correct')

    def test_admin_dashboard_requires_admin_role(self):
        user = User.objects.create_user(username='member', password='StrongTestPass123!')
        self.client.login(username='member', password='StrongTestPass123!')
        response = self.client.get('/admin-dashboard/')
        self.assertRedirects(response, '/')

    @override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend')
    def test_password_reset_email_link_changes_password(self):
        user = User.objects.create_user(
            username='reset-member',
            email='reset@example.com',
            password='OldStrongPass123!',
        )

        response = self.client.post(reverse('password_reset'), {'email': user.email})
        self.assertRedirects(response, reverse('password_reset_done'))
        self.assertEqual(len(mail.outbox), 1)

        reset_path = re.search(
            r'/password-reset/confirm/[\w-]+/[\w-]+/',
            mail.outbox[0].body,
        ).group(0)
        response = self.client.get(reset_path)
        if response.status_code == 302:
            reset_path = response.url
            response = self.client.get(reset_path)
        self.assertEqual(response.status_code, 200)

        response = self.client.post(reset_path, {
            'new_password1': 'NewStrongPass456!',
            'new_password2': 'NewStrongPass456!',
        })
        self.assertRedirects(response, reverse('password_reset_complete'))
        user.refresh_from_db()
        self.assertTrue(user.check_password('NewStrongPass456!'))

    def test_superuser_profile_uses_the_default_role_until_provisioned(self):
        user = User.objects.create_superuser(
            username='admin-user',
            email='admin@example.com',
            password='test-password',
        )

        profile = UserProfile.objects.get(user=user)
        self.assertEqual(profile.role, 'COMMUTER')
