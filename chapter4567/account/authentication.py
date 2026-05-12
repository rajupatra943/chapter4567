from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend

from .models import Profile


class EmailAuthBackend(ModelBackend):
    """
    Authenticate using an e-mail address.
    """

    def authenticate(self, request, username=None, password=None, **kwargs):
        UserModel = get_user_model()
        if username is None:
            username = kwargs.get(UserModel.USERNAME_FIELD)
        if username is None or password is None:
            return None

        try:
            user = UserModel.objects.get(email__iexact=username)
        except (UserModel.DoesNotExist, UserModel.MultipleObjectsReturned):
            return None

        if user.check_password(password) and self.user_can_authenticate(user):
            return user
        return None


def create_profile(backend, user=None, *args, **kwargs):
    """
    Create user profile for social authentication.
    """
    if user:
        Profile.objects.get_or_create(user=user)
