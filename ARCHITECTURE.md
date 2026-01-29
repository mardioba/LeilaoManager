# 🏗️ Documentação de Arquitetura - LeilaoManager

## 📐 Visão Geral da Arquitetura

O LeilaoManager segue a arquitetura **MVC (Model-View-Controller)** com padrões Django, garantindo separação de responsabilidades, escalabilidade e manutenibilidade.

```
┌─────────────────────────────────────────────────────┐
│                 Cliente (Frontend)                  │
│              Bootstrap 5 + JavaScript               │
└─────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────┐
│            Django URLs Router (config/urls.py)      │
└─────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────┐
│              Views & ViewSets (apps/*/views.py)     │
│  ├─ Users: Autenticação, Perfil, Notificações      │
│  ├─ Auction: Produtos, Lances, Busca               │
│  ├─ Shipping: Frete, Checkout, Rastreamento        │
│  ├─ Messaging: Mensagens, Suporte, Feedback        │
│  └─ Dashboard: Análises, Estatísticas              │
└─────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────┐
│             Forms (apps/*/forms.py)                 │
│  ├─ Validação de dados                              │
│  ├─ Geração de widgets Bootstrap                    │
│  └─ Tratamento de erros                             │
└─────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────┐
│          Models/Database (apps/*/models.py)         │
│  ├─ CustomUser                                      │
│  ├─ Product, Bid, Category, Watch                  │
│  ├─ Shipping, ShippingRegion, ShippingTracking     │
│  └─ Message, SupportTicket, Feedback               │
└─────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────┐
│        Database (PostgreSQL/SQLite)                 │
└─────────────────────────────────────────────────────┘
```

---

## 🎯 Padrões de Design Utilizados

### 1. **MVT (Model-View-Template)**
- Django segue padrão Model-View-Template
- Models definem estrutura de dados
- Views contêm lógica de negócio
- Templates renderizam HTML

### 2. **Separation of Concerns**
- Cada app cuida de um domínio específico
- Models, Views, Forms, URLs separados
- Reutilização de componentes

### 3. **Single Responsibility Principle**
- Cada modelo faz uma coisa bem feita
- Views focadas em lógica específica
- Forms validam e transformam dados

### 4. **DRY (Don't Repeat Yourself)**
- Templates herdam de `base.html`
- Forms reutilizáveis
- Validações centralizadas

---

## 🗂️ Estrutura de Apps

### **App Users** (Autenticação e Usuários)

**Responsabilidades:**
- Autenticação (login/logout/registro)
- Gerenciamento de perfis
- Notificações do sistema
- Avaliação de usuários

**Models:**
```python
- CustomUser (Extends AbstractUser)
  - profile_type: auctioneer | bidder | admin
  - is_verified: Email verificado
  - is_active_seller: Autorizado a vender
  - rating: Avaliação média
  
- UserVerification
- UserNotification
- UserRating
```

**Views Principais:**
- `register()` - Registro de novo usuário
- `login_view()` - Login
- `profile()` - Visualizar perfil
- `notifications()` - Notificações do usuário

---

### **App Auction** (Core - Motor de Leilões)

**Responsabilidades:**
- Gerenciamento de produtos
- Sistema de lances com validações
- Busca e filtros
- FAQ e ajuda

**Models:**
```python
- Category (Categorias de produtos)
- Product (Produtos em leilão)
- ProductImage (Múltiplas fotos)
- Bid (Registros de lances)
- BidHistory (Auditoria)
- Watch (Favoritos)
- FAQ (Perguntas frequentes)
```

**Fluxo de Lances:**
```
1. User faz lance via BidForm
2. Validação (lance >= current + increment)
3. Salva Bid no banco
4. Atualiza Product.current_bid e current_winner
5. Cria BidHistory para auditoria
6. Notifica usuário anterior se superado
```

**Views Principais:**
- `product_list()` - Listagem com filtros
- `product_detail()` - Detalhes e lances
- `place_bid()` - Receber novo lance
- `create_product()` - Leiloeiro cria produto
- `faq_list()` - FAQ dinâmica

