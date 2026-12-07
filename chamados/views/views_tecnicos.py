from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db import transaction
from django.contrib.auth.decorators import login_required

from chamados.models import Tecnico
from chamados.forms.forms_tecnicos import (
    UsuarioTecnicoForm,
    UsuarioTecnicoUpdateForm,
    TecnicoForm,
)


@login_required
def tecnico_list(request):
    """
    Exibe a lista de técnicos cadastrados no sistema.
    """

    # Recupera os técnicos e seus respectivos usuários.
    # select_related evita consultas adicionais ao acessar os dados do User.
    tecnicos = Tecnico.objects.select_related('usuario').all()

    # Envia os técnicos encontrados para o template.
    return render(
        request,
        'tecnicos/tecnicos.html',
        {'tecnicos': tecnicos}
    )


@login_required
def tecnico_create(request):
    """
    Responsável pelo cadastro de novos técnicos.

    Cria a conta de acesso do usuário e seu perfil profissional.
    As duas operações são realizadas em uma única transação.
    """

    if request.method == 'POST':

        # Recebe os dados enviados para os dois formulários.
        usuario_form = UsuarioTecnicoForm(request.POST)
        tecnico_form = TecnicoForm(request.POST)

        # Verifica se os dois formulários passaram pelas validações.
        usuario_valido = usuario_form.is_valid()
        tecnico_valido = tecnico_form.is_valid()

        if usuario_valido and tecnico_valido:

            # Garante que os dois registros sejam salvos juntos.
            with transaction.atomic():

                # Salva a conta de acesso do técnico.
                usuario = usuario_form.save()

                # Cria o perfil profissional sem salvá-lo imediatamente.
                tecnico = tecnico_form.save(commit=False)

                # Associa a conta de usuário ao perfil profissional.
                tecnico.usuario = usuario

                # Salva o perfil do técnico no banco de dados.
                tecnico.save()

            # Informa que o cadastro foi realizado com sucesso.
            messages.success(
                request,
                'Técnico cadastrado com sucesso!'
            )

            # Redireciona para a listagem de técnicos.
            return redirect('chamados:tecnico_list')

    else:
        # Apresenta os dois formulários vazios no primeiro acesso.
        usuario_form = UsuarioTecnicoForm()
        tecnico_form = TecnicoForm()

    # Exibe os formulários para cadastro ou novamente com os erros.
    return render(
        request,
        'tecnicos/form_tecnico.html',
        {
            'usuario_form': usuario_form,
            'tecnico_form': tecnico_form,
        }
    )


@login_required
def tecnico_update(request, id):
    """
    Responsável pela edição dos dados de um técnico existente.

    Atualiza os dados da conta de acesso e do perfil profissional
    em uma única transação.
    """

    # Busca o técnico e sua conta de usuário relacionada.
    tecnico = get_object_or_404(
        Tecnico.objects.select_related('usuario'),
        id=id
    )

    # Verifica se o usuário enviou os dados para atualização.
    if request.method == 'POST':

        # Recebe os dados enviados para os dois formulários.
        # instance informa qual registro deverá ser atualizado.
        usuario_form = UsuarioTecnicoUpdateForm(
            request.POST,
            instance=tecnico.usuario
        )

        tecnico_form = TecnicoForm(
            request.POST,
            instance=tecnico
        )

        # Executa as validações dos dois formulários.
        usuario_valido = usuario_form.is_valid()
        tecnico_valido = tecnico_form.is_valid()

        if usuario_valido and tecnico_valido:

            # Garante que as duas atualizações sejam realizadas juntas.
            with transaction.atomic():

                # Atualiza os dados da conta de acesso.
                usuario_form.save()

                # Atualiza os dados profissionais do técnico.
                tecnico_form.save()

            # Informa que a edição foi realizada com sucesso.
            messages.success(
                request,
                'Técnico atualizado com sucesso!'
            )

            # Redireciona para a listagem de técnicos.
            return redirect('chamados:tecnico_list')

    else:
        # Apresenta os formulários preenchidos com os dados atuais.
        usuario_form = UsuarioTecnicoUpdateForm(
            instance=tecnico.usuario
        )

        tecnico_form = TecnicoForm(
            instance=tecnico
        )

    # Exibe os formulários para edição ou novamente com os erros.
    return render(
        request,
        'tecnicos/form_tecnico.html',
        {
            'usuario_form': usuario_form,
            'tecnico_form': tecnico_form,
            'tecnico': tecnico,
            'edicao': True,
        }
    )


@login_required
def tecnico_detail(request, id):
    """
    Exibe os detalhes de um técnico específico.
    """

    # Busca o técnico e sua conta de usuário relacionada.
    # Caso o técnico não exista, retorna automaticamente uma página 404.
    tecnico = get_object_or_404(
        Tecnico.objects.select_related('usuario'),
        id=id
    )

    # Envia o técnico encontrado para o template.
    return render(
        request,
        'tecnicos/detalhe_tecnico.html',
        {'tecnico': tecnico}
    )


@login_required
def tecnico_delete(request, id):
    """
    Responsável pela exclusão de um técnico.

    Impede a exclusão de técnicos que possuem chamados associados,
    preservando o histórico de atendimentos.
    """

    # Busca o técnico e sua conta de usuário relacionada.
    tecnico = get_object_or_404(
        Tecnico.objects.select_related('usuario'),
        id=id
    )

    # Verifica se o usuário confirmou a exclusão.
    if request.method == 'POST':

        # Verifica se o técnico possui chamados associados.
        if tecnico.chamados.exists():

            # Impede a exclusão para preservar o histórico.
            messages.error(
                request,
                'Não é possível excluir este técnico, pois ele possui chamados associados. '
                'Desative seu cadastro caso não trabalhe mais na empresa.'
            )

            return redirect(
                'chamados:tecnico_detail',
                id=tecnico.id
            )

        # Garante que a exclusão seja realizada em uma única transação.
        with transaction.atomic():

            # Exclui a conta de usuário.
            # O perfil do técnico será excluído automaticamente pelo CASCADE.
            tecnico.usuario.delete()

        # Informa que a exclusão foi realizada com sucesso.
        messages.success(
            request,
            'Técnico excluído com sucesso!'
        )

        # Retorna para a listagem de técnicos.
        return redirect('chamados:tecnico_list')

    # Exibe a página de confirmação sem realizar a exclusão.
    return render(
        request,
        'tecnicos/confirmar_exclusao_tecnico.html',
        {'tecnico': tecnico}
    )