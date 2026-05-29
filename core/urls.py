from django.urls import path
from . import views
from . import gemini_views
from . import views_checkout

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('dashboard_diag/', views.dashboard, name='dashboard_diag'),
    path('teste_puro/', views.teste_puro, name='teste_puro'),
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

    # CRUD de Serviços
    path('servicos/', views.lista_servicos, name='lista_servicos'),
    path('servicos/novo/', views.novo_servico, name='novo_servico'),
    path('servicos/editar/<int:pk>/', views.editar_servico, name='editar_servico'),
    path('servicos/excluir/<int:pk>/', views.excluir_servico, name='excluir_servico'),

    # Chat interno (logado)
    path('chat/', gemini_views.chat_view, name='chat_view'),
    path('chat/api/', gemini_views.chat_api, name='chat_api'),

    # Chat público (widget flutuante)
    path('chat/public/', gemini_views.chat_public_view, name='chat_public_view'),
    path('chat/public/api/', gemini_views.chat_public_api, name='chat_public_api'),

    # Diagnóstico (JSON)
    path('dashboard_data/', views.dashboard_data, name='dashboard_data'),

    # Verificação de disponibilidade de username (AJAX)
    path('check-username/', views.check_username, name='check_username'),

    # Checkout e comprovante PDF
    # path('checkout/', views_checkout.checkout, name='checkout'),
    path('agendamentos/comprovante/<int:pk>/', views_checkout.comprovante_agendamento, name='comprovante_agendamento'),

    # Pagamentos
    path('pagamentos/', views.pagamentos, name='pagamentos'),

    # Cartões do cliente
    path('meus-cartoes/', views.meus_cartoes, name='meus_cartoes'),
    path('meus-cartoes/adicionar/', views.adicionar_cartao, name='adicionar_cartao'),
    path("gerar-comprovante/", views.gerar_comprovante_pdf, name="gerar_comprovante_pdf"),
    path("reemitir-comprovante/", views.reemitir_comprovante, name="reemitir_comprovante"),
]
