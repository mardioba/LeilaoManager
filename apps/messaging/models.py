from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.users.models import CustomUser
import uuid


class Message(models.Model):
    """
    Sistema de mensagens entre usuários (leiloeiro e licitante)
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    sender = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='sent_messages'
    )
    recipient = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='received_messages'
    )
    subject = models.CharField(
        max_length=200,
        help_text=_('Assunto da mensagem')
    )
    content = models.TextField(
        help_text=_('Corpo da mensagem')
    )
    
    # Status
    is_read = models.BooleanField(default=False)
    is_archived = models.BooleanField(default=False)
    
    # Relacionado ao leilão (opcional)
    related_product_id = models.CharField(
        max_length=100,
        blank=True,
        help_text=_('ID do produto relacionado')
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    read_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('Mensagem')
        verbose_name_plural = _('Mensagens')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['recipient', '-created_at']),
            models.Index(fields=['sender', '-created_at']),
            models.Index(fields=['is_read']),
        ]
    
    def __str__(self):
        return f"{self.subject} - {self.sender.username} → {self.recipient.username}"
    
    def mark_as_read(self):
        """Marca a mensagem como lida"""
        if not self.is_read:
            from django.utils import timezone
            self.is_read = True
            self.read_at = timezone.now()
            self.save()
    
    def mark_as_unread(self):
        """Marca a mensagem como não lida"""
        if self.is_read:
            self.is_read = False
            self.read_at = None
            self.save()


class MessageAttachment(models.Model):
    """
    Anexos de mensagens
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    message = models.ForeignKey(
        Message,
        on_delete=models.CASCADE,
        related_name='attachments'
    )
    file = models.FileField(
        upload_to='message_attachments/%Y/%m/',
        help_text=_('Arquivo anexado')
    )
    file_name = models.CharField(
        max_length=255,
        help_text=_('Nome do arquivo')
    )
    file_size = models.PositiveIntegerField(
        help_text=_('Tamanho em bytes')
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = _('Anexo de Mensagem')
        verbose_name_plural = _('Anexos de Mensagens')
        ordering = ['uploaded_at']
    
    def __str__(self):
        return f"Anexo: {self.file_name}"


class SupportTicket(models.Model):
    """
    Sistema de tickets de suporte
    """
    PRIORITY_CHOICES = [
        ('low', _('Baixa')),
        ('medium', _('Média')),
        ('high', _('Alta')),
        ('urgent', _('Urgente')),
    ]
    
    STATUS_CHOICES = [
        ('open', _('Aberto')),
        ('in_progress', _('Em Andamento')),
        ('waiting_user', _('Aguardando Usuário')),
        ('resolved', _('Resolvido')),
        ('closed', _('Fechado')),
    ]
    
    CATEGORY_CHOICES = [
        ('product', _('Produto/Leilão')),
        ('bid', _('Lance')),
        ('payment', _('Pagamento')),
        ('shipping', _('Frete')),
        ('account', _('Conta')),
        ('other', _('Outro')),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    ticket_number = models.CharField(
        max_length=20,
        unique=True,
        help_text=_('Número do ticket')
    )
    user = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='support_tickets'
    )
    category = models.CharField(
        max_length=20,
        choices=CATEGORY_CHOICES,
        help_text=_('Categoria do ticket')
    )
    subject = models.CharField(
        max_length=200,
        help_text=_('Assunto')
    )
    description = models.TextField(
        help_text=_('Descrição detalhada do problema')
    )
    priority = models.CharField(
        max_length=20,
        choices=PRIORITY_CHOICES,
        default='medium'
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='open'
    )
    
    # Assignado a um agente de suporte
    assigned_to = models.ForeignKey(
        CustomUser,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_tickets',
        limit_choices_to={'is_staff': True}
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = _('Ticket de Suporte')
        verbose_name_plural = _('Tickets de Suporte')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['status']),
            models.Index(fields=['priority']),
        ]
    
    def __str__(self):
        return f"#{self.ticket_number} - {self.subject}"
    
    def mark_as_resolved(self):
        """Marca o ticket como resolvido"""
        from django.utils import timezone
        self.status = 'resolved'
        self.resolved_at = timezone.now()
        self.save()


class TicketComment(models.Model):
    """
    Comentários em tickets de suporte
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    ticket = models.ForeignKey(
        SupportTicket,
        on_delete=models.CASCADE,
        related_name='comments'
    )
    author = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='ticket_comments'
    )
    content = models.TextField()
    is_internal = models.BooleanField(
        default=False,
        help_text=_('Comentário visível apenas para staff')
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('Comentário de Ticket')
        verbose_name_plural = _('Comentários de Tickets')
        ordering = ['created_at']
    
    def __str__(self):
        return f"Comentário de {self.author.username} em #{self.ticket.ticket_number}"


class Feedback(models.Model):
    """
    Feedback geral dos usuários
    """
    TYPE_CHOICES = [
        ('bug', _('Bug/Erro')),
        ('feature', _('Sugestão de Feature')),
        ('improvement', _('Melhoria')),
        ('general', _('Feedback Geral')),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        CustomUser,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='feedbacks'
    )
    feedback_type = models.CharField(
        max_length=20,
        choices=TYPE_CHOICES
    )
    title = models.CharField(max_length=200)
    description = models.TextField()
    email = models.EmailField(
        blank=True,
        help_text=_('Email de contato (se não logado)')
    )
    is_resolved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = _('Feedback')
        verbose_name_plural = _('Feedbacks')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.get_feedback_type_display()} - {self.title}"


class ContactForm(models.Model):
    """
    Formulário de contato geral
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True)
    subject = models.CharField(max_length=200)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = _('Formulário de Contato')
        verbose_name_plural = _('Formulários de Contato')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} - {self.subject}"
