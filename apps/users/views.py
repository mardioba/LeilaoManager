from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.views.decorators.http import require_http_methods
from django.http import JsonResponse
from .forms import CustomUserCreationForm, UserProfileForm
from .models import CustomUser, UserNotification
import logging

logger = logging.getLogger(__name__)


def register(request):
    """Registro de novo usuário"""
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, 'Conta criada com sucesso! Faça login para continuar.')
            return redirect('login')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = CustomUserCreationForm()
    
    return render(request, 'users/register.html', {'form': form})


def login_view(request):
    """Login de usuário"""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f'Bem-vindo, {user.first_name or user.username}!')
            next_url = request.GET.get('next', 'home')
            return redirect(next_url)
        else:
            messages.error(request, 'Usuário ou senha inválidos.')
    
    return render(request, 'users/login.html')


def logout_view(request):
    """Logout de usuário"""
    logout(request)
    messages.success(request, 'Você foi desconectado com sucesso.')
    return redirect('home')


@login_required(login_url='login')
def profile(request, user_id=None):
    """Visualizar perfil do usuário"""
    if user_id:
        user = get_object_or_404(CustomUser, id=user_id)
    else:
        user = request.user
    
    context = {
        'profile_user': user,
        'is_owner': user == request.user,
    }
    
    if user.is_auctioneer():
        context['seller_stats'] = user.get_seller_stats()
    
    return render(request, 'users/profile.html', context)


@login_required(login_url='login')
def edit_profile(request):
    """Editar perfil do usuário"""
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Perfil atualizado com sucesso!')
            return redirect('profile')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = UserProfileForm(instance=request.user)
    
    return render(request, 'users/edit_profile.html', {'form': form})


@login_required(login_url='login')
def notifications(request):
    """Visualizar notificações do usuário"""
    user_notifications = request.user.notifications.all()
    unread_count = user_notifications.filter(is_read=False).count()
    
    context = {
        'notifications': user_notifications,
        'unread_count': unread_count,
    }
    
    return render(request, 'users/notifications.html', context)


@login_required(login_url='login')
@require_http_methods(['POST'])
def mark_notification_as_read(request, notification_id):
    """Marcar notificação como lida (AJAX)"""
    notification = get_object_or_404(UserNotification, id=notification_id, user=request.user)
    notification.is_read = True
    notification.save()
    
    return JsonResponse({'status': 'success', 'message': 'Notificação marcada como lida'})


@login_required(login_url='login')
@require_http_methods(['POST'])
def mark_all_notifications_as_read(request):
    """Marcar todas as notificações como lidas (AJAX)"""
    request.user.notifications.filter(is_read=False).update(is_read=True)
    
    return JsonResponse({'status': 'success', 'message': 'Todas as notificações foram marcadas como lidas'})
