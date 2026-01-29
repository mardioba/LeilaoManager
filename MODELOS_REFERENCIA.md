# 📋 REFERÊNCIA RÁPIDA - Modelos Principais

## Estrutura Resumida dos Modelos

### CustomUser
```python
id: UUID (primary key)
username: CharField
email: EmailField
profile_type: [auctioneer | bidder | admin]
is_verified: Boolean
is_active_seller: Boolean
avatar: ImageField
rating: Decimal (0-5)
created_at: DateTime
```

### Product (Leilão)
```python
id: UUID
auctioneer: FK(CustomUser)
title: CharField
slug: SlugField
description: TextField
category: FK(Category)
starting_price: Decimal
minimum_increment: Decimal
current_bid: Decimal
current_winner: FK(CustomUser)
start_datetime: DateTime
end_datetime: DateTime
is_active: Boolean
total_bids: Integer
total_views: Integer
created_at: DateTime
```

### Bid (Lance)
```python
id: UUID
product: FK(Product)
bidder: FK(CustomUser)
amount: Decimal
ip_address: GenericIPAddressField
is_auto_bid: Boolean
created_at: DateTime

Validações:
- amount >= product.current_bid + product.minimum_increment
- product.is_active == True
- bidder != product.auctioneer
```

### Shipping (Frete)
```python
id: UUID
product: OneToOne(Product)
winner: FK(CustomUser)
auctioneer: FK(CustomUser)
region: FK(ShippingRegion)
shipping_cost: Decimal
final_bid_amount: Decimal
total_value: Decimal (bid + shipping)
status: [pending | confirmed | shipped | delivered]
payment_status: [pending | paid | partial | refunded]
tracking_code: CharField
delivery_address: CharField
delivery_city: CharField
delivery_state: CharField
delivery_zip_code: CharField
delivery_recipient_name: CharField
created_at: DateTime
```

### Message (Mensagem)
```python
id: UUID
sender: FK(CustomUser)
recipient: FK(CustomUser)
subject: CharField
content: TextField
is_read: Boolean
is_archived: Boolean
created_at: DateTime
read_at: DateTime
```

### SupportTicket (Suporte)
```python
id: UUID
ticket_number: CharField (unique)
user: FK(CustomUser)
category: [product | bid | payment | shipping | account | other]
subject: CharField
description: TextField
priority: [low | medium | high | urgent]
status: [open | in_progress | waiting_user | resolved | closed]
assigned_to: FK(CustomUser, is_staff=True)
created_at: DateTime
resolved_at: DateTime
```

---

## Fluxo de Dados - Exemplo Prático

### 1. Usuário Faz Lance

```python
# View
def place_bid(request, slug):
    product = Product.objects.get(slug=slug)
    
    # Validação 1: Não é seu produto
    if product.auctioneer == request.user:
        raise ValidationError("Não pode licitar seu próprio produto")
    
    # Validação 2: Produto ativo
    if not product.is_active:
        raise ValidationError("Leilão finalizado")
    
    # Validação 3: Valor mínimo
    next_valid = product.get_next_valid_bid()
    if bid_amount < next_valid:
        raise ValidationError(f"Mínimo: {next_valid}")
    
    # Salvar novo lance
    bid = Bid.objects.create(
        product=product,
        bidder=request.user,
        amount=bid_amount,
        ip_address=get_client_ip(request)
    )
    
    # Atualizar produto
    old_winner = product.current_winner
    product.current_bid = bid_amount
    product.current_winner = request.user
    product.total_bids += 1
    product.save()
    
    # Notificar usuário anterior
    if old_winner and old_winner != request.user:
        UserNotification.objects.create(
            user=old_winner,
            notification_type='bid_outbid',
            title='Lance Superado!',
            message=f'Você foi superado em "{product.title}"'
        )
    
    return redirect('product_detail', slug=slug)
```

### 2. Criar Frete após Leilão Terminar

```python
def checkout(request, slug):
    product = Product.objects.get(slug=slug)
    
    # Verificação: É vencedor?
    if product.current_winner != request.user:
        raise PermissionError("Você não é o vencedor")
    
    # Obter região baseado no estado do usuário
    region = ShippingRegion.objects.get(
        states__icontains=request.user.state
    )
    
    # Criar frete
    shipping = Shipping.objects.create(
        product=product,
        winner=request.user,
        auctioneer=product.auctioneer,
        region=region,
        shipping_cost=region.base_cost,
        final_bid_amount=product.current_bid,
        total_value=product.current_bid + region.base_cost,
        delivery_address=request.POST.get('address'),
        delivery_city=request.POST.get('city'),
        delivery_state=request.POST.get('state'),
        delivery_zip_code=request.POST.get('zip_code'),
        delivery_recipient_name=request.POST.get('recipient_name'),
    )
    
    # Redirecionar para pagamento
    return redirect('payment', shipping_id=shipping.id)
```

### 3. Marcar como Enviado

```python
# Em dashboard do leiloeiro
shipping = Shipping.objects.get(id=shipping_id)

# Validação: Pagamento confirmado?
if shipping.payment_status != 'paid':
    raise ValidationError("Aguardando pagamento")

# Marcar como enviado
shipping.mark_as_shipped(tracking_code='ABC123456789')

# Notificar comprador
UserNotification.objects.create(
    user=shipping.winner,
    notification_type='order_shipped',
    title='Seu pedido foi enviado!',
    message=f'Seu código de rastreamento: {tracking_code}',
    link=f'/shipping/{shipping.id}/'
)
```

