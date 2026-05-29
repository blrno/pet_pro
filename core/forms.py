# -*- coding: utf-8 -*-
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.core.validators import MaxLengthValidator
from .models import Agendamento, Cliente, Pet, Servico, Cartao

class StyledForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if not isinstance(field.widget, forms.HiddenInput):
                field.widget.attrs.update({
                    'class': 'w-full px-4 py-3 bg-gray-50 rounded-xl border outline-none focus:ring-2 focus:ring-blue-500'
                })

class AgendamentoForm(StyledForm):
    pet_nome = forms.CharField(
        label="Nome do Pet",
        widget=forms.TextInput(attrs={
            'placeholder': 'Digite o nome do pet'
        })
    )

    hora = forms.ChoiceField(
        label='Hora',
        choices=[
            ('', 'Selecione um horário'),
            ('08:00', '08:00'), ('08:30', '08:30'),
            ('09:00', '09:00'), ('09:30', '09:30'),
            ('10:00', '10:00'), ('10:30', '10:30'),
            ('11:00', '11:00'), ('11:30', '11:30'),
            ('12:00', '12:00'), ('12:30', '12:30'),
            ('13:00', '13:00'), ('13:30', '13:30'),
            ('14:00', '14:00'), ('14:30', '14:30'),
            ('15:00', '15:00'), ('15:30', '15:30'),
            ('16:00', '16:00'), ('16:30', '16:30'),
            ('17:00', '17:00'), ('17:30', '17:30'),
            ('18:00', '18:00'),
        ],
        widget=forms.Select(attrs={'class': 'w-full px-4 py-3 bg-gray-50 rounded-xl border border-gray-200 outline-none focus:ring-2 focus:ring-blue-500 text-sm'})
    )

    class Meta:
        model = Agendamento
        fields = ['servico', 'data', 'status', 'forma_pagamento', 'parcelas', 'observacao']
        widgets = {
            'data': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        self.cliente = kwargs.pop('cliente', None)
        super().__init__(*args, **kwargs)

class ClienteForm(StyledForm):
    class Meta:
        model = Cliente
        fields = ['nome', 'telefone', 'email', 'endereco', 'foto']

class PetForm(StyledForm):
    ESPECIE_CHOICES = [
        ('Cachorro', 'Cachorro'),
        ('Gato', 'Gato'),
    ]
    especie = forms.ChoiceField(choices=ESPECIE_CHOICES)

    class Meta:
        model = Pet
        fields = ['especie', 'raca', 'nome', 'idade', 'foto']

class ServicoForm(StyledForm):
    class Meta:
        model = Servico
        fields = ['nome', 'preco', 'duracao_media']

class CartaoForm(forms.ModelForm):
    class Meta:
        model = Cartao
        fields = ['nome_titular', 'numero_final', 'bandeira', 'tipo', 'validade']
        widgets = {
            'validade': forms.TextInput(attrs={'placeholder': 'MM/AA'}),
            'numero_final': forms.TextInput(attrs={'maxlength': 4}),
        }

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
