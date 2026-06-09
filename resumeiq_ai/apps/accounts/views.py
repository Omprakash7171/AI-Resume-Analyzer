from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.csrf import csrf_protect
from django.utils.translation import gettext_lazy as _
from django.conf import settings
from .forms import (
    UserRegistrationForm, UserLoginForm, UserPasswordResetForm,
    UserSetPasswordForm, ProfileUpdateForm, UserUpdateForm,
)
from .models import User, Profile


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard:home')

    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            Profile.objects.get_or_create(user=user)
            login(request, user)
            messages.success(request, _('Welcome to ResumeIQ AI! Complete your profile to get started.'))
            return redirect('accounts:profile_setup')
    else:
        form = UserRegistrationForm()

    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard:home')

    if request.method == 'POST':
        form = UserLoginForm(request=request, data=request.POST)
        if form.is_valid():
            email = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(request, email=email, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, _('Welcome back!'))
                next_url = request.GET.get('next', 'dashboard:home')
                return redirect(next_url)
    else:
        form = UserLoginForm()

    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.success(request, _('You have been logged out.'))
    return redirect('landing')


@login_required
def profile_view(request):
    profile, created = Profile.objects.get_or_create(user=request.user)
    return render(request, 'accounts/profile.html', {'profile': profile})


@login_required
def profile_setup_view(request):
    profile, created = Profile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, request.FILES, instance=request.user)
        profile_form = ProfileUpdateForm(request.POST, instance=profile)

        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            request.user.is_profile_complete = True
            request.user.save(update_fields=['is_profile_complete'])
            messages.success(request, _('Profile updated successfully!'))
            return redirect('dashboard:home')
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = ProfileUpdateForm(instance=profile)

    return render(request, 'accounts/profile_setup.html', {
        'user_form': user_form,
        'profile_form': profile_form,
    })


@login_required
def profile_edit_view(request):
    profile, created = Profile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, request.FILES, instance=request.user)
        profile_form = ProfileUpdateForm(request.POST, instance=profile)

        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, _('Profile updated successfully!'))
            return redirect('accounts:profile')
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = ProfileUpdateForm(instance=profile)

    return render(request, 'accounts/profile_edit.html', {
        'user_form': user_form,
        'profile_form': profile_form,
    })


@login_required
def settings_view(request):
    if request.method == 'POST':
        dark_mode = request.POST.get('dark_mode') == 'on'
        email_notifications = request.POST.get('email_notifications') == 'on'
        preferred_language = request.POST.get('preferred_language', 'en')

        request.user.dark_mode = dark_mode
        request.user.email_notifications = email_notifications
        request.user.preferred_language = preferred_language
        request.user.save()

        messages.success(request, _('Settings updated successfully!'))
        return redirect('accounts:settings')

    return render(request, 'accounts/settings.html')


def password_reset_view(request):
    if request.method == 'POST':
        form = UserPasswordResetForm(request.POST)
        if form.is_valid():
            form.save(
                request=request,
                from_email=settings.DEFAULT_FROM_EMAIL,
                email_template_name='accounts/password_reset_email.html',
            )
            messages.success(request, _('Password reset link sent to your email.'))
            return redirect('accounts:password_reset_done')
    else:
        form = UserPasswordResetForm()

    return render(request, 'accounts/password_reset.html', {'form': form})
