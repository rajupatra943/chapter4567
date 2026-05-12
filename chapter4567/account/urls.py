from django.contrib.auth import views as auth_views
from django.urls import path
from django.views.generic import RedirectView

from . import views

urlpatterns = [
    path('login/', auth_views.LoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('images/', views.image_list, name='images'),
    path('people/', views.people_list, name='people'),
    path(
        'password-change/',
        auth_views.PasswordChangeView.as_view(),
        name='password_change',
    ),
    path(
        'password-change/done/',
        auth_views.PasswordChangeDoneView.as_view(),
        name='password_change_done',
    ),
    path(
        'password-reset/',
        auth_views.PasswordResetView.as_view(),
        name='password_reset',
    ),
    path(
        'password-reset/done/',
        auth_views.PasswordResetDoneView.as_view(),
        name='password_reset_done',
    ),
    path(
        'password-reset/<uidb64>/<token>/',
        auth_views.PasswordResetConfirmView.as_view(),
        name='password_reset_confirm',
    ),
    path(
        'password-reset/complete/',
        auth_views.PasswordResetCompleteView.as_view(),
        name='password_reset_complete',
    ),
    path(
        'password_change/',
        RedirectView.as_view(pattern_name='password_change', permanent=False),
        name='password_change_legacy',
    ),
    path(
        'password_change/done/',
        RedirectView.as_view(
            pattern_name='password_change_done',
            permanent=False,
        ),
        name='password_change_done_legacy',
    ),
    path(
        'password_reset/',
        RedirectView.as_view(pattern_name='password_reset', permanent=False),
        name='password_reset_underscore_legacy',
    ),
    path(
        'password_reset/done/',
        RedirectView.as_view(
            pattern_name='password_reset_done',
            permanent=False,
        ),
        name='password_reset_done_legacy',
    ),
    path(
        'reset/<uidb64>/<token>/',
        RedirectView.as_view(
            pattern_name='password_reset_confirm',
            permanent=False,
        ),
        name='password_reset_confirm_legacy',
    ),
    path(
        'reset/done/',
        RedirectView.as_view(
            pattern_name='password_reset_complete',
            permanent=False,
        ),
        name='password_reset_complete_legacy',
    ),
    path(
        'password_reset_',
        RedirectView.as_view(pattern_name='password_reset', permanent=False),
        name='password_reset_legacy',
    ),
    path('', views.dashboard, name='dashboard'),
    path('register/', views.register, name='register'),
    path('login/google/', views.google_login, name='google_login'),
    path('edit/', views.edit, name='edit'),
    path('bookmarklet-launcher/', views.bookmarklet_launcher, name='bookmarklet_launcher'),
    path('users/', views.user_list, name='user_list'),
    path('users/follow/', views.user_follow, name='user_follow'),
    path('users/<username>/', views.user_detail, name='user_detail'),
]
