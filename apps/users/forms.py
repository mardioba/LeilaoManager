from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from .models import CustomUser


class CustomUserCreationForm(UserCreationForm):
    """Formulário de registro customizado"""
    
    class Meta:
        model = CustomUser
        fields = ('username', 'email', 'password1', 'password2', 'profile_type', 'first_name', 'last_name')
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['profile_type'].widget.attrs.update({'class': 'form-select'})


class CustomUserChangeForm(UserChangeForm):
    """Formulário de edição de perfil customizado"""
    
    class Meta:
        model = CustomUser
        fields = ('username', 'email', 'first_name', 'last_name', 'bio', 'avatar', 'phone', 'cpf_cnpj', 'address', 'city', 'state', 'zip_code')


class UserProfileForm(forms.ModelForm):
    """Formulário para edição de perfil do usuário"""
    
    class Meta:
        model = CustomUser
        fields = ['first_name', 'last_name', 'bio', 'avatar', 'phone', 'address', 'city', 'state', 'zip_code']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'bio': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'avatar': forms.FileInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'type': 'tel'}),
            'address': forms.TextInput(attrs={'class': 'form-control'}),
            'city': forms.TextInput(attrs={'class': 'form-control'}),
            'state': forms.TextInput(attrs={'class': 'form-control'}),
            'zip_code': forms.TextInput(attrs={'class': 'form-control'}),
        }
