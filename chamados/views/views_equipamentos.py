from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required

from chamados.models import Equipamento
from chamados.forms.forms_equipamentos import EquipamentoForm


@login_required
def equipamento_list(request):
    """
    Exibe a lista de equipamentos cadastrados no sistema.
    """

    # Recupera todos os equipamentos e também os clientes
    # associados, evitando consultas desnecessárias ao banco.
    equipamentos = Equipamento.objects.select_related('cliente').all()

    # Envia os equipamentos encontrados para o template.
    return render(
        request,
        'equipamentos/equipamentos.html',
        {'equipamentos': equipamentos}
    )


@login_required
def equipamento_create(request):
    """
    Responsável pelo cadastro de novos equipamentos.
    """

    # Verifica se o usuário enviou os dados do formulário.
    if request.method == 'POST':

        # Cria o formulário utilizando os dados enviados
        # pelo usuário através da requisição POST.
        form = EquipamentoForm(request.POST)

        # Verifica se os dados passaram por todas as validações.
        if form.is_valid():

            # Salva o novo equipamento no banco de dados.
            form.save()

            # Exibe uma mensagem informando que o cadastro foi realizado.
            messages.success(request, 'Equipamento cadastrado com sucesso!')

            # Redireciona o usuário para a listagem de equipamentos.
            return redirect('chamados:equipamento_list')

    else:
        # Se a página foi acessada por GET, apresenta um formulário vazio.
        form = EquipamentoForm()

    # Exibe o formulário para cadastro ou novamente com os erros
    # encontrados durante a validação.
    return render(
        request,
        'equipamentos/form_equipamento.html',
        {'form': form}
    )


@login_required
def equipamento_update(request, id):
    """
    Responsável pela edição dos dados de um equipamento existente.
    """

    # Busca o equipamento pelo ID informado na URL.
    # Caso ele não exista, retorna automaticamente uma página 404.
    equipamento = get_object_or_404(Equipamento, id=id)

    # Verifica se o usuário enviou os dados do formulário.
    if request.method == 'POST':

        # Cria o formulário com os dados enviados pelo usuário.
        # O parâmetro instance informa qual equipamento será atualizado.
        form = EquipamentoForm(request.POST, instance=equipamento)

        # Verifica se os dados passaram por todas as validações.
        if form.is_valid():

            # Salva as alterações no equipamento existente.
            form.save()

            # Exibe uma mensagem informando que a edição foi realizada.
            messages.success(request, 'Equipamento atualizado com sucesso!')

            # Redireciona o usuário para a listagem de equipamentos.
            return redirect('chamados:equipamento_list')

    else:
        # Se a página foi acessada por GET, apresenta o formulário
        # preenchido com os dados atuais do equipamento.
        form = EquipamentoForm(instance=equipamento)

    # Exibe o formulário preenchido ou novamente com os erros
    # encontrados durante a validação.
    return render(
        request,
        'equipamentos/form_equipamento.html',
        {'form': form}
    )


@login_required
def equipamento_delete(request, id):
    """
    Responsável pela exclusão de um equipamento existente.
    """

    # Busca o equipamento pelo ID informado na URL.
    # Caso ele não exista, retorna automaticamente uma página 404.
    equipamento = get_object_or_404(Equipamento, id=id)

    # Verifica se o usuário confirmou a exclusão através do formulário.
    if request.method == 'POST':

        # Exclui o equipamento do banco de dados.
        equipamento.delete()

        # Exibe uma mensagem informando que a exclusão foi realizada.
        messages.success(request, 'Equipamento excluído com sucesso!')

        # Redireciona o usuário para a listagem de equipamentos.
        return redirect('chamados:equipamento_list')

    # Se a requisição for GET, exibe a página de confirmação.
    return render(
        request,
        'equipamentos/confirmar_exclusao_equipamento.html',
        {'equipamento': equipamento}
    )


@login_required
def equipamento_detail(request, id):
    """
    Exibe os detalhes de um equipamento específico.
    """

    # Busca o equipamento pelo ID informado na URL.
    # Caso ele não exista, retorna automaticamente uma página 404.
    equipamento = get_object_or_404(
        Equipamento.objects.select_related('cliente'),
        id=id
    )

    # Envia o equipamento encontrado para o template.
    return render(
        request,
        'equipamentos/detalhe_equipamento.html',
        {'equipamento': equipamento}
    )