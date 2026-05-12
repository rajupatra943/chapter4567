from pathlib import PurePosixPath
from urllib.parse import urlparse

import requests
from django import forms
from django.core.files.base import ContentFile
from django.utils.text import slugify

from .models import Image


class ImageCreateForm(forms.ModelForm):
    class Meta:
        model = Image
        fields = ['title', 'url', 'description']
        widgets = {
            'url': forms.HiddenInput,
        }

    def clean_url(self):
        url = self.cleaned_data['url']
        extension = self.get_extension(url)
        valid_extensions = ['jpg', 'jpeg', 'png']
        if extension not in valid_extensions:
            raise forms.ValidationError(
                'The given URL does not match valid image extensions.'
            )
        return url

    def save(self, force_insert=False, force_update=False, commit=True):
        image = super().save(commit=False)
        image_url = self.cleaned_data['url']
        name = slugify(image.title) or 'image'
        extension = self.get_extension(image_url)
        image_name = f'{name}.{extension}'

        try:
            response = requests.get(image_url, timeout=10)
            response.raise_for_status()
        except requests.RequestException as exc:
            raise forms.ValidationError(
                'Unable to download the image from the given URL.'
            ) from exc

        image.image.save(
            image_name,
            ContentFile(response.content),
            save=False,
        )
        if commit:
            image.save()
        return image

    @staticmethod
    def get_extension(url):
        path = urlparse(url).path
        suffix = PurePosixPath(path).suffix
        return suffix.removeprefix('.').lower()
