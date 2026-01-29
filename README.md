# 🏆 LeilaoManager - Sistema de Leilão Online

[![Django 5.x](https://img.shields.io/badge/Django-5.x-green?style=flat-square&logo=django)](https://www.djangoproject.com/)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-blue?style=flat-square&logo=python)](https://www.python.org/)
[![Bootstrap 5](https://img.shields.io/badge/Bootstrap-5.x-purple?style=flat-square&logo=bootstrap)](https://getbootstrap.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](LICENSE)

## 📋 Visão Geral

**LeilaoManager** é uma plataforma robusta e escalável para gerenciamento de leilões online, desenvolvida com Django 5.x e Bootstrap 5. O sistema é arquitetado para suportar múltiplos leiloeiros, clientes participantes, e oferece funcionalidades completas de logística, suporte e monitoramento em tempo real.

### Características Principais

- ✅ **Arquitetura de Usuários Customizadas**: Custom User Model com distinção entre Leiloeiros e Clientes
- ✅ **Motor de Leilão Robusto**: Sistema de lances com validações automáticas
- ✅ **Integração de Frete**: Cálculo de logística com suporte a múltiplas regiões
- ✅ **Dashboard Inteligente**: Monitoração de lances em tempo real
- ✅ **Sistema de Mensagens**: Suporte integrado entre leiloeiros e clientes
- ✅ **Interface Responsiva**: Layout Bootstrap 5 otimizado para mobile
- ✅ **FAQ Dinâmica**: Sistema de perguntas frequentes integrado
- ✅ **Escalável e Modular**: Arquitetura SOLID pronta para expansão

---

## 🏗️ Arquitetura do Sistema

### Estrutura de Diretórios

```
LeilaoManager/
├── config/                      # Configurações Django
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── apps/
│   ├── users/                   # App de Usuários Customizados
│   │   ├── models.py
│   │   ├── views.py
│   │   ├── forms.py
│   │   └── urls.py
│   ├── auction/                 # App Core de Leilões
│   │   ├── models.py
│   │   ├── views.py
│   │   ├── forms.py
│   │   ├── urls.py
│   │   └── services.py
│   ├── shipping/                # App de Frete e Logística
│   │   ├── models.py
│   │   ├── views.py
│   │   └── services.py
│   ├── messaging/               # App de Mensagens
│   │   ├── models.py
│   │   ├── views.py
│   │   └── forms.py
│   └── dashboard/               # Dashboard do Leiloeiro
│       ├── views.py
│       └── urls.py
├── static/
│   ├── css/
│   ├── js/
│   └── images/
├── templates/
│   ├── base.html
│   ├── users/
│   ├── auction/
│   ├── shipping/
│   ├── messaging/
│   └── dashboard/
├── media/                       # Uploads de usuários
├── manage.py
├── requirements.txt
├── .env.example
└── README.md
```

---

## 🚀 Roadmap de Implementação

### **Fase 1: Fundação (Semana 1-2)**
- [ ] Configurar projeto Django 5.x e ambiente
- [ ] Implementar Custom User Model
- [ ] Criar estrutura de permissões e grupos de usuários
- [ ] Configurar autenticação e autorização

### **Fase 2: Core do Leilão (Semana 2-3)**
- [ ] Modelar Product, Bid, Category
- [ ] Implementar validações de lances
- [ ] Criar views de listagem e detalhe de produtos
- [ ] Desenvolver sistema de lances com WebSocket (opcional: time-real)

### **Fase 3: Logística (Semana 3-4)**
- [ ] Modelar Shipping e ShippingRegion
- [ ] Integrar API Correios ou tabela de frete
- [ ] Implementar cálculo de frete no checkout
- [ ] Criar interface de seleção de frete

### **Fase 4: Mensagens e Suporte (Semana 4)**
- [ ] Implementar modelo Message
- [ ] Criar views de inbox/outbox
- [ ] Desenvolver notificações
- [ ] Sistema de FAQ dinâmica

### **Fase 5: Dashboard do Leiloeiro (Semana 5)**
- [ ] Criar dashboard administrativo
- [ ] Monitoramento de lances
- [ ] Estatísticas e relatórios
- [ ] Gerenciamento de produtos

### **Fase 6: Interface e UX (Semana 5-6)**
- [ ] Desenvolver templates Bootstrap 5
- [ ] Layout responsivo
- [ ] Feedback visual melhorado
- [ ] Testes de UX

### **Fase 7: Testes e Deploy (Semana 6-7)**
- [ ] Testes unitários
- [ ] Testes de integração
- [ ] Otimizações de performance
- [ ] Deploy em produção

---

## 📦 Requisitos do Sistema

### Requisitos Funcionais

| ID | Requisito | Prioridade | Status |
|----|-----------|-----------|--------|
| RF-001 | Cadastro e autenticação de usuários | Alta | ⏳ Pendente |
| RF-002 | Diferenciação de perfis (Leiloeiro/Cliente) | Alta | ⏳ Pendente |
| RF-003 | Cadastro de produtos com mídia | Alta | ⏳ Pendente |
| RF-004 | Sistema de lances com validação | Alta | ⏳ Pendente |
| RF-005 | Cálculo de frete automático | Média | ⏳ Pendente |
| RF-006 | Dashboard do leiloeiro | Média | ⏳ Pendente |
| RF-007 | Sistema de mensagens | Média | ⏳ Pendente |
| RF-008 | FAQ dinâmica | Baixa | ⏳ Pendente |

### Requisitos Não-Funcionais

| ID | Requisito | Descrição |
|----|-----------|-----------|
| RNF-001 | Performance | Tempo de resposta < 200ms |
| RNF-002 | Escalabilidade | Suportar 10k usuários simultâneos |
| RNF-003 | Segurança | CSRF, SQL Injection, XSS protection |
| RNF-004 | Disponibilidade | 99.5% uptime |
| RNF-005 | Responsividade | Mobile-first design |

---

## 🛠️ Instalação e Configuração

### Pré-requisitos

```bash
Python 3.11+
pip
virtualenv
PostgreSQL 14+ (recomendado para produção)
```

### Passo 1: Clonar o Repositório

```bash
git clone https://github.com/seu-usuario/LeilaoManager.git
cd LeilaoManager
```

### Passo 2: Criar Ambiente Virtual

```bash
python -m venv venv

# Linux/macOS
source venv/bin/activate

# Windows
venv\Scripts\activate
```

### Passo 3: Instalar Dependências

```bash
pip install -r requirements.txt
```

### Passo 4: Configurar Variáveis de Ambiente

```bash
cp .env.example .env
# Editar .env com suas configurações
```

### Passo 5: Executar Migrações

```bash
python manage.py migrate
```

### Passo 6: Criar Superusuário

```bash
python manage.py createsuperuser
```

### Passo 7: Coletar Arquivos Estáticos

```bash
python manage.py collectstatic --noinput
```

### Passo 8: Executar Servidor de Desenvolvimento

```bash
python manage.py runserver
```

Acesse: `http://localhost:8000`
Admin: `http://localhost:8000/admin`

---

## 📚 Documentação de Modelos

### User (Customizado)

```python
class CustomUser(AbstractUser):
    profile_type = CharField(choices=[('auctioneer', 'Leiloeiro'), ('bidder', 'Licitante')])
    bio = TextField(blank=True)
    avatar = ImageField(upload_to='avatars/')
    phone = CharField(max_length=20, blank=True)
    is_verified = BooleanField(default=False)
    created_at = DateTimeField(auto_now_add=True)
    updated_at = DateTimeField(auto_now=True)
```

### Product

```python
class Product(Model):
    auctioneer = ForeignKey(CustomUser, on_delete=CASCADE)
    title = CharField(max_length=200)
    description = TextField()
    category = ForeignKey(Category, on_delete=SET_NULL, null=True)
    starting_price = DecimalField(max_digits=10, decimal_places=2)
    minimum_increment = DecimalField(max_digits=8, decimal_places=2)
    current_bid = DecimalField(max_digits=10, decimal_places=2)
    end_datetime = DateTimeField()
    created_at = DateTimeField(auto_now_add=True)
    is_active = BooleanField(default=True)
```

### Bid

```python
class Bid(Model):
    product = ForeignKey(Product, on_delete=CASCADE)
    bidder = ForeignKey(CustomUser, on_delete=CASCADE)
    amount = DecimalField(max_digits=10, decimal_places=2)
    created_at = DateTimeField(auto_now_add=True)
    ip_address = GenericIPAddressField()
```

### Message

```python
class Message(Model):
    sender = ForeignKey(CustomUser, on_delete=CASCADE, related_name='sent_messages')
    recipient = ForeignKey(CustomUser, on_delete=CASCADE, related_name='received_messages')
    subject = CharField(max_length=200)
    content = TextField()
    is_read = BooleanField(default=False)
    created_at = DateTimeField(auto_now_add=True)
```

### Shipping

```python
class Shipping(Model):
    product = ForeignKey(Product, on_delete=CASCADE)
    winner = ForeignKey(CustomUser, on_delete=CASCADE)
    region = ForeignKey(ShippingRegion, on_delete=SET_NULL, null=True)
    shipping_cost = DecimalField(max_digits=10, decimal_places=2)
    total_value = DecimalField(max_digits=10, decimal_places=2)  # bid + shipping
    status = CharField(choices=[('pending', 'Pendente'), ('shipped', 'Enviado')])
    tracking_code = CharField(max_length=50, blank=True)
    created_at = DateTimeField(auto_now_add=True)
```

---

## 🔐 Segurança

- ✅ Django CSRF Protection ativada
- ✅ SQL Injection prevention com ORM
- ✅ XSS protection com template escaping
- ✅ HTTPS em produção (força via SECURE_SSL_REDIRECT)
- ✅ Rate limiting para lances
- ✅ Validação de IP para fraude

### Checklist de Segurança

```bash
# Executar verificação de segurança Django
python manage.py check --deploy
```

---

## 🧪 Testes

```bash
# Executar todos os testes
python manage.py test

# Com cobertura
coverage run --source='.' manage.py test
coverage report

# Testes específicos
python manage.py test apps.users
python manage.py test apps.auction
```

---

## 🚀 Deploy

### Deploy com Gunicorn + Nginx

```bash
# Instalar Gunicorn
pip install gunicorn

# Executar Gunicorn
gunicorn config.wsgi:application --bind 0.0.0.0:8000
```

### Deploy com Docker

```bash
docker build -t leilao-manager .
docker run -p 8000:8000 leilao-manager
```

### Deploy em Produção (AWS, Heroku, DigitalOcean)

Consulte a documentação oficial de cada plataforma.

---

## 🤝 Contribuindo

1. Fazer fork do projeto
2. Criar branch para feature (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abrir Pull Request

---

## 📄 Licença

Distribuído sob a Licença MIT. Veja [LICENSE](LICENSE) para mais informações.

---

## 📞 Suporte

Para suporte, abra uma issue no repositório ou entre em contato via email.

---

## 👥 Autores

- **Seu Nome** - *Arquiteto de Software* - [GitHub](https://github.com/seu-usuario)

---

## 🙏 Agradecimentos

- Django Community
- Bootstrap Team
- Comunidade Open Source

---

**Última atualização:** 29 de janeiro de 2026
