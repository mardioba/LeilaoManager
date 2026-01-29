# Guia de Instalação e Setup - LeilaoManager

## 📋 Pré-requisitos

- Python 3.11+
- pip
- virtualenv
- PostgreSQL 14+ (recomendado para produção)
- Redis (opcional, para cache e Celery)

## 🚀 Instalação Rápida

### Passo 1: Preparar o Ambiente

```bash
# Criar ambiente virtual
python -m venv venv

# Ativar ambiente virtual
# Linux/macOS
source venv/bin/activate

# Windows
venv\Scripts\activate
```

### Passo 2: Instalar Dependências

```bash
pip install -r requirements.txt
```

### Passo 3: Configurar Variáveis de Ambiente

```bash
# Copiar arquivo de exemplo
cp .env.example .env

# Editar .env com suas configurações
nano .env
```

**Configurações importantes no .env:**

```
SECRET_KEY=sua-chave-secreta-aqui
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Database (SQLite para desenvolvimento)
DB_ENGINE=django.db.models.backends.sqlite3
DB_NAME=db.sqlite3

# Ou usar PostgreSQL em produção
# DB_ENGINE=django.db.backends.postgresql
# DB_NAME=leilao_manager
# DB_USER=postgres
# DB_PASSWORD=sua_senha
# DB_HOST=localhost
# DB_PORT=5432
```

### Passo 4: Migrações do Banco de Dados

```bash
# Criar migrações
python manage.py makemigrations

# Aplicar migrações
python manage.py migrate
```

### Passo 5: Criar Superusuário (Admin)

```bash
python manage.py createsuperuser
```

Responda com:
- Username: `admin`
- Email: `admin@example.com`
- Password: sua senha

### Passo 6: Criar Dados de Exemplo (Opcional)

```bash
# Seed de dados de teste
python manage.py shell < seed_data.py
```

### Passo 7: Coletar Arquivos Estáticos

```bash
python manage.py collectstatic --noinput
```

### Passo 8: Executar Servidor de Desenvolvimento

```bash
python manage.py runserver
```

Acesse:
- **Aplicação:** http://localhost:8000
- **Admin Django:** http://localhost:8000/admin
- **Documentação API:** http://localhost:8000/api/docs/

---

## 📝 Primeiros Passos Após Instalação

### 1. Criar Categorias de Produtos

1. Acesse http://localhost:8000/admin
2. Faça login com suas credenciais
3. Vá para **Categorias** e crie algumas categorias (ex: Eletrônicos, Livros, Colecionáveis)

### 2. Criar Usuário Leiloeiro

```python
python manage.py shell

from apps.users.models import CustomUser

CustomUser.objects.create_user(
    username='leiloeiro1',
    email='leiloeiro@example.com',
    password='senha123',
    profile_type='auctioneer',
    is_active_seller=True,
    first_name='João',
    last_name='Leilões'
)
```

### 3. Criar Produtos de Teste

Acesse http://localhost:8000/auction/create/ como leiloeiro

---

## 🗂️ Estrutura de Diretórios Explicada

