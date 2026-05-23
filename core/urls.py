from django.urls import path
from . import views
from . import gemini_views

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('agendamentos/', views.lista_agendamentos, name='lista_agendamentos'),
    path('agendamentos/novo/', views.novo_agendamento, name='novo_agendamento'),
    path('agendamentos/editar/<int:pk>/', views.editar_agendamento, name='editar_agendamento'),
    path('agendamentos/excluir/<int:pk>/', views.excluir_agendamento, name='excluir_agendamento'),
    path('clientes/', views.lista_clientes, name='lista_clientes'),
    path('clientes/novo/', views.novo_cliente, name='novo_cliente'),
    path('clientes/editar/<int:pk>/', views.editar_cliente, name='editar_cliente'),
    path('clientes/excluir/<int:pk>/', views.excluir_cliente, name='excluir_cliente'),
    path('pets/', views.lista_pets, name='lista_pets'),
    path('pets/novo/', views.novo_pet, name='novo_pet'),
    path('pets/editar/<int:pk>/', views.editar_pet, name='editar_pet'),
    path('pets/excluir/<int:pk>/', views.excluir_pet, name='excluir_pet'),
    path('register/', views.register, name='register'),

    # Chat interno (logado)
    path('chat/', gemini_views.chat_view, name='chat_view'),
    path('chat/api/', gemini_views.chat_api, name='chat_api'),

    # Chat público (widget flutuante)
    path('chat/public/', gemini_views.chat_public_view, name='chat_public_view'),
    path('chat/public/api/', gemini_views.chat_public_api, name='chat_public_api'),
]
