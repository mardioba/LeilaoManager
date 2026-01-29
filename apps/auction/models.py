from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator, URLValidator
from django.utils import timezone
from apps.users.models import CustomUser
import uuid


class Category(models.Model):
    """
    Categorias de produtos para leilão
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(unique=True, help_text=_('URL amigável'))
    description = models.TextField(blank=True)
    icon = models.CharField(
        max_length=50,
        blank=True,
        help_text=_('Ícone Bootstrap (ex: bi-box)')
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = _('Categoria')
        verbose_name_plural = _('Categorias')
        ordering = ['name']
    
    def __str__(self):
        return self.name


class Product(models.Model):
    """
    Modelo de produtos para leilão
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Dados básicos
    auctioneer = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='products',
        limit_choices_to={'profile_type': 'auctioneer'}
    )
    title = models.CharField(
        max_length=200,
        help_text=_('Título do produto')
    )
    slug = models.SlugField(
        unique=True,
        help_text=_('URL amigável')
    )
    description = models.TextField(
        help_text=_('Descrição detalhada do produto')
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        related_name='products'
    )
    
    # Dados de leilão
    starting_price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        help_text=_('Preço inicial de lance')
    )
    minimum_increment = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        validators=[MinValueValidator(0.01)],
        help_text=_('Incremento mínimo permitido')
    )
    current_bid = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)],
        help_text=_('Maior lance atual')
    )
    current_winner = models.ForeignKey(
        CustomUser,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='winning_bids',
        limit_choices_to={'profile_type': 'bidder'}
    )
    
    # Timeline
    created_at = models.DateTimeField(auto_now_add=True)
    start_datetime = models.DateTimeField(
        default=timezone.now,
        help_text=_('Quando o leilão começa')
    )
    end_datetime = models.DateTimeField(
        help_text=_('Quando o leilão termina')
    )
    
    # Status
    is_active = models.BooleanField(
        default=True,
        help_text=_('Se o leilão está ativo')
    )
    is_featured = models.BooleanField(
        default=False,
        help_text=_('Destacar no feed')
    )
    
    # Engajamento
    total_bids = models.PositiveIntegerField(default=0)
    total_views = models.PositiveIntegerField(default=0)
    
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('Produto')
        verbose_name_plural = _('Produtos')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['auctioneer', '-created_at']),
            models.Index(fields=['is_active', '-end_datetime']),
            models.Index(fields=['slug']),
        ]
    
    def __str__(self):
        return self.title
    
    def is_ending_soon(self, hours=24):
        """Verifica se o leilão termina em breve"""
        time_remaining = self.end_datetime - timezone.now()
        return time_remaining.total_seconds() < (hours * 3600)
    
    def is_finished(self):
        """Verifica se o leilão foi finalizado"""
        return self.end_datetime <= timezone.now()
    
    def get_time_remaining(self):
        """Retorna o tempo restante em formato legível"""
        remaining = self.end_datetime - timezone.now()
        if remaining.total_seconds() <= 0:
            return "Finalizado"
        
        days = remaining.days
        hours, remainder = divmod(remaining.seconds, 3600)
        minutes, _ = divmod(remainder, 60)
        
        if days > 0:
            return f"{days}d {hours}h"
        elif hours > 0:
            return f"{hours}h {minutes}m"
        else:
            return f"{minutes}m"
    
    def get_next_valid_bid(self):
        """Retorna o valor mínimo para o próximo lance"""
        if self.current_bid == 0:
            return self.starting_price
        return self.current_bid + self.minimum_increment


class ProductImage(models.Model):
    """
    Modelo para armazenar múltiplas imagens de um produto
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='images'
    )
    image = models.ImageField(
        upload_to='products/%Y/%m/',
        help_text=_('Imagem do produto')
    )
    alt_text = models.CharField(
        max_length=200,
        blank=True,
        help_text=_('Texto alternativo da imagem')
    )
    is_primary = models.BooleanField(
        default=False,
        help_text=_('Imagem principal do produto')
    )
    order = models.PositiveIntegerField(
        default=0,
        help_text=_('Ordem de exibição')
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = _('Imagem de Produto')
        verbose_name_plural = _('Imagens de Produtos')
        ordering = ['order', '-uploaded_at']
    
    def __str__(self):
        return f"Imagem de {self.product.title}"


class Bid(models.Model):
    """
    Modelo de lances nos leilões
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='bids'
    )
    bidder = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='bids'
    )
    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        help_text=_('Valor do lance')
    )
    
    # Metadata
    ip_address = models.GenericIPAddressField(
        protocol='both',
        help_text=_('IP do licitante')
    )
    user_agent = models.TextField(
        blank=True,
        help_text=_('User Agent do navegador')
    )
    is_auto_bid = models.BooleanField(
        default=False,
        help_text=_('Lance automático')
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = _('Lance')
        verbose_name_plural = _('Lances')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['product', '-amount']),
            models.Index(fields=['bidder', '-created_at']),
        ]
    
    def __str__(self):
        return f"Lance de {self.bidder.username} - R$ {self.amount}"
    
    def is_valid(self):
        """Verifica se o lance é válido"""
        next_valid = self.product.get_next_valid_bid()
        return self.amount >= next_valid
    
    def is_winning_bid(self):
        """Verifica se este é o lance vencedor"""
        return self.product.current_bid == self.amount and self.product.current_winner == self.bidder


class BidHistory(models.Model):
    """
    Histórico de mudanças de lances (para auditoria)
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    bid = models.ForeignKey(
        Bid,
        on_delete=models.CASCADE,
        related_name='history'
    )
    previous_winner = models.ForeignKey(
        CustomUser,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='bid_history_as_previous_winner'
    )
    previous_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )
    new_winner = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='bid_history_as_new_winner'
    )
    new_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = _('Histórico de Lance')
        verbose_name_plural = _('Históricos de Lances')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Histórico do lance {self.bid.id}"


class Watch(models.Model):
    """
    Favoritos/Observados do usuário
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='watching'
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='watchers'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = _('Favorito')
        verbose_name_plural = _('Favoritos')
        ordering = ['-created_at']
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'product'],
                name='unique_watch'
            )
        ]
    
    def __str__(self):
        return f"{self.user.username} observando {self.product.title}"


class FAQ(models.Model):
    """
    Perguntas frequentes dinâmicas
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='faqs'
    )
    question = models.CharField(max_length=500)
    answer = models.TextField()
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('FAQ')
        verbose_name_plural = _('FAQs')
        ordering = ['order', '-created_at']
    
    def __str__(self):
        return self.question
