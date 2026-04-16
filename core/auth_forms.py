from django import forms
from django.contrib.auth.forms import AuthenticationForm
from .models import User


class RegisterForm(forms.ModelForm):
    first_name = forms.CharField(max_length=50)
    last_name = forms.CharField(max_length=50)
    email = forms.EmailField(required=False)
    phone_number = forms.CharField(max_length=20, required=False)
    password1 = forms.CharField(widget=forms.PasswordInput)
    password2 = forms.CharField(widget=forms.PasswordInput)
    business_name = forms.CharField(max_length=255, required=False)

    class Meta:
        model = User
        fields = ['username', 'first_name',
                  'last_name', 'email', 'phone_number']

    def clean(self):
        cleaned = super().clean()
        pw1 = cleaned.get('password1')
        pw2 = cleaned.get('password2')
        if pw1 and pw2 and pw1 != pw2:
            raise forms.ValidationError('Passwords do not match.')
        if pw1 and len(pw1) < 8:
            raise forms.ValidationError(
                'Password must be at least 8 characters.')
        role = self.data.get('role', 'tenant')
        email = cleaned.get('email', '').strip()
        phone = cleaned.get('phone_number', '').strip()
        # Tenants need at least email or phone
        if role == 'tenant' and not email and not phone:
            raise forms.ValidationError(
                'Please provide an email or phone number.')
        # Landlords always need email
        if role == 'landlord' and not email:
            raise forms.ValidationError(
                'Landlords must provide an email address.')
        return cleaned

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError('This username is already taken.')
        return username

    def clean_email(self):
        email = self.cleaned_data.get('email', '').strip()
        if email and User.objects.filter(email=email).exists():
            raise forms.ValidationError(
                'An account with this email already exists.')
        return email


class HavenHubLoginForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={'placeholder': 'Username or email'}),
        label='Username or Email'
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'placeholder': 'Password'}),
        label='Password'
    )
