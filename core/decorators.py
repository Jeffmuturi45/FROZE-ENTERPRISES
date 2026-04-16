from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages


def login_required_hh(view_func):
    """Redirect unauthenticated users to login."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.warning(request, 'Please sign in to continue.')
            return redirect(f'/login/?next={request.path}')
        return view_func(request, *args, **kwargs)
    return wrapper


def landlord_required(view_func):
    """Allow only landlords (and superusers)."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.warning(request, 'Please sign in to continue.')
            return redirect(f'/login/?next={request.path}')
        if not (request.user.role == 'landlord' or request.user.is_superuser):
            messages.error(request, 'Access denied — landlords only.')
            return redirect('home')
        return view_func(request, *args, **kwargs)
    return wrapper


def tenant_required(view_func):
    """Allow only tenants."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.warning(request, 'Please sign in to continue.')
            return redirect(f'/login/?next={request.path}')
        if request.user.role != 'tenant':
            messages.error(request, 'Access denied — tenants only.')
            return redirect('home')
        return view_func(request, *args, **kwargs)
    return wrapper


def admin_required(view_func):
    """Allow only admins / superusers."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect(f'/login/?next={request.path}')
        if not (request.user.is_superuser or request.user.role == 'admin'):
            messages.error(request, 'Access denied.')
            return redirect('home')
        return view_func(request, *args, **kwargs)
    return wrapper
