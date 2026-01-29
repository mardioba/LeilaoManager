from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Shipping, ShippingRegion
from apps.auction.models import Product


@login_required(login_url='login')
def checkout(request, slug):
    """Checkout com seleção de frete"""
    product = get_object_or_404(Product, slug=slug)
    
    # Verificar se é vencedor
    if product.current_winner != request.user:
        messages.error(request, 'Você não é o vencedor deste leilão.')
        return redirect('product_detail', slug=slug)
    
    # Verificar se já existe shipping
    try:
        shipping = Shipping.objects.get(product=product)
        return redirect('shipping_detail', shipping_id=shipping.id)
    except Shipping.DoesNotExist:
        pass
    
    if request.method == 'POST':
        region_id = request.POST.get('region_id')
        delivery_address = request.POST.get('delivery_address')
        delivery_city = request.POST.get('delivery_city')
        delivery_state = request.POST.get('delivery_state')
        delivery_zip_code = request.POST.get('delivery_zip_code')
        delivery_recipient_name = request.POST.get('delivery_recipient_name')
        delivery_recipient_phone = request.POST.get('delivery_recipient_phone', '')
        
        try:
            region = ShippingRegion.objects.get(id=region_id, is_active=True)
            
            shipping = Shipping.objects.create(
                product=product,
                winner=request.user,
                auctioneer=product.auctioneer,
                region=region,
                shipping_cost=region.base_cost,
                final_bid_amount=product.current_bid,
                total_value=product.current_bid + region.base_cost,
                delivery_address=delivery_address,
                delivery_city=delivery_city,
                delivery_state=delivery_state,
                delivery_zip_code=delivery_zip_code,
                delivery_recipient_name=delivery_recipient_name,
                delivery_recipient_phone=delivery_recipient_phone,
            )
            
            messages.success(request, 'Frete configurado com sucesso! Prossiga para o pagamento.')
            return redirect('shipping_detail', shipping_id=shipping.id)
        
        except ShippingRegion.DoesNotExist:
            messages.error(request, 'Região não encontrada.')
    
    regions = ShippingRegion.objects.filter(is_active=True)
    
    context = {
        'product': product,
        'regions': regions,
        'user_state': request.user.state,
    }
    
    return render(request, 'shipping/checkout.html', context)


@login_required(login_url='login')
def shipping_detail(request, shipping_id):
    """Detalhes do frete"""
    shipping = get_object_or_404(Shipping, id=shipping_id)
    
    # Verificar permissão
    if request.user not in [shipping.winner, shipping.auctioneer] and not request.user.is_staff:
        messages.error(request, 'Você não tem permissão para visualizar este frete.')
        return redirect('home')
    
    context = {
        'shipping': shipping,
    }
    
    return render(request, 'shipping/shipping_detail.html', context)


@login_required(login_url='login')
def my_shipments(request):
    """Meus envios (como vendedor)"""
    shipments = Shipping.objects.filter(auctioneer=request.user).order_by('-created_at')
    
    context = {
        'shipments': shipments,
    }
    
    return render(request, 'shipping/my_shipments.html', context)


@login_required(login_url='login')
def my_purchases(request):
    """Minhas compras (como comprador)"""
    purchases = Shipping.objects.filter(winner=request.user).order_by('-created_at')
    
    context = {
        'purchases': purchases,
    }
    
    return render(request, 'shipping/my_purchases.html', context)
