from django.contrib.auth.models import User
from django.conf import settings
from django.core import mail
from django.test import TestCase, override_settings
from django.urls import reverse

from .authentication import create_profile
from .models import Profile


class AuthenticationViewsTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123',
            first_name='Test',
        )

    def test_user_profile_created_automatically(self):
        self.assertTrue(Profile.objects.filter(user=self.user).exists())

    def test_social_auth_pipeline_includes_profile_creation(self):
        pipeline = list(settings.SOCIAL_AUTH_PIPELINE)

        self.assertIn('account.authentication.create_profile', pipeline)
        self.assertEqual(
            pipeline.index('account.authentication.create_profile'),
            pipeline.index('social_core.pipeline.user.create_user') + 1,
        )

    def test_social_auth_create_profile_creates_missing_profile(self):
        Profile.objects.filter(user=self.user).delete()

        create_profile(backend=None, user=self.user)

        self.assertTrue(Profile.objects.filter(user=self.user).exists())

    def test_social_auth_create_profile_allows_missing_user(self):
        create_profile(backend=None, user=None)

        self.assertEqual(Profile.objects.filter(user=self.user).count(), 1)

    def test_dashboard_requires_login(self):
        response = self.client.get(reverse('dashboard'))

        self.assertRedirects(response, '/account/login/?next=/account/')

    def test_images_requires_login(self):
        response = self.client.get(reverse('images'))

        self.assertRedirects(response, '/account/login/?next=/account/images/')

    def test_people_requires_login(self):
        response = self.client.get(reverse('people'))

        self.assertRedirects(response, '/account/login/?next=/account/people/')

    def test_login_redirects_to_dashboard(self):
        response = self.client.post(
            reverse('login'),
            {'username': 'testuser', 'password': 'testpass123'},
        )

        self.assertRedirects(response, reverse('dashboard'))

    def test_login_accepts_email_address(self):
        self.user.email = 'test@example.com'
        self.user.save()

        response = self.client.post(
            reverse('login'),
            {'username': 'test@example.com', 'password': 'testpass123'},
        )

        self.assertRedirects(response, reverse('dashboard'))

    def test_login_page_contains_password_reset_link(self):
        response = self.client.get(reverse('login'))

        self.assertContains(response, reverse('password_reset'))

    def test_login_page_contains_google_social_auth_link(self):
        response = self.client.get(reverse('login'))

        self.assertContains(response, reverse('google_login'))

    @override_settings(
        SOCIAL_AUTH_GOOGLE_OAUTH2_KEY='',
        SOCIAL_AUTH_GOOGLE_OAUTH2_SECRET='',
    )
    def test_google_login_requires_oauth_credentials(self):
        response = self.client.get(reverse('google_login'), follow=True)

        self.assertRedirects(response, reverse('login'))
        self.assertContains(response, 'Google sign-in is not configured.')

    @override_settings(
        SOCIAL_AUTH_GOOGLE_OAUTH2_KEY='test-client-id',
        SOCIAL_AUTH_GOOGLE_OAUTH2_SECRET='test-client-secret',
    )
    def test_google_login_redirects_to_social_auth(self):
        response = self.client.get(reverse('google_login'))

        self.assertRedirects(
            response,
            reverse('social:begin', args=['google-oauth2']),
            fetch_redirect_response=False,
        )

    @override_settings(
        SOCIAL_AUTH_GOOGLE_OAUTH2_KEY='test-client-id',
        SOCIAL_AUTH_GOOGLE_OAUTH2_SECRET='test-client-secret',
    )
    def test_google_social_auth_redirect_includes_client_id(self):
        response = self.client.get(
            reverse('social:begin', args=['google-oauth2'])
        )

        self.assertEqual(response.status_code, 302)
        self.assertIn('client_id=test-client-id', response['Location'])

    def test_logout_uses_logged_out_template(self):
        self.client.login(username='testuser', password='testpass123')

        response = self.client.post(reverse('logout'))

        self.assertContains(response, 'You have been successfully logged out.')

    def test_password_change_requires_login(self):
        response = self.client.get(reverse('password_change'))

        self.assertRedirects(
            response,
            '/account/login/?next=/account/password-change/',
        )

    def test_password_change_redirects_to_done_page(self):
        self.client.login(username='testuser', password='testpass123')

        response = self.client.post(
            reverse('password_change'),
            {
                'old_password': 'testpass123',
                'new_password1': 'newstrongpass123',
                'new_password2': 'newstrongpass123',
            },
        )

        self.assertRedirects(response, reverse('password_change_done'))

    def test_dashboard_contains_password_change_link(self):
        self.client.login(username='testuser', password='testpass123')

        response = self.client.get(reverse('dashboard'))

        self.assertContains(response, reverse('password_change'))

    def test_edit_page_uses_date_picker_for_date_of_birth(self):
        self.client.login(username='testuser', password='testpass123')

        response = self.client.get(reverse('edit'))

        self.assertContains(response, 'type="date"')

    def test_edit_success_displays_message(self):
        self.client.login(username='testuser', password='testpass123')

        response = self.client.post(
            reverse('edit'),
            {
                'first_name': 'Updated',
                'last_name': 'User',
                'email': 'updated@example.com',
                'date_of_birth': '2000-01-01',
            },
        )

        self.assertContains(response, 'Profile updated successfully')

    def test_edit_error_displays_message(self):
        self.client.login(username='testuser', password='testpass123')

        response = self.client.post(
            reverse('edit'),
            {
                'first_name': 'Updated',
                'last_name': 'User',
                'email': 'updated@example.com',
                'date_of_birth': 'not-a-date',
            },
        )

        self.assertContains(response, 'Error updating your profile')

    def test_register_rejects_duplicate_email(self):
        self.user.email = 'test@example.com'
        self.user.save()

        response = self.client.post(
            reverse('register'),
            {
                'username': 'anotheruser',
                'first_name': 'Another',
                'email': 'test@example.com',
                'password': 'anotherpass123',
                'password2': 'anotherpass123',
            },
        )

        self.assertContains(response, 'Email already in use.')

    def test_edit_rejects_another_users_email(self):
        User.objects.create_user(
            username='anotheruser',
            password='anotherpass123',
            email='another@example.com',
        )
        self.client.login(username='testuser', password='testpass123')

        response = self.client.post(
            reverse('edit'),
            {
                'first_name': 'Test',
                'last_name': 'User',
                'email': 'another@example.com',
                'date_of_birth': '2000-01-01',
            },
        )

        self.assertContains(response, 'Email already in use.')

    def test_menu_links_to_images_and_people_pages(self):
        self.client.login(username='testuser', password='testpass123')

        response = self.client.get(reverse('dashboard'))

        self.assertContains(response, reverse('images:list'))
        self.assertContains(response, reverse('people'))

    def test_images_page_renders(self):
        self.client.login(username='testuser', password='testpass123')

        response = self.client.get(reverse('images'))

        self.assertContains(response, 'Images')

    def test_people_page_renders(self):
        self.client.login(username='testuser', password='testpass123')

        response = self.client.get(reverse('people'))

        self.assertContains(response, 'People')
        self.assertContains(response, self.user.username)

    def test_password_reset_sends_email(self):
        self.user.email = 'test@example.com'
        self.user.save()

        response = self.client.post(
            reverse('password_reset'),
            {'email': 'test@example.com'},
        )

        self.assertRedirects(response, reverse('password_reset_done'))
        self.assertEqual(len(mail.outbox), 1)

    def test_password_reset_complete_page_renders(self):
        response = self.client.get(reverse('password_reset_complete'))

        self.assertContains(response, 'Your password has been set.')

    def test_password_reset_page_renders(self):
        response = self.client.get(reverse('password_reset'))

        self.assertContains(response, 'Forgotten your password?')

    def test_legacy_password_reset_url_redirects(self):
        response = self.client.get('/account/password_reset_')

        self.assertRedirects(response, reverse('password_reset'))

    def test_underscore_password_reset_url_redirects(self):
        response = self.client.get('/account/password_reset/')

        self.assertRedirects(response, reverse('password_reset'))
