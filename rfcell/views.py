from decimal import Decimal

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import AddCarrinhoForm, CadastroForm
from .models import Categoria, Endereco, ItemPedido, Pedido, Produto, VariacaoProduto


def _get_cart(request: HttpRequest) -> dict:
    cart = request.session.get("cart")
    if not isinstance(cart, dict):
        cart = {}
        request.session["cart"] = cart
    return cart


def _cart_totals(cart: dict) -> tuple[list[dict], Decimal]:
    itens: list[dict] = []
    total = Decimal("0.00")

    for key, item in cart.items():
        quantidade = int(item.get("quantidade", 0))
        preco = Decimal(str(item.get("preco", "0")))
        subtotal = preco * quantidade
        total += subtotal
        
        # Get product image
        imagem = None
        produto_id = item.get("produto_id")
        if produto_id:
            try:
                produto = Produto.objects.get(id=produto_id, ativo=True)
                imagem = produto.imagem_principal
            except Produto.DoesNotExist:
                pass
        
        itens.append(
            {
                "key": key,
                "produto_id": item.get("produto_id"),
                "variacao_id": item.get("variacao_id"),
                "nome": item.get("nome"),
                "variacao_label": item.get("variacao_label"),
                "quantidade": quantidade,
                "preco": preco,
                "subtotal": subtotal,
                "imagem": imagem,
            }
        )

    return itens, total


def home(request: HttpRequest) -> HttpResponse:
    categorias = Categoria.objects.filter(ativa=True).order_by("nome")
    produtos = Produto.objects.filter(ativo=True).select_related("categoria").order_by("nome")
    return render(request, "rfcell/home.html", {"categorias": categorias, "produtos": produtos})


def categoria_detail(request: HttpRequest, slug: str) -> HttpResponse:
    categoria = get_object_or_404(Categoria, slug=slug, ativa=True)
    categorias = Categoria.objects.filter(ativa=True).order_by("nome")
    produtos = (
        Produto.objects.filter(categoria=categoria, ativo=True)
        .select_related("categoria")
        .order_by("nome")
    )
    return render(
        request,
        "rfcell/categoria_detail.html",
        {"categoria": categoria, "categorias": categorias, "produtos": produtos},
    )


def produto_detail(request: HttpRequest, slug: str) -> HttpResponse:
    produto = get_object_or_404(Produto, slug=slug, ativo=True)
    variacoes = produto.variacoes.filter(ativo=True).order_by("modelo_aparelho", "cor")
    form = AddCarrinhoForm(initial={"produto_id": produto.id, "quantidade": 1})
    return render(
        request,
        "rfcell/produto_detail.html",
        {"produto": produto, "variacoes": variacoes, "form": form},
    )


def carrinho_detail(request: HttpRequest) -> HttpResponse:
    cart = _get_cart(request)
    itens, total = _cart_totals(cart)
    return render(request, "rfcell/carrinho_detail.html", {"itens": itens, "total": total})


@require_POST
def carrinho_add(request: HttpRequest) -> HttpResponse:
    form = AddCarrinhoForm(request.POST)
    if not form.is_valid():
        messages.error(request, "Dados inválidos para adicionar ao carrinho.")
        return redirect("rfcell:carrinho_detail")

    produto = get_object_or_404(Produto, id=form.cleaned_data["produto_id"], ativo=True)
    variacao_id = form.cleaned_data.get("variacao_id")
    quantidade = int(form.cleaned_data["quantidade"])

    variacao = None
    variacao_label = ""
    preco = produto.preco

    if variacao_id:
        variacao = get_object_or_404(VariacaoProduto, id=variacao_id, produto=produto, ativo=True)
        variacao_label = f"{variacao.modelo_aparelho}" + (f" - {variacao.cor}" if variacao.cor else "")
        if variacao.preco is not None:
            preco = variacao.preco

    key = f"p{produto.id}:v{variacao.id if variacao else 0}"
    cart = _get_cart(request)
    current = cart.get(key, {})
    current_qty = int(current.get("quantidade", 0))
    cart[key] = {
        "produto_id": produto.id,
        "variacao_id": variacao.id if variacao else None,
        "nome": produto.nome,
        "variacao_label": variacao_label,
        "quantidade": current_qty + quantidade,
        "preco": str(preco),
    }
    request.session.modified = True
    messages.success(request, "Item adicionado ao carrinho.")
    return redirect("rfcell:carrinho_detail")


