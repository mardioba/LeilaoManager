from django import forms
from .models import Message, SupportTicket, Feedback, ContactForm


class MessageForm(forms.ModelForm):
    """Formulário de mensagem"""
    
    class Meta:
        model = Message
        fields = ['subject', 'content']
        widgets = {
            'subject': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Assunto'}),
            'content': forms.Textarea(attrs={'class': 'form-control', 'rows': 5, 'placeholder': 'Sua mensagem'}),
        }


class SupportTicketForm(forms.ModelForm):
    """Formulário de ticket de suporte"""
    
    class Meta:
        model = SupportTicket
        fields = ['category', 'subject', 'description', 'priority']
        widgets = {
            'category': forms.Select(attrs={'class': 'form-select'}),
            'subject': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Assunto do ticket'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 5, 'placeholder': 'Descrição detalhada do problema'}),
            'priority': forms.Select(attrs={'class': 'form-select'}),
        }


class TicketCommentForm(forms.Form):
    """Formulário para comentar em ticket"""
    content = forms.CharField(
        label='Comentário',
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Adicione um comentário'}),
        max_length=1000
    )
    is_internal = forms.BooleanField(
        label='Comentário interno (visível apenas para staff)',
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )


class FeedbackForm(forms.ModelForm):
    """Formulário de feedback"""
    
    class Meta:
        model = Feedback
        fields = ['feedback_type', 'title', 'description']
        widgets = {
            'feedback_type': forms.Select(attrs={'class': 'form-select'}),
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Título do feedback'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 5, 'placeholder': 'Descreva seu feedback detalhadamente'}),
        }


class ContactFormForm(forms.ModelForm):
    """Formulário de contato"""
    
    class Meta:
        model = ContactForm
        fields = ['name', 'email', 'phone', 'subject', 'message']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Seu nome'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Seu email'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Telefone (opcional)'}),
            'subject': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Assunto'}),
            'message': forms.Textarea(attrs={'class': 'form-control', 'rows': 5, 'placeholder': 'Sua mensagem'}),
        }
