from django.conf import settings
from django.db import models
from django.utils.text import slugify


class TimeStampedModel(models.Model):
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class PerfilCliente(TimeStampedModel):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="perfil_cliente",
    )
    telefone = models.CharField(max_length=20, blank=True)
    cpf = models.CharField(max_length=14, blank=True)

    def __str__(self) -> str:
        return self.user.get_username()


class Categoria(TimeStampedModel):
    nome = models.CharField(max_length=80, unique=True)
    slug = models.SlugField(max_length=120, unique=True, blank=True)
    prefixo_sku = models.CharField(max_length=10, blank=True)
    ativa = models.BooleanField(default=True)

    class Meta:
        ordering = ["nome"]

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.nome)[:110] or "categoria"
            slug = base_slug
            i = 2

            qs = Categoria.objects.all()
            if self.pk:
                qs = qs.exclude(pk=self.pk)

            while qs.filter(slug=slug).exists():
                suffix = f"-{i}"
                slug = f"{base_slug[: (120 - len(suffix))]}{suffix}"
                i += 1

            self.slug = slug

        return super().save(*args, **kwargs)

    def __str__(self) -> str:
        return self.nome


class Produto(TimeStampedModel):
    categoria = models.ForeignKey(Categoria, on_delete=models.PROTECT, related_name="produtos")
    nome = models.CharField(max_length=140)
    slug = models.SlugField(max_length=160, unique=True, blank=True)
    descricao = models.TextField(blank=True)
    sku = models.CharField(max_length=40, unique=True, null=True, blank=True)
    preco = models.DecimalField(max_digits=10, decimal_places=2)
    estoque = models.PositiveIntegerField(default=0)
    estoque_minimo = models.PositiveIntegerField(default=0)
    ativo = models.BooleanField(default=True)
    imagem_principal = models.ImageField(upload_to="produtos/", blank=True)

    class Meta:
        ordering = ["nome"]

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.nome)[:150] or "produto"
            slug = base_slug
            i = 2

            qs = Produto.objects.all()
            if self.pk:
                qs = qs.exclude(pk=self.pk)

            while qs.filter(slug=slug).exists():
                suffix = f"-{i}"
                slug = f"{base_slug[: (160 - len(suffix))]}{suffix}"
                i += 1

            self.slug = slug

        if not self.sku:
            if self.pk is None:
                super().save(*args, **kwargs)

            prefixo = (self.categoria.prefixo_sku or self.categoria.slug or "CAT").upper()
            prefixo = "".join(ch for ch in prefixo if ch.isalnum())[:10] or "CAT"
            self.sku = f"{prefixo}-{self.pk:06d}"
            return super().save(update_fields=["sku"])

        return super().save(*args, **kwargs)

    def __str__(self) -> str:
        return self.nome


class VariacaoProduto(TimeStampedModel):
    produto = models.ForeignKey(Produto, on_delete=models.CASCADE, related_name="variacoes")
    modelo_aparelho = models.CharField(max_length=80)
    cor = models.CharField(max_length=40, blank=True)
    sku = models.CharField(max_length=50, unique=True)
    preco = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    estoque = models.PositiveIntegerField(default=0)
    ativo = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["produto", "modelo_aparelho", "cor"],
                name="uniq_variacao_produto_modelo_cor",
            )
        ]
        ordering = ["produto__nome", "modelo_aparelho", "cor"]

    def __str__(self) -> str:
        base = f"{self.produto.nome} - {self.modelo_aparelho}"
        if self.cor:
            return f"{base} ({self.cor})"
        return base


class Endereco(TimeStampedModel):
    cliente = models.ForeignKey(PerfilCliente, on_delete=models.CASCADE, related_name="enderecos")
    cep = models.CharField(max_length=9)
    logradouro = models.CharField(max_length=160)
    numero = models.CharField(max_length=20)
    complemento = models.CharField(max_length=80, blank=True)
    bairro = models.CharField(max_length=100)
    cidade = models.CharField(max_length=100)
    uf = models.CharField(max_length=2)
    principal = models.BooleanField(default=False)

    class Meta:
        ordering = ["-principal", "cidade", "bairro", "logradouro"]

    def __str__(self) -> str:
        return f"{self.logradouro}, {self.numero} - {self.cidade}/{self.uf}"


