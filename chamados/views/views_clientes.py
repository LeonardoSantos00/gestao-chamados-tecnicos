from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib.auth.decorators import login_required

from chamados.forms.forms_clientes import ClienteForm
from chamados.models import Cliente, Plano


@login_required
def ver_clientes(request):
    clientes = Cliente.objects.select_related("plano").all()

    busca = request.GET.get("busca", "").strip()
    plano_id = request.GET.get("plano", "").strip()

    if busca:
        clientes = clientes.filter(
            Q(nome__icontains=busca)
            | Q(cpf__icontains=busca)
            | Q(email__icontains=busca)
        )

    if plano_id.isdigit():
        clientes = clientes.filter(plano_id=int(plano_id))

    context = {
        "clientes": clientes,
        "planos": Plano.objects.all(),
        "busca": busca,
        "plano_selecionado": plano_id,
    }
    return render(request, "clientes/clientes.html", context)


@login_required
def detalhar_cliente(request, id):
    cliente = get_object_or_404(
        Cliente.objects.select_related("plano"),
        pk=id,
    )
    return render(request, "clientes/detalhar_cliente.html", {"cliente": cliente})


@login_required
def criar_cliente(request):
    if request.method == "POST":
        form = ClienteForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Cliente cadastrado com sucesso!")
            return redirect("chamados:clientes")
    else:
        form = ClienteForm()

    return render(
        request,
        "clientes/cliente_form.html",
        {"form": form, "titulo": "Novo Cliente"},
    )


@login_required
def editar_cliente(request, id):
    cliente = get_object_or_404(Cliente, pk=id)

    if request.method == "POST":
        form = ClienteForm(request.POST, instance=cliente)
        if form.is_valid():
            form.save()
            messages.success(request, "Cliente atualizado com sucesso!")
            return redirect("chamados:clientes")
    else:
        form = ClienteForm(instance=cliente)

    return render(
        request,
        "clientes/cliente_form.html",
        {"form": form, "cliente": cliente, "titulo": "Editar Cliente"},
    )


@login_required
def excluir_cliente(request, id):
    cliente = get_object_or_404(Cliente, pk=id)

    if request.method == "POST":
        cliente.delete()
        messages.success(request, "Cliente excluído com sucesso!")
        return redirect("chamados:clientes")

    return render(request, "clientes/confirmar_exclusao.html", {"cliente": cliente})