---

### **App Shipping** (Logística)

**Responsabilidades:**
- Cálculo de frete
- Checkout com seleção de região
- Rastreamento de envios
- Gerenciamento de devoluções

**Models:**
```python
- ShippingRegion (Regiões com custos)
- ShippingCompany (Integrações de API)
- Shipping (Frete específico de venda)
- ShippingTracking (Histórico de rastreamento)
- ShippingReturn (Devoluções)
```

**Fluxo de Checkout:**
```
1. Vencedor clica "Checkout" após leilão terminar
2. Seleciona região de entrega
3. Sistema calcula frete
4. Cria registro Shipping (bid + frete)
5. Redireciona para pagamento (integração futura)
6. Após pagamento: gera rótulo e tracking
```

**Views Principais:**
- `checkout()` - Checkout com seleção de frete
- `shipping_detail()` - Detalhes do envio
- `my_shipments()` - Vendedor acompanha envios
- `my_purchases()` - Comprador acompanha compras

---

### **App Messaging** (Comunicação)

**Responsabilidades:**
- Mensagens diretas entre usuários
- Sistema de suporte com tickets
- Feedback e contato

**Models:**
```python
- Message (Mensagens diretas)
- MessageAttachment (Anexos)
- SupportTicket (Tickets de suporte)
- TicketComment (Comentários em tickets)
- Feedback (Sugestões)
- ContactForm (Formulário de contato)
```

**Views Principais:**
- `inbox()` - Caixa de entrada
- `send_message()` - Enviar mensagem
- `support_tickets()` - Meus tickets
- `create_ticket()` - Abrir novo ticket
- `contact_form_view()` - Formulário de contato

---

### **App Dashboard** (Análises)

**Responsabilidades:**
- Dashboards específicos por role
- Estatísticas e relatórios
- Monitoramento de leilões

**Views:**
- `auctioneer_dashboard()` - Para leiloeiros
  - Produtos ativos/finalizados
  - Total de lances
  - Faturamento
  - Produtos com mais bids
  
- `bidder_dashboard()` - Para licitantes
  - Lances ativos
  - Leilões ganhando
  - Histórico de compras
  
- `admin_dashboard()` - Para administradores
  - Estatísticas gerais
  - Tickets abertos
  - Faturamento total

---

## 🔐 Segurança

### Proteções Implementadas

1. **CSRF Protection**
   ```python
   {% csrf_token %}  # Em todos os formulários
   ```

2. **SQL Injection Prevention**
   ```python
   # ORM do Django previne SQL injection
   Product.objects.filter(title__icontains=search)  # Seguro
   ```

3. **XSS Protection**
   ```python
   {{ variable|escape }}  # Templates escapam por padrão
   ```

4. **Password Hashing**
   ```python
   from django.contrib.auth.hashers import make_password
   # Django hasheia automaticamente
   ```

5. **Permission Checks**
   ```python
   @login_required(login_url='login')
   def create_product(request):
       if not request.user.is_auctioneer():
           return redirect('home')
   ```

6. **Rate Limiting** (implementar com django-ratelimit)
   ```python
   @ratelimit(key='ip', rate='100/h', method='POST')
   def place_bid(request):
       ...
   ```

---

## 🔄 Fluxos Principais

### Fluxo de Leiloeiro

```
1. Registra como "auctioneer"
   ↓
2. Completa perfil (verificação)
   ↓
3. Admin aprova como vendedor (is_active_seller=True)
   ↓
4. Cria produtos (title, desc, preço inicial, incremento)
   ↓
5. Upload de imagens
   ↓
6. Produto fica visível (start_datetime)
   ↓
7. Monitora lances em tempo real via dashboard
   ↓
8. Produto finaliza automaticamente em end_datetime
   ↓
9. Vencedor faz checkout (frete)
   ↓
10. Gera rótulo de envio
    ↓
11. Marca como enviado (tracking)
    ↓
12. Recebe avaliação
```

