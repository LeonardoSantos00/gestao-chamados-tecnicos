import uuid

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.db.models import Q
from django.utils import timezone
from django.contrib.auth.decorators import login_required

from chamados.models import Chamado, Cliente, Equipamento, Tecnico
from chamados.forms.forms_chamados import ChamadoForm


@login_required
def home(request):
    total_chamados = Chamado.objects.count()
    chamados_abertos = Chamado.objects.filter(status='ABERTO').count()
    chamados_andamento = Chamado.objects.filter(status='EM_ANDAMENTO').count()
    chamados_concluidos = Chamado.objects.filter(status='CONCLUIDO').count()

    total_clientes = Cliente.objects.count()
    total_equipamentos = Equipamento.objects.count()
    total_tecnicos = Tecnico.objects.filter(ativo=True).count()

    ultimos_chamados = (
        Chamado.objects
        .select_related('cliente', 'equipamento')
        .order_by('-data_abertura')[:5]
    )

    context = {
        'total_chamados': total_chamados,
        'chamados_abertos': chamados_abertos,
        'chamados_andamento': chamados_andamento,
        'chamados_concluidos': chamados_concluidos,
        'total_clientes': total_clientes,
        'total_equipamentos': total_equipamentos,
        'total_tecnicos': total_tecnicos,
        'ultimos_chamados': ultimos_chamados,
    }
    return render (request, 'home.html', context)


@login_required
def chamado_list(request):
    chamados = (
        Chamado.objects
        .select_related('cliente', 'equipamento')
        .prefetch_related('tecnicos')
        .order_by('-data_abertura')
    )

    busca = request.GET.get('busca', '').strip()
    status = request.GET.get('status', '').strip()
    prioridade = request.GET.get('prioridade', '').strip()

    if busca:
        chamados = chamados.filter(
            Q(protocolo__icontains=busca) |
            Q(cliente__nome__icontains=busca) |
            Q(tipo_problema__icontains=busca)
        )
    
    if status:
        chamados = chamados.filter(status=status)

    if prioridade:
        chamados = chamados.filter(prioridade=prioridade)

    context = {
        'chamados': chamados,
        'status_choices': Chamado.STATUS_CHOICES,
        'prioridade_choices': Chamado.PRIORIDADE_CHOICES,
        'busca': busca,
        'status_selecionado': status,
        'prioridade_selecionada': prioridade, 
    }
    return render(request, 'chamados/chamado_list.html', context)


@login_required
def chamado_detail(request, id):
    chamado = get_object_or_404(
        Chamado.objects
        .select_related('cliente', 'cliente__plano', 'equipamento')
        .prefetch_related('tecnicos'),
        id=id,
    )

    context = {
        'chamado': chamado,
    }
    return render(request, 'chamados/chamado_detail.html', context)


@login_required
def chamado_create(request):
    if request.method == 'POST':
        form = ChamadoForm(request.POST)

        if form.is_valid():
            chamado = form.save(commit=False)
            data_hoje = timezone.now().strftime('%Y%m%d') #year/month/day
            codigo = uuid.uuid4().hex[:4].upper()
            chamado.protocolo = f'CH-{data_hoje}-{codigo}'

            if chamado.status == 'CONCLUIDO':
                chamado.data_conclusao = timezone.now()

            chamado.save()
            form.save_m2m()

            messages.success(request, f'Chamado #{chamado.protocolo} aberto com sucesso!')
            return redirect ('chamados:chamado_list')

    else:
        form = ChamadoForm()

    context = {
        'form': form,
        'titulo': 'Abrir Novo Chamado',
    }
    return render(request, 'chamados/chamado_form.html', context)
    #vai ser usado o mesmo template pra criar e pra editar, evita duplicar HTML


@login_required
def chamado_update(request, id):
    chamado = get_object_or_404(Chamado, id=id)

    if request.method == 'POST':
        form = ChamadoForm(request.POST, instance=chamado)
        
        if form.is_valid():
            chamado = form.save(commit=False)#segura o objeto na memoria antes de salvar no banco

            if chamado.status == 'CONCLUIDO' and not chamado.data_conclusao:
                chamado.data_conclusao = timezone.now()
            elif chamado.status != 'CONCLUIDO':
                chamado.data_conclusao = None

            chamado.save()
            form.save_m2m()

            messages.success(request, f'Chamado #{chamado.protocolo} atualizado com sucesso!')
            return redirect ('chamados:chamado_list')

    else: 
        form = ChamadoForm(instance=chamado)   

    context = {
        'form': form,
        'chamado': chamado,
        'titulo': f'Editar Chamado #{chamado.protocolo}',
    }
    return render (request, 'chamados/chamado_form.html', context)


@login_required
def chamado_delete(request, id):
    chamado = get_object_or_404(Chamado, id=id)

    if request.method == 'POST':
        protocolo = chamado.protocolo
        chamado.delete()
        messages.success(request, f'Chamado #{protocolo} excluido com sucesso!')
        return redirect('chamados:chamado_list')

    context = {
        'chamado': chamado,
    }
    return render(request, 'chamados/chamado_confirm_delete.html', context)