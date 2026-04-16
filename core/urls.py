from django.urls import path
from django.contrib.auth import views as auth_views
from . import views
from . import auth_views as hh_auth
from . import landlord_views
from . import tenant_views
from . import admin_views

urlpatterns = [

    # ── Public ──────────────────────────────────────────
    path('', views.home, name='home'),
    path('houses/', views.house_list, name='house_list'),
    path('houses/<int:pk>/', views.house_detail, name='house_detail'),

    # ── Auth ────────────────────────────────────────────
    path('register/', hh_auth.register,    name='register'),
    path('login/',    hh_auth.login_view,  name='login'),
    path('logout/',   hh_auth.logout_view, name='logout'),

    path('password-reset/',
         auth_views.PasswordResetView.as_view(template_name='core/password_reset.html',
                                              email_template_name='core/password_reset_email.html',
                                              subject_template_name='core/password_reset_subject.txt'),
         name='password_reset'),
    path('password-reset/done/',
         auth_views.PasswordResetDoneView.as_view(
             template_name='core/password_reset_done.html'),
         name='password_reset_done'),
    path('password-reset/<uidb64>/<token>/',
         auth_views.PasswordResetConfirmView.as_view(
             template_name='core/password_reset_confirm.html'),
         name='password_reset_confirm'),
    path('password-reset/complete/',
         auth_views.PasswordResetCompleteView.as_view(
             template_name='core/password_reset_complete.html'),
         name='password_reset_complete'),

    # ── AJAX ────────────────────────────────────────────
    path('api/location-suggest/', views.location_suggest, name='location_suggest'),
    path('api/check-username/',   hh_auth.check_username,  name='check_username'),

    # ── Tenant ──────────────────────────────────────────
    path('dashboard/',                      tenant_views.tenant_dashboard,
         name='tenant_dashboard'),
    path('dashboard/book/',
         tenant_views.tenant_book,            name='tenant_book'),
    path('dashboard/cancel/<int:pk>/',
         tenant_views.tenant_cancel_booking,  name='tenant_cancel_booking'),
    path('dashboard/profile/',
         tenant_views.tenant_profile_update,  name='tenant_profile_update'),

    # ── Landlord ────────────────────────────────────────
    path('landlord/',
         landlord_views.landlord_dashboard,      name='landlord_dashboard'),
    path('landlord/house/add/',
         landlord_views.house_add,               name='house_add'),
    path('landlord/house/<int:pk>/edit/',
         landlord_views.house_edit,              name='house_edit'),
    path('landlord/house/<int:pk>/delete/',
         landlord_views.house_delete,            name='house_delete'),
    path('landlord/house/<int:pk>/toggle/',
         landlord_views.house_toggle_status,     name='house_toggle_status'),
    path('landlord/image/<int:pk>/delete/',
         landlord_views.image_delete,            name='image_delete'),
    path('landlord/booking/<int:pk>/<str:action>/',
         landlord_views.booking_action,          name='booking_action'),
    path('landlord/profile/update/',
         landlord_views.landlord_profile_update, name='landlord_profile_update'),

    # ── System Admin ─────────────────────────────────────
    path('system/',                         admin_views.admin_dashboard,
         name='admin_dashboard'),
    path('system/user/<int:pk>/toggle/',
         admin_views.admin_toggle_user,     name='admin_toggle_user'),
    path('system/landlord/<int:pk>/verify/',
         admin_views.admin_verify_landlord, name='admin_verify_landlord'),
    path('system/house/<int:pk>/delete/',
         admin_views.admin_delete_house,    name='admin_delete_house'),
]