---

## Relacionamentos Visuais

```
┌─────────────┐
│  CustomUser │
├─────────────┤
│ id (UUID)   │
│ username    │
│ email       │
│ profile_type│
│ rating      │
└──────┬──────┘
       │
       ├──────────────┬──────────────┬─────────────┐
       │              │              │             │
   1:N │          1:N │          1:N │         1:N │
   (auctioneer) (bidder)  (sender)  (winner)
       ▼              ▼              ▼             ▼
   ┌────────┐    ┌──────┐    ┌─────────┐  ┌──────────┐
   │Product │    │ Bid  │    │ Message │  │ Shipping │
   ├────────┤    ├──────┤    ├─────────┤  ├──────────┤
   │ id     │───>│id    │    │id       │  │id        │
   │title   │ 1:N│amount│    │subject  │  │total_val │
   │end_dt  │    │ip    │    │content  │  │region_id │
   └────────┘    └──────┘    └─────────┘  └──────────┘
       │
       │ 1:N
       ▼
   ┌──────────────┐
   │ProductImage  │
   ├──────────────┤
   │id            │
   │image         │
   │alt_text      │
   └──────────────┘
```

---

## Query Patterns Comuns

```python
# Listar leilões ativos com seus leiloeiros
products = Product.objects\
    .filter(is_active=True)\
    .select_related('auctioneer', 'category')\
    .prefetch_related('images')\
    .order_by('-created_at')

# Últimos 5 lances de um produto
bids = Bid.objects\
    .filter(product=product)\
    .select_related('bidder')\
    .order_by('-amount')[:5]

# Produtos que um usuário está observando
watching = product.watchers\
    .filter(user=request.user)\
    .select_related('product')\
    .order_by('-created_at')

# Mensagens não lidas de um usuário
unread = Message.objects\
    .filter(recipient=request.user, is_read=False)\
    .select_related('sender')\
    .order_by('-created_at')

# Estatísticas do vendedor
stats = {
    'total_products': Product.objects.filter(auctioneer=user).count(),
    'total_revenue': Shipping.objects\
        .filter(auctioneer=user)\
        .aggregate(Sum('final_bid_amount'))['final_bid_amount__sum'] or 0,
    'avg_rating': user.received_ratings.aggregate(Avg('rating'))['rating__avg'] or 0
}
```

---

## Validações Implementadas

### Nível Model
```python
class Bid(Model):
    amount = DecimalField(
        validators=[MinValueValidator(0)]
    )
    # Não permite valores negativos no banco

class ShippingRegion(Model):
    base_cost = DecimalField(
        validators=[MinValueValidator(0)]
    )
    # Frete sempre >= 0

class UserRating(Model):
    rating = IntegerField(choices=[1,2,3,4,5])
    # Apenas 1-5 stars permitidos
```

### Nível Form
```python
class BidForm(ModelForm):
    def clean_amount(self):
        amount = self.cleaned_data['amount']
        
        if self.product:
            next_valid = self.product.get_next_valid_bid()
            if amount < next_valid:
                raise ValidationError(
                    f'Mínimo: R$ {next_valid}'
                )
        return amount
```

### Nível View
```python
def place_bid(request, slug):
    # Verificar se produto existe
    product = get_object_or_404(Product, slug=slug)
    
    # Verificar se é vencedor
    if product.auctioneer == request.user:
        messages.error(request, 'Não pode licitar seu próprio produto')
        return redirect('product_detail', slug=slug)
    
    # Verificar se leilão está ativo
    if product.is_finished():
        messages.error(request, 'Leilão finalizado')
        return redirect('product_detail', slug=slug)
```

---

## Métodos Úteis nos Models

```python
# Product
product.get_next_valid_bid()      # Retorna valor mínimo para próximo lance
product.is_finished()              # Verifica se leilão terminou
product.is_ending_soon()           # Verifica se termina em 24h
product.get_time_remaining()       # Retorna tempo em formato legível
product.get_seller_stats()         # Retorna stats do leiloeiro

# Bid
bid.is_valid()                     # Verifica se lance é válido
bid.is_winning_bid()               # Verifica se é lance vencedor

# CustomUser
user.is_auctioneer()               # Verifica se pode vender
user.is_bidder()                   # Verifica se pode licitar
user.get_average_rating()          # Retorna avaliação média

# Shipping
shipping.can_be_shipped()          # Pode ser enviado?
shipping.mark_as_shipped(code)     # Marca como enviado
shipping.get_total_cost()          # Retorna custo total
```

---

## Constantes e Choices

```python
# User Profile Types
('auctioneer', 'Leiloeiro')
('bidder', 'Licitante')
('admin', 'Administrador')

# Product Status
is_active: True/False

# Bid Status
Não tem status (apenas created_at)

# Shipping Status
('pending', 'Aguardando Confirmação')
('confirmed', 'Confirmado')
('shipped', 'Enviado')
('delivered', 'Entregue')
('cancelled', 'Cancelado')

# Payment Status
('pending', 'Pendente')
('paid', 'Pago')
('partial', 'Parcial')
('refunded', 'Reembolsado')

# Notification Types
('bid_outbid', 'Superado em lance')
('auction_ending', 'Leilão terminando')
('auction_won', 'Leilão ganho')
('message_received', 'Mensagem recebida')
('order_shipped', 'Pedido enviado')
```

---

**Referência versão 1.0 - 29 de janeiro de 2026**
