from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum, Count, Avg
from django.utils import timezone
from apps.auction.models import Product, Bid
from apps.shipping.models import Shipping
from apps.messaging.models import Message, SupportTicket


@login_required(login_url='login')
def auctioneer_dashboard(request):
    """Dashboard do leiloeiro"""
    if not request.user.is_auctioneer():
        messages.error(request, 'Você não tem permissão de acesso.')
        return redirect('home')
    
    # Estatísticas de produtos
    products = Product.objects.filter(auctioneer=request.user)
    active_products = products.filter(is_active=True)
    finished_products = products.filter(is_active=False)
    
    # Estatísticas de lances
    total_bids = Bid.objects.filter(product__auctioneer=request.user).count()
    avg_bids_per_product = Bid.objects.filter(product__auctioneer=request.user).values('product').annotate(count=Count('id')).aggregate(Avg('count'))['count__avg'] or 0
    
    # Faturamento
    shipments = Shipping.objects.filter(auctioneer=request.user)
    total_revenue = shipments.aggregate(Sum('final_bid_amount'))['final_bid_amount__sum'] or 0
    total_shipping = shipments.aggregate(Sum('shipping_cost'))['shipping_cost__sum'] or 0
    
    # Produtos com mais lances
    top_products = active_products.annotate(bid_count=Count('bids')).order_by('-bid_count')[:5]
    
    # Últimos lances
    recent_bids = Bid.objects.filter(product__auctioneer=request.user).select_related('product', 'bidder').order_by('-created_at')[:10]
    
    # Leilões terminando
    ending_soon = active_products.filter(
        end_datetime__lte=timezone.now() + timezone.timedelta(hours=24),
        end_datetime__gt=timezone.now()
    ).order_by('end_datetime')
    
    context = {
        'total_products': products.count(),
        'active_products': active_products.count(),
        'finished_products': finished_products.count(),
        'total_bids': total_bids,
        'avg_bids_per_product': round(avg_bids_per_product, 1),
        'total_revenue': total_revenue,
        'total_shipping': total_shipping,
        'top_products': top_products,
        'recent_bids': recent_bids,
        'ending_soon': ending_soon,
    }
    
    return render(request, 'dashboard/auctioneer_dashboard.html', context)


@login_required(login_url='login')
def bidder_dashboard(request):
    """Dashboard do licitante"""
    # Meus lances
    my_bids = Bid.objects.filter(bidder=request.user).select_related('product').order_by('-created_at')
    
    # Produtos que estou ganhando
    winning_bids = my_bids.filter(product__current_winner=request.user)
    
    # Minhas compras
    my_purchases = Shipping.objects.filter(winner=request.user).select_related('product')
    
    # Produtos favoritos
    watching = request.user.watching.all().select_related('product')
    
    # Estatísticas
    total_bids_placed = my_bids.count()
    active_bids = winning_bids.filter(product__is_active=True).count()
    completed_purchases = my_purchases.filter(status='delivered').count()
    
    context = {
        'total_bids_placed': total_bids_placed,
        'active_bids': active_bids,
        'completed_purchases': completed_purchases,
        'my_bids': my_bids[:10],
        'winning_bids': winning_bids,
        'my_purchases': my_purchases,
        'watching': watching,
    }
    
    return render(request, 'dashboard/bidder_dashboard.html', context)


@login_required(login_url='login')
def admin_dashboard(request):
    """Dashboard administrativo"""
    if not request.user.is_staff:
        messages.error(request, 'Você não tem permissão de acesso.')
        return redirect('home')
    
    # Estatísticas gerais
    total_users = request.user.__class__.objects.count()
    total_products = Product.objects.count()
    total_bids = Bid.objects.count()
    total_shipments = Shipping.objects.count()
    
    # Faturamento
    total_revenue = Shipping.objects.aggregate(Sum('final_bid_amount'))['final_bid_amount__sum'] or 0
    
    # Últimos tickets abertos
    open_tickets = SupportTicket.objects.filter(status='open').order_by('-created_at')[:5]
    
    context = {
        'total_users': total_users,
        'total_products': total_products,
        'total_bids': total_bids,
        'total_shipments': total_shipments,
        'total_revenue': total_revenue,
        'open_tickets': open_tickets,
    }
    
    return render(request, 'dashboard/admin_dashboard.html', context)
