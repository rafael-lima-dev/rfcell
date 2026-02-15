from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import UserAdmin

from .models import (
    Categoria,
    Endereco,
    Envio,
    ItemPedido,
    Pagamento,
    Pedido,
    PerfilCliente,
    Produto,
    VariacaoProduto,
)


User = get_user_model()

class PerfilClienteInline(admin.StackedInline):
    model = PerfilCliente
    can_delete = False
    verbose_name_plural = "Perfil do Cliente"


class CustomUserAdmin(UserAdmin):
    inlines = (PerfilClienteInline,)


try:
    admin.site.unregister(User)
except admin.sites.NotRegistered:
    pass
admin.site.register(User, CustomUserAdmin)


@admin.register(PerfilCliente)
class PerfilClienteAdmin(admin.ModelAdmin):
    list_display = ("user", "telefone", "cpf", "criado_em")
    search_fields = ("user__username", "user__first_name", "user__last_name", "user__email", "cpf", "telefone")
    autocomplete_fields = ("user",)

@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ("nome", "ativa", "criado_em")
    list_filter = ("ativa",)
    search_fields = ("nome",)
    ordering = ("nome",)

@admin.register(Produto)
class ProdutoAdmin(admin.ModelAdmin):
    list_display = ("nome", "categoria", "sku", "preco", "estoque", "ativo")
    list_filter = ("categoria", "ativo")
    search_fields = ("nome", "sku")
    list_editable = ("preco", "estoque", "ativo")
    list_select_related = ("categoria",)
    autocomplete_fields = ("categoria",)

@admin.register(VariacaoProduto)
class VariacaoProdutoAdmin(admin.ModelAdmin):
    list_display = ("produto", "modelo_aparelho", "cor", "sku", "estoque", "ativo")
    list_filter = ("ativo", "produto")
    search_fields = ("produto__nome", "sku")
    list_select_related = ("produto",)
    autocomplete_fields = ("produto",)

class ItemPedidoInline(admin.TabularInline):
    model = ItemPedido
    extra = 0
    readonly_fields = ("produto", "variacao", "quantidade", "preco_unitario", "subtotal")
    autocomplete_fields = ("produto", "variacao")

@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = ("id", "cliente", "status", "total", "criado_em")
    list_filter = ("status", "criado_em")
    search_fields = ("id__exact", "cliente__user__username")
    inlines = [ItemPedidoInline]
    readonly_fields = ("subtotal", "frete", "desconto", "total")
    date_hierarchy = "criado_em"
    ordering = ("-criado_em",)
    list_select_related = ("cliente", "endereco_entrega")
    autocomplete_fields = ("cliente", "endereco_entrega")



@admin.register(Pagamento)
class PagamentoAdmin(admin.ModelAdmin):
    list_display = ("pedido", "metodo", "status", "valor", "pago_em")
    list_filter = ("status", "metodo")
    search_fields = ("pedido__id",)
    list_select_related = ("pedido",)
    autocomplete_fields = ("pedido",)

@admin.register(Envio)
class EnvioAdmin(admin.ModelAdmin):
    list_display = ("pedido", "status", "transportadora", "codigo_rastreio")
    list_filter = ("status",)
    search_fields = ("pedido__id", "codigo_rastreio")
    list_select_related = ("pedido",)
    autocomplete_fields = ("pedido",)

@admin.register(Endereco)
class EnderecoAdmin(admin.ModelAdmin):
    list_display = ("cliente", "cidade", "bairro", "principal")
    list_filter = ("cidade", "principal")
    search_fields = ("cliente__user__username", "cidade", "bairro")
    list_select_related = ("cliente",)
    autocomplete_fields = ("cliente",)

