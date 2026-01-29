// LeilaoManager - JavaScript Utilities
document.addEventListener('DOMContentLoaded', function() {
    
    // Toast de notificações
    const showToast = (message, type = 'info') => {
        const alertClass = `alert-${type}`;
        const alertHtml = `
            <div class="alert ${alertClass} alert-dismissible fade show" role="alert">
                ${message}
                <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
            </div>
        `;
        
        const container = document.querySelector('.container');
        if (container) {
            const messagesDiv = document.createElement('div');
            messagesDiv.innerHTML = alertHtml;
            container.insertBefore(messagesDiv.firstElementChild, container.firstChild);
        }
    };
    
    // Formatar moeda
    const formatCurrency = (value) => {
        return new Intl.NumberFormat('pt-BR', {
            style: 'currency',
            currency: 'BRL'
        }).format(value);
    };
    
    // Countdown do leilão
    const updateCountdown = () => {
        const countdownElements = document.querySelectorAll('[data-countdown]');
        countdownElements.forEach(el => {
            const endTime = new Date(el.getAttribute('data-countdown')).getTime();
            
            const timer = setInterval(() => {
                const now = new Date().getTime();
                const distance = endTime - now;
                
                if (distance < 0) {
                    el.innerHTML = '<span class="badge bg-danger">Finalizado</span>';
                    clearInterval(timer);
                    return;
                }
                
                const days = Math.floor(distance / (1000 * 60 * 60 * 24));
                const hours = Math.floor((distance % (1000 * 60 * 60 * 24)) / (1000 * 60 * 60));
                const minutes = Math.floor((distance % (1000 * 60 * 60)) / (1000 * 60));
                const seconds = Math.floor((distance % (1000 * 60)) / 1000);
                
                let timeString = '';
                if (days > 0) timeString += `${days}d `;
                if (hours > 0) timeString += `${hours}h `;
                timeString += `${minutes}m ${seconds}s`;
                
                el.innerHTML = `<span class="badge ${distance < 3600000 ? 'bg-danger' : 'bg-warning'}">${timeString}</span>`;
            }, 1000);
        });
    };
    
    // Limpar formulários
    const clearForm = (formId) => {
        const form = document.getElementById(formId);
        if (form) form.reset();
    };
    
    // Confirmação antes de deletar
    const confirmDelete = (message = 'Tem certeza que deseja deletar?') => {
        return confirm(message);
    };
    
    // AJAX para favoritos
    const toggleWatch = (productId, button) => {
        fetch(`/auction/${productId}/watch/`, {
            method: 'POST',
            headers: {
                'X-CSRFToken': getCookie('csrftoken'),
                'X-Requested-With': 'XMLHttpRequest'
            }
        })
        .then(response => response.json())
        .then(data => {
            if (data.status === 'success') {
                showToast(data.message, 'success');
                if (data.is_watching) {
                    button.classList.remove('btn-outline-danger');
                    button.classList.add('btn-danger');
                    button.innerHTML = '<i class="bi bi-heart-fill"></i> Remover dos Favoritos';
                } else {
                    button.classList.remove('btn-danger');
                    button.classList.add('btn-outline-danger');
                    button.innerHTML = '<i class="bi bi-heart"></i> Adicionar aos Favoritos';
                }
            }
        })
        .catch(error => console.error('Erro:', error));
    };
    
    // Get CSRF Token
    const getCookie = (name) => {
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    };
    
    // Inicializar tooltips do Bootstrap
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
    
    // Inicializar popovers do Bootstrap
    const popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    popoverTriggerList.map(function (popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });
    
    // Chamar update de countdown ao carregar
    updateCountdown();
    
    // Expor funções globais
    window.leilaoManager = {
        showToast,
        formatCurrency,
        clearForm,
        confirmDelete,
        toggleWatch,
        getCookie
    };
});

// Auto-refresh de dados em tempo real (opcional - usar com WebSocket para produção)
const autoRefreshBids = (productSlug, interval = 5000) => {
    setInterval(() => {
        fetch(`/auction/${productSlug}/`)
            .then(response => response.text())
            .then(html => {
                // Atualizar seção de lances
                const parser = new DOMParser();
                const newDoc = parser.parseFromString(html, 'text/html');
                const oldBids = document.querySelector('[data-bids-section]');
                const newBids = newDoc.querySelector('[data-bids-section]');
                if (oldBids && newBids) {
                    oldBids.innerHTML = newBids.innerHTML;
                }
            })
            .catch(error => console.error('Erro ao atualizar:', error));
    }, interval);
};
