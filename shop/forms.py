from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from .models import *

class LoginForm(AuthenticationForm):
    username = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control',
                                                             'placeholder': 'Имя пользователя'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control',
                                                             'placeholder': 'Пароль'}))
    
    
class RegistrationForm(UserCreationForm):
  
    password1 = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control',
                                                             'placeholder': 'Пароль'}))   
    password2 = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control',
                                                             'placeholder': 'Подтвердите пароль'})) 
    
    class Meta:
        model = User
        fields = ('username', 'email')
        widgets = {'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Имя пользователя'}), 'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Почта'})}


class ReviewForm(forms.ModelForm):
    
    class Meta:
        model = Review
        fields = ('text', 'grade')
        widgets = {'text': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Ваш отзыв...'}),
                   'grade': forms.Select(attrs={'class': 'form-control', 'placeholder': 'Ваш оценка'})}
        
        
class CustomerForm(forms.ModelForm):
    
    class Meta:
        model = Customer
        fields = ('first_name', 'last_name', 'email', 'phone')
        widgets = {'first_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Даниил'}),
                   'last_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Никифоров'}),
                   'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'example@mail.ru'}),
                   'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+7 999 999 99 99'})}

class ShippingForm(forms.ModelForm):
    
    class Meta:
        model = ShippingAddress
        fields = ('city', 'state', 'street')
        widgets = {'city': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Санкт-Петербург'}),
                   'state': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Фрунзенский'}),
                   'street': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Улица/Дом/Квартира:'})
                   }