@require_POST
def carrinho_remove(request: HttpRequest) -> HttpResponse:
    key = request.POST.get("key")
    cart = _get_cart(request)
    if key in cart:
        del cart[key]
        request.session.modified = True
        messages.success(request, "Item removido do carrinho.")
    return redirect("rfcell:carrinho_detail")


def cadastro(request: HttpRequest) -> HttpResponse:
    if request.user.is_authenticated:
        return redirect("rfcell:home")

    if request.method == "POST":
        form = CadastroForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Conta criada com sucesso.")
            return redirect("rfcell:home")
    else:
        form = CadastroForm()

    return render(request, "rfcell/cadastro.html", {"form": form})


@login_required
def checkout(request: HttpRequest) -> HttpResponse:
    perfil = getattr(request.user, "perfil_cliente", None)
    if perfil is None:
        messages.error(request, "Seu usuário não tem perfil de cliente.")
        return redirect("rfcell:home")

    cart = _get_cart(request)
    itens, total = _cart_totals(cart)
    if not itens:
        messages.info(request, "Seu carrinho está vazio.")
        return redirect("rfcell:carrinho_detail")

    enderecos = Endereco.objects.filter(cliente=perfil).order_by("-principal", "criado_em")

    if request.method == "POST":
        endereco_id = request.POST.get("endereco_id")
        endereco = get_object_or_404(Endereco, id=endereco_id, cliente=perfil)

        with transaction.atomic():
            pedido = Pedido.objects.create(
                cliente=perfil,
                endereco_entrega=endereco,
                subtotal=total,
                frete=Decimal("0.00"),
                desconto=Decimal("0.00"),
                total=total,
            )

            for item in itens:
                produto = Produto.objects.select_for_update().get(id=item["produto_id"])
                variacao = None

                if item.get("variacao_id"):
                    variacao = VariacaoProduto.objects.select_for_update().get(id=item["variacao_id"])

                quantidade = int(item["quantidade"])
                preco_unitario = Decimal(str(item["preco"]))
                subtotal = preco_unitario * quantidade

                if variacao is not None:
                    if variacao.estoque < quantidade:
                        raise ValueError("Estoque insuficiente para a variação selecionada.")
                    variacao.estoque -= quantidade
                    variacao.save(update_fields=["estoque"])
                else:
                    if produto.estoque < quantidade:
                        raise ValueError("Estoque insuficiente para o produto selecionado.")
                    produto.estoque -= quantidade
                    produto.save(update_fields=["estoque"])

                ItemPedido.objects.create(
                    pedido=pedido,
                    produto=produto,
                    variacao=variacao,
                    quantidade=quantidade,
                    preco_unitario=preco_unitario,
                    subtotal=subtotal,
                )

        request.session["cart"] = {}
        request.session.modified = True
        messages.success(request, "Pedido criado com sucesso.")
        return redirect("rfcell:pedido_sucesso", pedido_id=pedido.id)

    return render(
        request,
        "rfcell/checkout.html",
        {"itens": itens, "total": total, "enderecos": enderecos},
    )


@login_required
def pedido_sucesso(request: HttpRequest, pedido_id: int) -> HttpResponse:
    perfil = getattr(request.user, "perfil_cliente", None)
    pedido = get_object_or_404(Pedido, id=pedido_id, cliente=perfil)
    return render(request, "rfcell/pedido_sucesso.html", {"pedido": pedido})

