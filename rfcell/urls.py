from django.urls import path

from . import views

app_name = "rfcell"

urlpatterns = [
    path("", views.home, name="home"),
    path("categoria/<slug:slug>/", views.categoria_detail, name="categoria_detail"),
    path("produto/<slug:slug>/", views.produto_detail, name="produto_detail"),
    path("carrinho/", views.carrinho_detail, name="carrinho_detail"),
    path("carrinho/adicionar/", views.carrinho_add, name="carrinho_add"),
    path("carrinho/remover/", views.carrinho_remove, name="carrinho_remove"),
    path("checkout/", views.checkout, name="checkout"),
    path("pedido/<int:pedido_id>/sucesso/", views.pedido_sucesso, name="pedido_sucesso"),
    path("conta/cadastrar/", views.cadastro, name="cadastro"),
]
