from django import forms
from .models import Product, Bid, ProductImage, Watch


class ProductForm(forms.ModelForm):
    """Formulário para criar/editar produto"""
    
    class Meta:
        model = Product
        fields = ['title', 'slug', 'description', 'category', 'starting_price', 'minimum_increment', 'end_datetime', 'is_featured']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Título do produto'}),
            'slug': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 5, 'placeholder': 'Descrição detalhada do produto'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'starting_price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0', 'placeholder': 'R$ 0,00'}),
            'minimum_increment': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0.01', 'placeholder': 'R$ 0,01'}),
            'end_datetime': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'is_featured': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class ProductImageForm(forms.ModelForm):
    """Formulário para upload de imagens"""
    
    class Meta:
        model = ProductImage
        fields = ['image', 'alt_text', 'is_primary', 'order']
        widgets = {
            'image': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
            'alt_text': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Descrição da imagem'}),
            'is_primary': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'order': forms.NumberInput(attrs={'class': 'form-control', 'min': '0'}),
        }


class BidForm(forms.ModelForm):
    """Formulário para fazer lances"""
    
    class Meta:
        model = Bid
        fields = ['amount']
        widgets = {
            'amount': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0',
                'placeholder': 'Digite seu lance',
            }),
        }
    
    def __init__(self, *args, product=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.product = product
        
        if product:
            next_valid_bid = product.get_next_valid_bid()
            self.fields['amount'].widget.attrs['min'] = str(next_valid_bid)
            self.fields['amount'].widget.attrs['placeholder'] = f'Mínimo: R$ {next_valid_bid}'
    
    def clean_amount(self):
        amount = self.cleaned_data['amount']
        
        if self.product:
            next_valid_bid = self.product.get_next_valid_bid()
            if amount < next_valid_bid:
                raise forms.ValidationError(f'O valor mínimo para o lance é R$ {next_valid_bid}')
            
            if self.product.is_finished():
                raise forms.ValidationError('Este leilão já foi finalizado.')
        
        return amount


class WatchForm(forms.ModelForm):
    """Formulário para adicionar aos favoritos"""
    
    class Meta:
        model = Watch
        fields = []
