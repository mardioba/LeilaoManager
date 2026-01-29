from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import Message, SupportTicket, TicketComment, Feedback, ContactForm
from .forms import MessageForm, SupportTicketForm, TicketCommentForm, FeedbackForm, ContactFormForm
import logging

logger = logging.getLogger(__name__)


@login_required(login_url='login')
def inbox(request):
    """Caixa de entrada de mensagens"""
    messages_list = Message.objects.filter(recipient=request.user).order_by('-created_at')
    unread_count = messages_list.filter(is_read=False).count()
    
    context = {
        'messages': messages_list,
        'unread_count': unread_count,
    }
    
    return render(request, 'messaging/inbox.html', context)


@login_required(login_url='login')
def sent_messages(request):
    """Mensagens enviadas"""
    sent = Message.objects.filter(sender=request.user).order_by('-created_at')
    
    context = {
        'messages': sent,
    }
    
    return render(request, 'messaging/sent.html', context)


@login_required(login_url='login')
def message_detail(request, message_id):
    """Detalhes da mensagem"""
    message = get_object_or_404(Message, id=message_id)
    
    if message.recipient != request.user and message.sender != request.user:
        messages.error(request, 'Você não tem permissão para visualizar esta mensagem.')
        return redirect('inbox')
    
    # Marcar como lida
    if message.recipient == request.user:
        message.mark_as_read()
    
    context = {
        'message': message,
    }
    
    return render(request, 'messaging/message_detail.html', context)


@login_required(login_url='login')
def send_message(request, user_id=None):
    """Enviar mensagem"""
    if request.method == 'POST':
        form = MessageForm(request.POST)
        if form.is_valid():
            message = form.save(commit=False)
            message.sender = request.user
            
            if user_id:
                from apps.users.models import CustomUser
                recipient = get_object_or_404(CustomUser, id=user_id)
                message.recipient = recipient
            
            message.save()
            messages.success(request, 'Mensagem enviada com sucesso!')
            return redirect('inbox')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = MessageForm()
    
    context = {
        'form': form,
    }
    
    return render(request, 'messaging/send_message.html', context)


@login_required(login_url='login')
def support_tickets(request):
    """Meus tickets de suporte"""
    tickets = SupportTicket.objects.filter(user=request.user).order_by('-created_at')
    
    context = {
        'tickets': tickets,
    }
    
    return render(request, 'messaging/support_tickets.html', context)


@login_required(login_url='login')
def create_ticket(request):
    """Criar novo ticket de suporte"""
    if request.method == 'POST':
        form = SupportTicketForm(request.POST)
        if form.is_valid():
            ticket = form.save(commit=False)
            ticket.user = request.user
            
            # Gerar número de ticket
            import uuid
            ticket.ticket_number = f"#{str(uuid.uuid4())[:8].upper()}"
            
            ticket.save()
            messages.success(request, f'Ticket criado com sucesso! Número: {ticket.ticket_number}')
            return redirect('ticket_detail', ticket_id=ticket.id)
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = SupportTicketForm()
    
    context = {
        'form': form,
    }
    
    return render(request, 'messaging/create_ticket.html', context)


@login_required(login_url='login')
def ticket_detail(request, ticket_id):
    """Detalhes do ticket"""
    ticket = get_object_or_404(SupportTicket, id=ticket_id)
    
    if ticket.user != request.user and not request.user.is_staff:
        messages.error(request, 'Você não tem permissão para visualizar este ticket.')
        return redirect('support_tickets')
    
    comments = ticket.comments.all().order_by('created_at')
    
    if request.method == 'POST':
        form = TicketCommentForm(request.POST)
        if form.is_valid():
            comment = TicketComment.objects.create(
                ticket=ticket,
                author=request.user,
                content=form.cleaned_data['content'],
                is_internal=form.cleaned_data.get('is_internal', False),
            )
            messages.success(request, 'Comentário adicionado com sucesso!')
            return redirect('ticket_detail', ticket_id=ticket.id)
    else:
        form = TicketCommentForm()
    
    context = {
        'ticket': ticket,
        'comments': comments,
        'form': form,
    }
    
    return render(request, 'messaging/ticket_detail.html', context)


def feedback_form_view(request):
    """Formulário de feedback"""
    if request.method == 'POST':
        form = FeedbackForm(request.POST)
        if form.is_valid():
            feedback = form.save(commit=False)
            if request.user.is_authenticated:
                feedback.user = request.user
            feedback.save()
            messages.success(request, 'Obrigado por seu feedback!')
            return redirect('home')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = FeedbackForm()
    
    context = {
        'form': form,
    }
    
    return render(request, 'messaging/feedback.html', context)


def contact_form_view(request):
    """Formulário de contato"""
    if request.method == 'POST':
        form = ContactFormForm(request.POST)
        if form.is_valid():
            contact = form.save()
            messages.success(request, 'Mensagem enviada com sucesso! Entraremos em contato em breve.')
            return redirect('home')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = ContactFormForm()
        if request.user.is_authenticated:
            form.fields['name'].initial = request.user.get_full_name()
            form.fields['email'].initial = request.user.email
    
    context = {
        'form': form,
    }
    
    return render(request, 'messaging/contact.html', context)
