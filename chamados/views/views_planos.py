from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.db.models import ProtectedError
from django.contrib.auth.decorators import login_required

from chamados.forms.forms_planos import PlanoForm
from chamados.models import Plano


@login_required
def ver_planos(request):
    planos = Plano.objects.all()

    busca = request.GET.get('busca', '').strip()
    status = request.GET.get('status', '').strip()

    if busca:
        planos = planos.filter(nome__icontains=busca)

    if status == "ativo":
        planos = planos.filter(ativo=True)
    elif status == "inativo":
        planos = planos.filter(ativo=False)

    context = {
        "planos": planos,
        "busca": busca,
        "status": status,
    }
    return render(request, "planos/planos.html", context)


@login_required
def detalhar_plano(request, id):
    plano = get_object_or_404(Plano, pk=id)
    return render(request, "planos/detalhar_plano.html", {"plano": plano})


@login_required
def criar_plano(request):
    if request.method == "POST":
        form = PlanoForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Plano criado com sucesso!")
            return redirect("chamados:planos")
    else:
        form = PlanoForm()

    return render(request, "planos/plano_form.html", {"form": form, "titulo": "Novo Plano"})


@login_required
def editar_plano(request, id):
    plano = get_object_or_404(Plano, pk=id)

    if request.method == "POST":
        form = PlanoForm(request.POST, instance=plano)
        if form.is_valid():
            form.save()
            messages.success(request, "Plano atualizado com sucesso!")
            return redirect("chamados:planos")
    else:
        form = PlanoForm(instance=plano)

    return render(
        request,
        "planos/plano_form.html",
        {"form": form, "plano": plano, "titulo": "Editar Plano"},
    )


@login_required
def excluir_plano(request, id):
    plano = get_object_or_404(Plano, pk=id)

    if request.method == "POST":
        try:
            plano.delete()
            messages.success(request, "Plano excluído com sucesso!")
        except ProtectedError:
            messages.error(
                request,
                "Não é possível excluir este plano porque existem clientes vinculados a ele.",
            )
        return redirect("chamados:planos")

    return render(request, "planos/confirmar_exclusao.html", {"plano": plano})