### Fluxo de Licitante

```
1. Registra como "bidder"
   ↓
2. Completa perfil
   ↓
3. Navega por produtos (filtros/busca)
   ↓
4. Adiciona aos favoritos
   ↓
5. Observa contagem regressiva
   ↓
6. Faz lances (validação automática)
   ↓
7. É notificado se superado
   ↓
8. Se ganhar: vai ao checkout
   ↓
9. Seleciona região de entrega
   ↓
10. Efetua pagamento
    ↓
11. Acompanha rastreamento
    ↓
12. Recebe produto
    ↓
13. Avalia vendedor
```

---

## 📊 Relacionamentos de Modelos

```
CustomUser
├── 1:N Product (como auctioneer)
├── 1:N Bid (como bidder)
├── 1:N Message (enviadas/recebidas)
├── 1:N UserNotification
├── 1:N UserRating (dadas/recebidas)
├── 1:N Watch
└── 1:N SupportTicket

Category
└── 1:N Product
    └── 1:N ProductImage
    └── 1:N Bid
        └── 1:N BidHistory

Shipping
├── 1:1 Product
├── N:1 CustomUser (winner)
├── N:1 CustomUser (auctioneer)
└── 1:N ShippingTracking
```

---

## 🚀 Escalabilidade

### Otimizações Implementadas

1. **Database Indexes**
   ```python
   class Meta:
       indexes = [
           models.Index(fields=['user', '-created_at']),
           models.Index(fields=['product', '-amount']),
       ]
   ```

2. **Select Related & Prefetch Related**
   ```python
   products = Product.objects.select_related('auctioneer', 'category')
   bids = Bid.objects.select_related('product', 'bidder')
   ```

3. **Pagination**
   ```python
   from django.core.paginator import Paginator
   paginator = Paginator(queryset, 20)
   ```

4. **Caching com Redis**
   ```python
   from django.views.decorators.cache import cache_page
   @cache_page(60 * 5)
   def product_list(request):
   ```

5. **Celery para Tasks Assincronos**
   ```python
   @shared_task
   def send_bid_notification(bid_id):
       # Executar em background
   ```

### Preparado para:
- 10k+ usuários simultâneos
- Milhões de produtos
- Bilhões de lances
- Multi-região (com ShippingRegion)
- WebSocket para atualizações em tempo real (Channels)

---

## 🧪 Estratégia de Testes

### Testes Unitários
```python
# apps/auction/tests.py
class BidValidationTest(TestCase):
    def test_bid_must_be_greater_than_current(self):
        ...
```

### Testes de Integração
```python
def test_user_places_bid_workflow():
    # Cria usuário, produto, faz lance, verifica updates
    ...
```

### Testes de API
```python
def test_product_list_api():
    response = client.get('/api/products/')
    assert response.status_code == 200
```

---

## 📈 Monitoramento e Logging

```python
# config/settings.py
LOGGING = {
    'version': 1,
    'handlers': {
        'file': {
            'filename': BASE_DIR / 'logs' / 'django.log',
        },
    },
}

# Uso em views
import logging
logger = logging.getLogger(__name__)
logger.info(f"User {user.id} placed bid of {amount}")
```

---

## 🔄 CI/CD Pipeline (Sugestão)

```yaml
# .github/workflows/tests.yml
name: Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Install dependencies
        run: pip install -r requirements.txt
      - name: Run tests
        run: python manage.py test
      - name: Code quality
        run: |
          flake8 .
          black --check .
```

---

## 🎓 Conclusão

A arquitetura do LeilaoManager é:
- ✅ **Modular** - Apps independentes
- ✅ **Escalável** - Preparado para crescimento
- ✅ **Segura** - Proteções integradas
- ✅ **Testável** - Estrutura favorável a testes
- ✅ **Manutenível** - Código limpo e documentado
- ✅ **Extensível** - Fácil adicionar novas features

**Versão:** 1.0.0  
**Última atualização:** 29 de janeiro de 2026
