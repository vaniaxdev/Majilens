
from django.shortcuts import render, redirect
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth import (
    authenticate, login, logout, update_session_auth_hash
)
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.forms import PasswordChangeForm

from .models import CustomUser


def home(request):
    return render(request, 'home.html')


def about(request):
    return render(request, 'about.html')


def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        email = request.POST.get('email', '').strip().lower()
        password = request.POST.get('password', '')

        if not email or not password:
            messages.error(request, 'Please enter your email and password.')
            return redirect('login')

        user = authenticate(
            request,
            username=email,
            password=password
        )

        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {user.first_name}!')
            return redirect('home')

        messages.error(request, 'Invalid email or password.')
        return redirect('login')

    return render(request, 'accounts/login.html')


def logout_view(request):
    if request.method == 'POST':
        logout(request)
        messages.success(request, 'You have logged out successfully.')
        return redirect('login')

    return redirect('home')


def register(request):
    if request.method == 'POST':

        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        email = request.POST.get('email', '').strip().lower()
        phone_number = request.POST.get('phone_number', '').strip()
        county = request.POST.get('county', '').strip()
        account_type = request.POST.get('account_type', '')
        password = request.POST.get('password', '')
        confirm_password = request.POST.get('confirm_password', '')

        if not all([first_name, last_name, email, phone_number,
                    county, account_type, password, confirm_password]):
            messages.error(request, 'Please fill in all fields.')
            return redirect('register')

        if CustomUser.objects.filter(email__iexact=email).exists():
            messages.error(request, 'An account with this email already exists.')
            return redirect('register')

        if password != confirm_password:
            messages.error(request, 'Your passwords do not match.')
            return redirect('register')

        if account_type not in ['community_member', 'water_provider']:
            messages.error(request, 'Please select a valid account type.')
            return redirect('register')

        try:
            validate_password(password)
        except ValidationError as error:
            for message in error.messages:
                messages.error(request, message)
            return redirect('register')

        CustomUser.objects.create_user(
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name,
            phone_number=phone_number,
            county=county,
            account_type=account_type
        )

        messages.success(
            request,
            'Your account has been created successfully. You can now log in.'
        )
        return redirect('login')

    return render(request, 'accounts/register.html')


@login_required
def change_password(request):
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)

        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, 'Your password has been changed successfully.')
            return redirect('home')
    else:
        form = PasswordChangeForm(request.user)

    return render(request, 'accounts/change_password.html', {'form': form})

@login_required
def profile(request):
    user = request.user

    if request.method == 'POST':
        user.first_name = request.POST.get('first_name', '').strip()
        user.last_name = request.POST.get('last_name', '').strip()
        user.phone_number = request.POST.get('phone_number', '').strip()
        user.county = request.POST.get('county', '').strip()
        user.sub_county = request.POST.get('sub_county', '').strip()

        if not all([
            user.first_name,
            user.last_name,
            user.phone_number,
            user.county
        ]):
            messages.error(request, 'Please fill in all required fields.')
        else:
            user.save()
            messages.success(request, 'Your profile has been updated successfully.')
            return redirect('profile')

    return render(request, 'accounts/profile.html')


def community_member_required(view_func):
    return user_passes_test(
        lambda user: user.is_authenticated and
        user.account_type == 'community_member'
    )(view_func)


def water_provider_required(view_func):
    return user_passes_test(
        lambda user: user.is_authenticated and
        user.account_type == 'water_provider'
    )(view_func)


def admin_required(view_func):
    return user_passes_test(
        lambda user: user.is_authenticated and user.is_staff
    )(view_func)