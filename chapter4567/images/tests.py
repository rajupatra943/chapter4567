from io import BytesIO

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image as PilImage

from .forms import ImageCreateForm
from .models import Image


TEST_STORAGES = {
    'default': {
        'BACKEND': 'django.core.files.storage.InMemoryStorage',
    },
    'staticfiles': {
        'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage',
    },
}


@override_settings(STORAGES=TEST_STORAGES)
class ImageBookmarkingTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123',
        )
        self.image = Image.objects.create(
            user=self.user,
            title='Test image',
            url='https://example.com/test.jpg',
            image=self.get_image_file(),
        )

    def test_image_slug_and_absolute_url(self):
        self.assertEqual(self.image.slug, 'test-image')
        self.assertEqual(
            self.image.get_absolute_url(),
            reverse('images:detail', args=[self.image.id, self.image.slug]),
        )

    def test_image_list_requires_login(self):
        response = self.client.get(reverse('images:list'))

        self.assertRedirects(response, '/account/login/?next=/images/')

    def test_image_create_requires_login(self):
        response = self.client.get(reverse('images:create'))

        self.assertRedirects(response, '/account/login/?next=/images/create/')

    def test_image_list_renders_bookmarked_images(self):
        self.client.login(username='testuser', password='testpass123')

        response = self.client.get(reverse('images:list'))

        self.assertContains(response, 'Test image')

    def test_image_detail_renders_bookmarked_image(self):
        response = self.client.get(self.image.get_absolute_url())

        self.assertContains(response, 'Test image')

    def test_image_like_toggles_like(self):
        self.client.login(username='testuser', password='testpass123')

        response = self.client.post(
            reverse('images:like'),
            {'id': self.image.id, 'action': 'like'},
        )

        self.assertEqual(response.json(), {'status': 'ok', 'total_likes': 1})
        self.assertTrue(self.image.users_like.filter(id=self.user.id).exists())

        response = self.client.post(
            reverse('images:like'),
            {'id': self.image.id, 'action': 'unlike'},
        )

        self.assertEqual(response.json(), {'status': 'ok', 'total_likes': 0})
        self.assertFalse(self.image.users_like.filter(id=self.user.id).exists())

    def test_image_create_form_rejects_unknown_extension(self):
        form = ImageCreateForm(
            data={
                'title': 'Document',
                'url': 'https://example.com/file.txt',
                'description': '',
            }
        )

        self.assertFalse(form.is_valid())
        self.assertIn('url', form.errors)

    @staticmethod
    def get_image_file():
        image_file = BytesIO()
        image = PilImage.new('RGB', (600, 400), 'red')
        image.save(image_file, 'JPEG')
        image_file.seek(0)
        return SimpleUploadedFile(
            'test.jpg',
            image_file.getvalue(),
            content_type='image/jpeg',
        )
