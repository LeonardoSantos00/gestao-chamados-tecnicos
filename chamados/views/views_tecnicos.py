
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db import transaction

from chamados.models import Tecnico
from chamados.forms.forms_tecnicos import (
    UsuarioTecnicoForm,
    TecnicoForm,
)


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
