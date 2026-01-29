from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator
from apps.users.models import CustomUser
from apps.auction.models import Product
import uuid


class ShippingRegion(models.Model):
    """
    Regiões de frete com custos customizáveis
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(
        max_length=100,
        unique=True,
        help_text=_('Nome da região (ex: Sudeste)')
    )
    states = models.CharField(
        max_length=500,
        help_text=_('Estados inclusos (separados por vírgula, ex: SP,RJ,MG)')
    )
    base_cost = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        help_text=_('Custo base de frete')
    )
    cost_per_kg = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)],
        help_text=_('Custo adicional por kg')
    )
    estimated_days = models.PositiveIntegerField(
        help_text=_('Dias estimados de entrega')
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('Região de Frete')
        verbose_name_plural = _('Regiões de Frete')
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} - R$ {self.base_cost}"
    
    def get_states_list(self):
        """Retorna lista de estados"""
        return [s.strip() for s in self.states.split(',')]
    
    def calculate_cost(self, weight_kg=0):
        """Calcula custo de frete baseado no peso"""
        return self.base_cost + (self.cost_per_kg * weight_kg)


class ShippingCompany(models.Model):
    """
    Integrações com empresas de correios
    """
    COMPANY_CHOICES = [
        ('custom', _('Tabela Customizada')),
        ('correios', _('Correios')),
        ('sedex', _('Sedex')),
        ('loggi', _('Loggi')),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(
        max_length=100,
        choices=COMPANY_CHOICES,
        unique=True
    )
    api_url = models.URLField(
        blank=True,
        help_text=_('URL da API de frete')
    )
    api_key = models.CharField(
        max_length=255,
        blank=True,
        help_text=_('Chave da API')
    )
    is_active = models.BooleanField(default=True)
    is_default = models.BooleanField(
        default=False,
        help_text=_('Usar como padrão')
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('Empresa de Frete')
        verbose_name_plural = _('Empresas de Frete')
    
    def __str__(self):
        return self.get_name_display()


class Shipping(models.Model):
    """
    Informações de frete para produtos finalizados
    """
    STATUS_CHOICES = [
        ('pending', _('Aguardando Confirmação')),
        ('confirmed', _('Confirmado')),
        ('preparing', _('Preparando Envio')),
        ('shipped', _('Enviado')),
        ('in_transit', _('Em Trânsito')),
        ('delivered', _('Entregue')),
        ('cancelled', _('Cancelado')),
        ('returned', _('Devolvido')),
    ]
    
    PAYMENT_STATUS_CHOICES = [
        ('pending', _('Pendente')),
        ('paid', _('Pago')),
        ('partial', _('Parcial')),
        ('refunded', _('Reembolsado')),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Relacionamentos
    product = models.OneToOneField(
        Product,
        on_delete=models.CASCADE,
        related_name='shipping'
    )
    winner = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='received_shipments'
    )
    auctioneer = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='sent_shipments'
    )
    
    # Frete
    region = models.ForeignKey(
        ShippingRegion,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    shipping_company = models.ForeignKey(
        ShippingCompany,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    shipping_cost = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        help_text=_('Custo de frete')
    )
    
    # Valores
    final_bid_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        help_text=_('Valor final do lance')
    )
    total_value = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        help_text=_('Valor total (lance + frete)')
    )
    
    # Rastreamento
    tracking_code = models.CharField(
        max_length=100,
        blank=True,
        unique=True,
        help_text=_('Código de rastreamento')
    )
    tracking_url = models.URLField(
        blank=True,
        help_text=_('URL de rastreamento')
    )
    
    # Status
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )
    payment_status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS_CHOICES,
        default='pending'
    )
    
    # Endereço de entrega
    delivery_address = models.CharField(
        max_length=255,
        help_text=_('Endereço de entrega')
    )
    delivery_city = models.CharField(
        max_length=100,
        help_text=_('Cidade de entrega')
    )
    delivery_state = models.CharField(
        max_length=2,
        help_text=_('Estado de entrega')
    )
    delivery_zip_code = models.CharField(
        max_length=10,
        help_text=_('CEP de entrega')
    )
    delivery_recipient_name = models.CharField(
        max_length=200,
        help_text=_('Nome do destinatário')
    )
    delivery_recipient_phone = models.CharField(
        max_length=20,
        blank=True,
        help_text=_('Telefone do destinatário')
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    shipped_at = models.DateTimeField(null=True, blank=True)
    delivered_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Notas
    notes = models.TextField(
        blank=True,
        help_text=_('Notas adicionais sobre o envio')
    )
    
    class Meta:
        verbose_name = _('Frete')
        verbose_name_plural = _('Fretes')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['product']),
            models.Index(fields=['winner']),
            models.Index(fields=['tracking_code']),
        ]
    
    def __str__(self):
        return f"Frete {self.product.title} → {self.winner.username}"
    
    def can_be_shipped(self):
        """Verifica se pode ser enviado"""
        return self.status == 'confirmed' and self.payment_status == 'paid'
    
    def mark_as_shipped(self, tracking_code=''):
        """Marca como enviado"""
        from django.utils import timezone
        self.status = 'shipped'
        self.shipped_at = timezone.now()
        if tracking_code:
            self.tracking_code = tracking_code
        self.save()
    
    def mark_as_delivered(self):
        """Marca como entregue"""
        from django.utils import timezone
        self.status = 'delivered'
        self.delivered_at = timezone.now()
        self.save()
    
    def get_total_cost(self):
        """Retorna o custo total"""
        return self.final_bid_amount + self.shipping_cost


class ShippingTracking(models.Model):
    """
    Histórico de rastreamento de frete
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    shipping = models.ForeignKey(
        Shipping,
        on_delete=models.CASCADE,
        related_name='tracking_history'
    )
    status = models.CharField(max_length=100)
    description = models.TextField()
    location = models.CharField(
        max_length=200,
        blank=True,
        help_text=_('Local atual do pacote')
    )
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = _('Rastreamento de Frete')
        verbose_name_plural = _('Rastreamentos de Frete')
        ordering = ['-timestamp']
    
    def __str__(self):
        return f"{self.shipping.tracking_code}: {self.status}"


class ShippingReturn(models.Model):
    """
    Devolução de produtos
    """
    STATUS_CHOICES = [
        ('requested', _('Solicitado')),
        ('approved', _('Aprovado')),
        ('shipped', _('Enviado')),
        ('received', _('Recebido')),
        ('refunded', _('Reembolsado')),
        ('rejected', _('Rejeitado')),
    ]
    
    REASON_CHOICES = [
        ('damaged', _('Danificado')),
        ('defective', _('Defeituoso')),
        ('not_as_described', _('Não conforme descrito')),
        ('wrong_item', _('Item errado')),
        ('changed_mind', _('Mudei de ideia')),
        ('other', _('Outro')),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    shipping = models.ForeignKey(
        Shipping,
        on_delete=models.CASCADE,
        related_name='returns'
    )
    reason = models.CharField(max_length=20, choices=REASON_CHOICES)
    description = models.TextField()
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='requested'
    )
    refund_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)]
    )
    return_tracking_code = models.CharField(
        max_length=100,
        blank=True,
        help_text=_('Código de rastreamento da devolução')
    )
    requested_at = models.DateTimeField(auto_now_add=True)
    approved_at = models.DateTimeField(null=True, blank=True)
    refunded_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = _('Devolução')
        verbose_name_plural = _('Devoluções')
        ordering = ['-requested_at']
    
    def __str__(self):
        return f"Devolução de {self.shipping.product.title}"
