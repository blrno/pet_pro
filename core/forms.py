from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.core.validators import MaxLengthValidator
from .models import Agendamento, Cliente, Pet

class AgendamentoForm(forms.ModelForm):
    class Meta:
        model = Agendamento
        fields = ['pet', 'servico', 'data', 'hora', 'status', 'forma_pagamento', 'parcelas', 'observacao']
        widgets = {
            'data': forms.DateInput(attrs={'type': 'date'}),
            'hora': forms.TimeInput(attrs={'type': 'time'}),
        }

class ClienteForm(forms.ModelForm):
    class Meta:
        model = Cliente
        fields = ['nome', 'telefone', 'email', 'endereco']

class PetForm(forms.ModelForm):
    class Meta:
        model = Pet
        fields = ['nome', 'especie', 'raca', 'idade', 'foto']

class UserRegisterForm(UserCreationForm):
    username = forms.CharField(
        max_length=12,
        validators=[MaxLengthValidator(12)],
        help_text="Máximo de 12 caracteres.",
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-3 bg-gray-50 rounded-xl border outline-none focus:ring-2 focus:ring-blue-500',
            'placeholder': 'Máximo 12 caracteres'
        })
    )
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'w-full px-4 py-3 bg-gray-50 rounded-xl border outline-none focus:ring-2 focus:ring-blue-500',
            'placeholder': 'seu@email.com'
        })
    )
    password1 = forms.CharField(
        label="Senha",
        widget=forms.PasswordInput(attrs={
            'class': 'w-full px-4 py-3 bg-gray-50 rounded-xl border outline-none focus:ring-2 focus:ring-blue-500',
            'placeholder': 'Mín. 8 caracteres, 1 maiúscula, 1 número e 1 especial (!@#$)'
        })
    )
    password2 = forms.CharField(
        label="Confirmar Senha",
        widget=forms.PasswordInput(attrs={
            'class': 'w-full px-4 py-3 bg-gray-50 rounded-xl border outline-none focus:ring-2 focus:ring-blue-500',
            'placeholder': 'Repita a senha'
        })
    )

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']
