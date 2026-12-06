from django.urls import path
from .views import (
    views_planos,
    views_clientes,
    views_equipamentos,
    views_tecnicos,
    views_chamados,
)

app_name = 'chamados'

urlpatterns = [
    
    # Dashboard / Home
    path('', views_chamados.home, name='home'),

    # Foi solicitado: a criação, leitura/listagem, atualização, exclusão (CRUD) e uma visão de detalhamento (detail view)
    # Pra padronizar e facilitar já adiantei um, o list, dos 5 módulos, só descomentar

    # Módulo 1: Planos
    path('planos/', views_planos.ver_planos, name='planos'),
    path('planos/novo/', views_planos.criar_plano, name='criar_plano'),
    path('planos/<int:id>/', views_planos.detalhar_plano, name='detalhar_plano'),
    path('planos/<int:id>/editar/', views_planos.editar_plano, name='editar_plano'),
    path('planos/<int:id>/excluir/', views_planos.excluir_plano, name='excluir_plano'), 

    # Módulo 2: Clientes
    path('clientes/', views_clientes.ver_clientes, name='clientes'),
    path('clientes/novo/', views_clientes.criar_cliente, name='criar_cliente'),
    path('clientes/<int:id>/', views_clientes.detalhar_cliente, name='detalhar_cliente'),
    path('clientes/<int:id>/editar/', views_clientes.editar_cliente, name='editar_cliente'),
    path('clientes/<int:id>/excluir/', views_clientes.excluir_cliente, name='excluir_cliente'),

    # Módulo 3: Equipamentos
    path('equipamentos/', views_equipamentos.equipamento_list, name='equipamento_list'),
    path('equipamentos/novo/', views_equipamentos.equipamento_create, name='equipamento_create'),
    path('equipamentos/<int:id>/editar/', views_equipamentos.equipamento_update, name='equipamento_update'),
    path('equipamentos/<int:id>/excluir/', views_equipamentos.equipamento_delete, name='equipamento_delete'),
    path('equipamentos/<int:id>/', views_equipamentos.equipamento_detail, name='equipamento_detail'),

    # Módulo 4: Tecnicos
    path('tecnicos/', views_tecnicos.tecnico_list, name='tecnico_list'),
    path('tecnicos/novo/', views_tecnicos.tecnico_create, name='tecnico_create'),
    path('tecnicos/<int:id>/editar/', views_tecnicos.tecnico_update, name='tecnico_update'),
    path('tecnicos/<int:id>/excluir/', views_tecnicos.tecnico_delete, name='tecnico_delete'),
    path('tecnicos/<int:id>/', views_tecnicos.tecnico_detail, name='tecnico_detail'),

    # Módulo 5: Chamados
    path('chamados/', views_chamados.chamado_list, name='chamado_list'),
    path('chamados/novo/', views_chamados.chamado_create, name='chamado_create'),
    path('chamados/<int:id>/', views_chamados.chamado_detail, name='chamado_detail'),
    path('chamados/<int:id>/editar/', views_chamados.chamado_update, name='chamado_update'),
    path('chamados/<int:id>/excluir/', views_chamados.chamado_delete, name='chamado_delete'),
]