```
LeilaoManager/
├── config/                  # Configurações do Django
│   ├── settings.py         # Configurações principais
│   ├── urls.py             # URLs raiz
│   ├── wsgi.py             # WSGI para produção
│   └── asgi.py             # ASGI para WebSocket
│
├── apps/
│   ├── users/              # App de usuários
│   │   ├── models.py       # CustomUser, notificações
│   │   ├── views.py        # Views de autenticação
│   │   ├── forms.py        # Formulários
│   │   └── urls.py         # URLs do app
│   │
│   ├── auction/            # App de leilões (core)
│   │   ├── models.py       # Product, Bid, Category
│   │   ├── views.py        # Views de produtos e lances
│   │   ├── forms.py        # Formulários de leilão
│   │   └── urls.py         # URLs do app
│   │
│   ├── shipping/           # App de frete
│   │   ├── models.py       # Shipping, regions
│   │   ├── views.py        # Checkout, rastreamento
│   │   └── urls.py         # URLs do app
│   │
│   ├── messaging/          # App de mensagens
│   │   ├── models.py       # Message, Ticket, Feedback
│   │   ├── views.py        # Inbox, suporte
│   │   └── urls.py         # URLs do app
│   │
│   └── dashboard/          # Dashboard administrativo
│       ├── views.py        # Dashboards
│       └── urls.py         # URLs do app
│
├── templates/              # Templates HTML
│   ├── base.html          # Template base
│   ├── auction/           # Templates de leilão
│   ├── users/             # Templates de usuário
│   ├── shipping/          # Templates de frete
│   ├── messaging/         # Templates de mensagem
│   └── dashboard/         # Templates de dashboard
│
├── static/                # Arquivos estáticos
│   ├── css/
│   │   └── style.css      # Estilos customizados
│   └── js/
│       └── main.js        # JavaScript customizado
│
├── media/                 # Uploads de usuários
├── logs/                  # Arquivos de log
│
├── manage.py              # Manage Django
├── requirements.txt       # Dependências Python
├── .env.example           # Variáveis de exemplo
└── README.md              # Documentação
```

---

## 🔧 Configurações Importantes

### DEBUG em Produção

```python
# config/settings.py

if DEBUG:
    # Apenas em desenvolvimento
    ALLOWED_HOSTS = ['localhost', '127.0.0.1']
else:
    # Em produção
    ALLOWED_HOSTS = ['seu-dominio.com', 'www.seu-dominio.com']
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
```

### Database em Produção

```bash
# Instalar driver PostgreSQL
pip install psycopg2-binary dj-database-url

# Configurar .env
DB_ENGINE=django.db.backends.postgresql
DB_NAME=leilao_manager
DB_USER=seu_usuario
DB_PASSWORD=sua_senha_segura
DB_HOST=seu-db-host.com
DB_PORT=5432
```

### Cache com Redis

```bash
# Instalar Redis
# Linux
sudo apt-get install redis-server

# macOS
brew install redis

# Testar conexão
redis-cli ping

# No .env
REDIS_URL=redis://localhost:6379/0
```

---

## 🧪 Executar Testes

```bash
# Todos os testes
python manage.py test

# Testes específicos
python manage.py test apps.users
python manage.py test apps.auction

# Com cobertura
pip install coverage
coverage run --source='.' manage.py test
coverage report
coverage html  # Gera relatório em htmlcov/
```

---

## 🚀 Deploy

### Com Gunicorn

```bash
# Instalar Gunicorn
pip install gunicorn

# Executar
gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers 4
```

### Com Docker

```dockerfile
# Dockerfile
FROM python:3.11

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000"]
```

```bash
# Build
docker build -t leilao-manager .

# Run
docker run -p 8000:8000 leilao-manager
```

---

## 📚 Recursos Úteis

- [Django Documentação Oficial](https://docs.djangoproject.com/)
- [Bootstrap 5 Documentação](https://getbootstrap.com/docs/5.3/)
- [Django REST Framework](https://www.django-rest-framework.org/)
- [Channels (WebSocket)](https://channels.readthedocs.io/)

---

## 🐛 Troubleshooting

### Erro: "No module named 'django'"

```bash
# Ativar ambiente virtual
source venv/bin/activate
pip install django
```

### Erro: "INSTALLED_APPS"

```bash
# Certifique-se que todos os apps estão em INSTALLED_APPS no settings.py
python manage.py check
```

### Erro: "Cannot find module 'psycopg2'"

```bash
pip install psycopg2-binary
```

### Limpar banco de dados

```bash
# CUIDADO: Isso deleta todos os dados!
rm db.sqlite3
python manage.py migrate
python manage.py createsuperuser
```

---

## 📞 Suporte

Para dúvidas ou problemas:
1. Verifique a documentação no README.md
2. Consulte a seção Ajuda/FAQ na aplicação
3. Abra uma issue no repositório GitHub

**Versão:** 1.0.0  
**Última atualização:** 29 de janeiro de 2026
