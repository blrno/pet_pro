# -*- coding: utf-8 -*-
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.core.validators import MaxLengthValidator
from .models import Agendamento, Cliente, Pet, Servico

class StyledForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({
                'class': 'w-full px-4 py-3 bg-gray-50 rounded-xl border outline-none focus:ring-2 focus:ring-blue-500'
            })

class AgendamentoForm(StyledForm):
    class Meta:
        model = Agendamento
        fields = ['pet', 'servico', 'data', 'hora', 'status', 'forma_pagamento', 'parcelas', 'observacao']
        widgets = {
            'data': forms.DateInput(attrs={'type': 'date'}),
            'hora': forms.TimeInput(attrs={'type': 'time'}),
        }

    def __init__(self, *args, **kwargs):
        self.cliente = kwargs.pop('cliente', None)
        super().__init__(*args, **kwargs)
        if self.cliente is not None:
            self.fields['pet'].queryset = Pet.objects.filter(cliente=self.cliente)
        # se cliente for None (admin), mostra todos os pets

class ClienteForm(StyledForm):
    class Meta:
        model = Cliente
        fields = ['nome', 'telefone', 'email', 'endereco', 'foto']

class PetForm(StyledForm):
    class Meta:
        model = Pet
        fields = ['cliente', 'nome', 'especie', 'raca', 'idade', 'foto']

class ServicoForm(StyledForm):
    class Meta:
        model = Servico
        fields = ['nome', 'preco', 'duracao_media']

class UserRegisterForm(UserCreationForm):
    username = forms.CharField(
        max_length=12,
        validators=[MaxLengthValidator(12)],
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
