from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_http_methods, require_POST
from django.http import JsonResponse
from django.db.models import Q
from django.core.paginator import Paginator
from django.utils import timezone
from .models import Product, Bid, Category, Watch, ProductImage, FAQ
from .forms import ProductForm, BidForm, ProductImageForm
from apps.shipping.models import ShippingRegion
import logging

logger = logging.getLogger(__name__)


def product_list(request):
    """Lista de produtos em leilão"""
    products = Product.objects.filter(is_active=True).select_related('auctioneer', 'category')
    
    # Filtros
    search = request.GET.get('search', '')
    category = request.GET.get('category', '')
    sort = request.GET.get('sort', '-created_at')
    
    if search:
        products = products.filter(
            Q(title__icontains=search) | 
            Q(description__icontains=search)
        )
    
    if category:
        products = products.filter(category__slug=category)
    
    products = products.order_by(sort)
    
    # Paginação
    paginator = Paginator(products, 20)
    page = request.GET.get('page', 1)
    products = paginator.get_page(page)
    
    categories = Category.objects.filter(is_active=True)
    
    context = {
        'products': products,
        'categories': categories,
        'search': search,
        'selected_category': category,
        'sort': sort,
    }
    
    return render(request, 'auction/product_list.html', context)


def product_detail(request, slug):
    """Detalhes de um produto"""
    product = get_object_or_404(Product, slug=slug)
    
    # Incrementar visualizações
    product.total_views += 1
    product.save(update_fields=['total_views'])
    
    # Obter lances
    bids = product.bids.all().order_by('-amount')[:10]
    
    # Verifica se o usuário está observando
    is_watching = False
    if request.user.is_authenticated:
        is_watching = Watch.objects.filter(user=request.user, product=product).exists()
    
    # Form de lance
    bid_form = None
    if request.user.is_authenticated and request.user != product.auctioneer:
        bid_form = BidForm(product=product)
    
    # FAQ da categoria
    faqs = FAQ.objects.filter(category=product.category, is_active=True)
    
    context = {
        'product': product,
        'bids': bids,
        'bid_form': bid_form,
        'is_watching': is_watching,
        'faqs': faqs,
        'next_valid_bid': product.get_next_valid_bid(),
        'time_remaining': product.get_time_remaining(),
    }
    
    return render(request, 'auction/product_detail.html', context)


@login_required(login_url='login')
def create_product(request):
    """Criar novo produto"""
    if not request.user.is_auctioneer():
        messages.error(request, 'Você não tem permissão para criar leilões.')
        return redirect('home')
    
    if request.method == 'POST':
        form = ProductForm(request.POST)
        if form.is_valid():
            product = form.save(commit=False)
            product.auctioneer = request.user
            product.current_bid = product.starting_price
            product.save()
            
            messages.success(request, 'Produto criado com sucesso!')
            return redirect('edit_product', slug=product.slug)
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = ProductForm()
    
    context = {
        'form': form,
        'title': 'Criar Novo Produto',
    }
    
    return render(request, 'auction/create_product.html', context)


@login_required(login_url='login')
def edit_product(request, slug):
    """Editar produto"""
    product = get_object_or_404(Product, slug=slug)
    
    if product.auctioneer != request.user:
        messages.error(request, 'Você não tem permissão para editar este produto.')
        return redirect('product_detail', slug=slug)
    
    if request.method == 'POST':
        form = ProductForm(request.POST, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, 'Produto atualizado com sucesso!')
            return redirect('product_detail', slug=product.slug)
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = ProductForm(instance=product)
    
    context = {
        'form': form,
        'product': product,
        'title': 'Editar Produto',
    }
    
    return render(request, 'auction/edit_product.html', context)


@login_required(login_url='login')
@require_POST
def place_bid(request, slug):
    """Fazer um lance"""
    product = get_object_or_404(Product, slug=slug)
    
    if product.auctioneer == request.user:
        messages.error(request, 'Você não pode fazer lances em seus próprios produtos.')
        return redirect('product_detail', slug=slug)
    
    if product.is_finished():
        messages.error(request, 'Este leilão já foi finalizado.')
        return redirect('product_detail', slug=slug)
    
    form = BidForm(request.POST, product=product)
    
    if form.is_valid():
        bid = form.save(commit=False)
        bid.product = product
        bid.bidder = request.user
        bid.ip_address = get_client_ip(request)
        bid.user_agent = request.META.get('HTTP_USER_AGENT', '')
        
        # Atualizar produto
        old_winner = product.current_winner
        old_amount = product.current_bid
        
        product.current_bid = bid.amount
        product.current_winner = request.user
        product.total_bids += 1
        
        bid.save()
        product.save()
        
        # Criar registro de histórico
        if old_winner:
            from .models import BidHistory
            BidHistory.objects.create(
                bid=bid,
                previous_winner=old_winner,
                previous_amount=old_amount,
                new_winner=request.user,
                new_amount=bid.amount,
            )
        
        # Notificar usuário anterior
        if old_winner and old_winner != request.user:
            from apps.users.models import UserNotification
            UserNotification.objects.create(
                user=old_winner,
                notification_type='bid_outbid',
                title='Lance Superado!',
                message=f'Você foi superado no leilão de "{product.title}"',
                link=f'/auction/{product.slug}/',
            )
        
        messages.success(request, f'Lance de R$ {bid.amount} registrado com sucesso!')
        return redirect('product_detail', slug=slug)
    else:
        for field, errors in form.errors.items():
            for error in errors:
                messages.error(request, str(error))
        return redirect('product_detail', slug=slug)


@login_required(login_url='login')
@require_POST
def toggle_watch(request, slug):
    """Adicionar/remover dos favoritos"""
    product = get_object_or_404(Product, slug=slug)
    
    watch, created = Watch.objects.get_or_create(user=request.user, product=product)
    
    if not created:
        watch.delete()
        message = 'Removido dos favoritos'
        is_watching = False
    else:
        message = 'Adicionado aos favoritos'
        is_watching = True
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'status': 'success',
            'message': message,
            'is_watching': is_watching,
        })
    
    messages.success(request, message)
    return redirect('product_detail', slug=slug)


@login_required(login_url='login')
def my_watches(request):
    """Produtos que estou observando"""
    watches = Watch.objects.filter(user=request.user).select_related('product')
    
    context = {
        'watches': watches,
    }
    
    return render(request, 'auction/my_watches.html', context)


def faq_list(request):
    """Lista de FAQs"""
    faqs = FAQ.objects.filter(is_active=True).select_related('category').order_by('order', '-created_at')
    
    # Agrupar por categoria
    categories = {}
    for faq in faqs:
        category_name = faq.category.name if faq.category else 'Geral'
        if category_name not in categories:
            categories[category_name] = []
        categories[category_name].append(faq)
    
    context = {
        'categories': categories,
        'all_faqs': faqs,
    }
    
    return render(request, 'auction/faq.html', context)


def get_shipping_info(request, slug):
    """Obter informações de frete (AJAX)"""
    product = get_object_or_404(Product, slug=slug)
    state = request.GET.get('state', '')
    
    if not state:
        return JsonResponse({'error': 'Estado não informado'}, status=400)
    
    try:
        region = ShippingRegion.objects.get(states__icontains=state, is_active=True)
        return JsonResponse({
            'region_name': region.name,
            'base_cost': str(region.base_cost),
            'estimated_days': region.estimated_days,
        })
    except ShippingRegion.DoesNotExist:
        return JsonResponse({'error': 'Região não encontrada'}, status=404)


def get_client_ip(request):
    """Obter IP do cliente"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip
