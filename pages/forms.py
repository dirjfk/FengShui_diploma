from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm

from .models import Comments, Profile, ShippingAddress, ContactMessage


class RegisterForm(UserCreationForm):
    username = forms.CharField(label='Логин', widget=forms.TextInput(attrs={
        'class': 'form-control',
        'placeholder': 'Username'
    }))

    password1 = forms.CharField(label='Пароль', widget=forms.PasswordInput(attrs={
        'class': 'form-control',
        'placeholder': 'Password'
    }))

    password2 = forms.CharField(label='Повторите пароль', widget=forms.PasswordInput(attrs={
        'class': 'form-control',
        'placeholder': 'Repeat Password'
    }))

    class Meta:
        model = User
        fields = ['username', 'password1', 'password2']


class LoginForm(AuthenticationForm):
    username = forms.CharField(label='Логин', widget=forms.TextInput(attrs={
        'class': 'form-control',
        'placeholder': 'Login'

    }))

    password = forms.CharField(label='Пароль', widget=forms.PasswordInput(attrs={
        'class': 'form-control',
        'placeholder': 'Password'

    }))

    class Meta:
        model = User
        fields = ['username', 'password']


# ModelForm -> данные класс создает форму по модели
class CommentForm(forms.ModelForm):
    content = forms.CharField(label='Комментарий', widget=forms.Textarea(attrs={
        'class': 'form-control',
        'rows': 5
    }))

    class Meta:
        model = Comments
        fields = ['content']


class ProfileUpdate(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['fio', 'age', 'photo_profile']
        widgets = {
            'fio': forms.TextInput(attrs={
                'class': 'form-control'
            }),
            'age': forms.NumberInput(attrs={
                'class': 'form-control'
            }),
            'photo_profile': forms.FileInput(attrs={
                'class': 'form-control'
            })
        }
        labels = {
            'fio': 'ФИО',
            'age': 'Возраст',
            'photo_profile': 'Фотография пользователя'
        }


class ShippingAddressForm(forms.ModelForm):
    class Meta:
        model = ShippingAddress
        fields = ['address', 'phone_number', 'sub_phone_number', 'sub_info']
        widgets = {
            'address': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Введите адрес доставки'
            }),
            'phone_number': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Введите номер телефона'
            }),
            'sub_phone_number': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Введите доп. номер телефона'
            }),
            'sub_info': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Введите доп. информацию'
            }),
        }

        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.fields['sub_phone_number'].required = False
            self.fields['sub_info'].required = False


class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ['name', 'email', 'message']
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'Ваше имя'}),
            'email': forms.EmailInput(attrs={'placeholder': 'Ваш Email'}),
            'message': forms.Textarea(attrs={'placeholder': 'Ваше сообщение', 'rows': 5}),
        }
