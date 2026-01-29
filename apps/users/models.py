from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, RegexValidator
from django.utils.translation import gettext_lazy as _
import uuid


class CustomUser(AbstractUser):
    """
    Modelo customizado de usuário que estende AbstractUser.
    Diferencia entre Leiloeiros e Licitantes/Clientes.
    """
    
    PROFILE_CHOICES = [
        ('auctioneer', _('Leiloeiro')),
        ('bidder', _('Licitante')),
        ('admin', _('Administrador')),
    ]
    
    # Campos base
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    profile_type = models.CharField(
        max_length=20,
        choices=PROFILE_CHOICES,
        default='bidder',
        help_text=_('Tipo de perfil do usuário')
    )
    
    # Perfil pessoal
    bio = models.TextField(
        blank=True,
        max_length=500,
        help_text=_('Biografia do usuário')
    )
    avatar = models.ImageField(
        upload_to='avatars/%Y/%m/',
        null=True,
        blank=True,
        help_text=_('Foto de perfil do usuário')
    )
    phone = models.CharField(
        max_length=20,
        blank=True,
        validators=[
            RegexValidator(
                regex=r'^\+?1?\d{9,15}$',
                message=_('Número de telefone inválido')
            )
        ]
    )
    cpf_cnpj = models.CharField(
        max_length=20,
        unique=True,
        null=True,
        blank=True,
        help_text=_('CPF ou CNPJ do usuário')
    )
    
    # Verificação e status
    is_verified = models.BooleanField(
        default=False,
        help_text=_('Email verificado')
    )
    is_active_seller = models.BooleanField(
        default=False,
        help_text=_('Autorizado a ser leiloeiro')
    )
    
    # Dados de endereço
    address = models.CharField(
        max_length=255,
        blank=True,
        help_text=_('Endereço residencial')
    )
    city = models.CharField(
        max_length=100,
        blank=True,
        help_text=_('Cidade')
    )
    state = models.CharField(
        max_length=2,
        blank=True,
        help_text=_('Estado/UF')
    )
    zip_code = models.CharField(
        max_length=10,
        blank=True,
        validators=[
            RegexValidator(
                regex=r'^\d{5}-?\d{3}$',
                message=_('CEP inválido')
            )
        ],
        help_text=_('CEP (formato: XXXXX-XXX)')
    )
    
    # Rating e reputação
    rating = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        default=0.00,
        validators=[MinValueValidator(0), ],
        help_text=_('Avaliação média do usuário (0-5)')
    )
    total_ratings = models.PositiveIntegerField(
        default=0,
        help_text=_('Total de avaliações recebidas')
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_login_ip = models.GenericIPAddressField(
        null=True,
        blank=True,
        protocol='both'
    )
    
    class Meta:
        verbose_name = _('Usuário')
        verbose_name_plural = _('Usuários')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['email']),
            models.Index(fields=['cpf_cnpj']),
            models.Index(fields=['profile_type']),
        ]
    
    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.get_profile_type_display()})"
    
    def is_auctioneer(self):
        """Verifica se o usuário é um leiloeiro"""
        return self.profile_type == 'auctioneer' and self.is_active_seller
    
    def is_bidder(self):
        """Verifica se o usuário é um licitante"""
        return self.profile_type == 'bidder'
    
    def get_average_rating(self):
        """Retorna a avaliação média do usuário"""
        return round(self.rating, 2) if self.total_ratings > 0 else 0
    
    def get_seller_stats(self):
        """Retorna estatísticas do leiloeiro"""
        from apps.auction.models import Product
        products = Product.objects.filter(auctioneer=self)
        return {
            'total_products': products.count(),
            'active_products': products.filter(is_active=True).count(),
            'finished_products': products.filter(is_active=False).count(),
        }


class UserVerification(models.Model):
    """
    Modelo para rastrear verificações de email e telefone
    """
    user = models.OneToOneField(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='verification'
    )
    email_verified = models.BooleanField(default=False)
    email_verified_at = models.DateTimeField(null=True, blank=True)
    phone_verified = models.BooleanField(default=False)
    phone_verified_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('Verificação de Usuário')
        verbose_name_plural = _('Verificações de Usuários')
    
    def __str__(self):
        return f"Verificação de {self.user.username}"


class UserNotification(models.Model):
    """
    Modelo para notificações do sistema
    """
    NOTIFICATION_TYPES = [
        ('bid_outbid', _('Superado em lance')),
        ('auction_ending', _('Leilão terminando')),
        ('auction_won', _('Leilão ganho')),
        ('message_received', _('Mensagem recebida')),
        ('product_listed', _('Produto listado')),
        ('order_shipped', _('Pedido enviado')),
    ]
    
    user = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='notifications'
    )
    notification_type = models.CharField(
        max_length=30,
        choices=NOTIFICATION_TYPES
    )
    title = models.CharField(max_length=200)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    link = models.CharField(
        max_length=500,
        blank=True,
        help_text=_('URL para redirecionar')
    )
    created_at = models.DateTimeField(auto_now_add=True)
    read_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = _('Notificação')
        verbose_name_plural = _('Notificações')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['is_read']),
        ]
    
    def __str__(self):
        return f"{self.title} - {self.user.username}"


class UserRating(models.Model):
    """
    Modelo para avaliações de usuários
    """
    RATING_CHOICES = [
        (1, _('Muito ruim')),
        (2, _('Ruim')),
        (3, _('Neutro')),
        (4, _('Bom')),
        (5, _('Excelente')),
    ]
    
    from_user = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='given_ratings'
    )
    to_user = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='received_ratings'
    )
    rating = models.IntegerField(choices=RATING_CHOICES)
    comment = models.TextField(
        blank=True,
        max_length=1000,
        help_text=_('Comentário sobre a transação')
    )
    auction_id = models.CharField(
        max_length=100,
        blank=True,
        help_text=_('ID do leilão relacionado')
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('Avaliação')
        verbose_name_plural = _('Avaliações')
        ordering = ['-created_at']
        constraints = [
            models.UniqueConstraint(
                fields=['from_user', 'to_user', 'auction_id'],
                name='unique_rating_per_auction'
            )
        ]
    
    def __str__(self):
        return f"{self.from_user.username} → {self.to_user.username}: {self.get_rating_display()}"