class PedidoStatus(models.TextChoices):
    CRIADO = "CRIADO", "Criado"
    PAGO = "PAGO", "Pago"
    ENVIADO = "ENVIADO", "Enviado"
    ENTREGUE = "ENTREGUE", "Entregue"
    CANCELADO = "CANCELADO", "Cancelado"


class Pedido(TimeStampedModel):
    cliente = models.ForeignKey(PerfilCliente, on_delete=models.PROTECT, related_name="pedidos")
    endereco_entrega = models.ForeignKey(
        Endereco,
        on_delete=models.SET_NULL,
        related_name="pedidos",
        null=True,
        blank=True,
    )
    status = models.CharField(max_length=12, choices=PedidoStatus.choices, default=PedidoStatus.CRIADO)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    frete = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    desconto = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    observacao = models.TextField(blank=True)

    class Meta:
        ordering = ["-criado_em"]

    def __str__(self) -> str:
        return f"Pedido #{self.pk}"


class ItemPedido(TimeStampedModel):
    pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE, related_name="itens")
    produto = models.ForeignKey(Produto, on_delete=models.PROTECT, related_name="itens_pedido")
    variacao = models.ForeignKey(
        VariacaoProduto,
        on_delete=models.PROTECT,
        related_name="itens_pedido",
        null=True,
        blank=True,
    )
    quantidade = models.PositiveIntegerField()
    preco_unitario = models.DecimalField(max_digits=10, decimal_places=2)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["pedido", "produto", "variacao"], name="uniq_item_pedido")
        ]

    def __str__(self) -> str:
        return f"{self.quantidade}x {self.produto.nome}"


class PagamentoMetodo(models.TextChoices):
    PIX = "PIX", "Pix"
    CARTAO = "CARTAO", "Cartão"
    BOLETO = "BOLETO", "Boleto"


class PagamentoStatus(models.TextChoices):
    PENDENTE = "PENDENTE", "Pendente"
    APROVADO = "APROVADO", "Aprovado"
    RECUSADO = "RECUSADO", "Recusado"
    ESTORNADO = "ESTORNADO", "Estornado"


class Pagamento(TimeStampedModel):
    pedido = models.OneToOneField(Pedido, on_delete=models.CASCADE, related_name="pagamento")
    metodo = models.CharField(max_length=10, choices=PagamentoMetodo.choices)
    status = models.CharField(max_length=10, choices=PagamentoStatus.choices, default=PagamentoStatus.PENDENTE)
    valor = models.DecimalField(max_digits=10, decimal_places=2)
    transacao_id = models.CharField(max_length=120, blank=True)
    pago_em = models.DateTimeField(null=True, blank=True)

    def __str__(self) -> str:
        return f"Pagamento do Pedido #{self.pedido_id}"


class EnvioStatus(models.TextChoices):
    AGUARDANDO = "AGUARDANDO", "Aguardando"
    POSTADO = "POSTADO", "Postado"
    EM_TRANSITO = "EM_TRANSITO", "Em trânsito"
    ENTREGUE = "ENTREGUE", "Entregue"


class Envio(TimeStampedModel):
    pedido = models.OneToOneField(Pedido, on_delete=models.CASCADE, related_name="envio")
    status = models.CharField(max_length=12, choices=EnvioStatus.choices, default=EnvioStatus.AGUARDANDO)
    transportadora = models.CharField(max_length=80, blank=True)
    codigo_rastreio = models.CharField(max_length=60, blank=True)
    enviado_em = models.DateTimeField(null=True, blank=True)
    entregue_em = models.DateTimeField(null=True, blank=True)

    def __str__(self) -> str:
        return f"Envio do Pedido #{self.pedido_id}"
