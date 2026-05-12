from django.contrib import messages
from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.http import HttpResponse

from .forms import (
    ProfileEditForm,
    UserEditForm,
    UserRegistrationForm,
)
from .models import Profile, Contact
from django.http import HttpResponse, JsonResponse
from django.views.decorators.http import require_POST
from django.shortcuts import redirect, render, get_object_or_404
from actions.utils import create_action
from actions.models import Action


def _ensure_profile(user):
    profile, _ = Profile.objects.get_or_create(user=user)
    return profile


def _ensure_profiles(users):
    users = list(users)
    existing_user_ids = set(
        Profile.objects.filter(user__in=users).values_list('user_id', flat=True)
    )
    missing_profiles = [
        Profile(user=user) for user in users if user.id not in existing_user_ids
    ]
    if missing_profiles:
        Profile.objects.bulk_create(missing_profiles)
    return users


@login_required
def dashboard(request):
    _ensure_profile(request.user)
    # Display all actions by default
    actions = Action.objects.exclude(user=request.user)
    following_ids = request.user.following.values_list(
        'id', flat=True
    )
    if following_ids:
        # If user is following others, retrieve only their actions
        actions = actions.filter(user_id__in=following_ids)
    actions = actions.select_related(
        'user', 'user__profile'
    ).prefetch_related('target')[:10]
    return render(
        request,
        'account/dashboard.html',
        {'section': 'dashboard', 'actions': actions},
    )


@login_required
def image_list(request):
    User = get_user_model()
    active_users = _ensure_profiles(
        User.objects.filter(is_active=True).order_by('first_name', 'username')
    )
    profiles = Profile.objects.select_related('user').filter(
        user__in=active_users,
    ).exclude(
        photo='',
    ).order_by(
        'user__first_name',
        'user__username',
    )
    return render(
        request,
        'account/image_list.html',
        {
            'section': 'images',
            'profiles': profiles,
        },
    )


@login_required
def people_list(request):
    User = get_user_model()
    active_users = _ensure_profiles(
        User.objects.filter(is_active=True).order_by('first_name', 'username')
    )
    profiles = Profile.objects.select_related('user').filter(
        user__in=active_users,
    ).order_by(
        'user__first_name',
        'user__username',
    )
    return render(
        request,
        'account/people_list.html',
        {
            'section': 'people',
            'profiles': profiles,
        },
    )


def register(request):
    if request.method == 'POST':
        user_form = UserRegistrationForm(request.POST)
        if user_form.is_valid():
            # Create a new user object but avoid saving it yet
            new_user = user_form.save(commit=False)
            # Set the chosen password
            new_user.set_password(
                user_form.cleaned_data['password']
            )
            # Save the User object
            new_user.save()
            # Create the user profile
            Profile.objects.create(user=new_user)
            create_action(new_user, 'has created an account')
            return render(
                request,
                'account/register_done.html',
                {'new_user': new_user}
            )
    else:
        user_form = UserRegistrationForm()
    return render(
        request,
        'account/register.html',
        {'user_form': user_form}
    )


def google_login(request):
    if (
        not settings.SOCIAL_AUTH_GOOGLE_OAUTH2_KEY
        or not settings.SOCIAL_AUTH_GOOGLE_OAUTH2_SECRET
    ):
        messages.error(
            request,
            'Google sign-in is not configured. Add your Google OAuth '
            'client ID and secret to the .env file, then restart the server.'
        )
        return redirect('login')
    return redirect('social:begin', backend='google-oauth2')


@login_required
def edit(request):
    profile = _ensure_profile(request.user)
    if request.method == 'POST':
        user_form = UserEditForm(
            instance=request.user,
            data=request.POST
        )
        profile_form = ProfileEditForm(
            instance=profile,
            data=request.POST,
            files=request.FILES
        )
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Profile updated successfully')
        else:
            messages.error(request, 'Error updating your profile')
    else:
        user_form = UserEditForm(instance=request.user)
        profile_form = ProfileEditForm(instance=profile)
    return render(
        request,
        'account/edit.html',
        {
            'user_form': user_form,
            'profile_form': profile_form
        }
    )


@login_required
def bookmarklet_launcher(request):
    """
    View to serve the bookmarklet JavaScript code.
    Users can drag this to their bookmarks toolbar.
    """
    return render(
        request,
        'bookmarklet_launcher.js',
        {'request': request},
        content_type='application/javascript'
    )

@login_required
def user_list(request):
    User = get_user_model()
    users = User.objects.filter(is_active=True)
    return render(
        request,
        'account/user/list.html',
        {'section': 'people', 'users': users}
    )

@login_required
def user_detail(request, username):
    User = get_user_model()
    user = get_object_or_404(User, username=username, is_active=True)
    return render(
        request,
        'account/user/detail.html',
        {'section': 'people', 'user': user}
    )

@require_POST
@login_required
def user_follow(request):
    User = get_user_model()
    user_id = request.POST.get('id')
    action = request.POST.get('action')
    if user_id and action:
        try:
            user = User.objects.get(id=user_id)
            if action == 'follow':
                Contact.objects.get_or_create(
                    user_from=request.user,
                    user_to=user
                )
                create_action(request.user, 'is following', user)
            else:
                Contact.objects.filter(
                    user_from=request.user,
                    user_to=user
                ).delete()
            return JsonResponse({'status':'ok'})
        except User.DoesNotExist:
            return JsonResponse({'status':'error'})
    return JsonResponse({'status':'error'})
