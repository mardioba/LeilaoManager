from django.contrib import admin
from .models import Category, Product, ProductImage, Bid, BidHistory, Watch, FAQ


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'is_active']
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ['name']


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1
    fields = ['image', 'alt_text', 'is_primary', 'order']


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['title', 'auctioneer', 'category', 'starting_price', 'current_bid', 'is_active', 'end_datetime']
    list_filter = ['is_active', 'is_featured', 'category', 'created_at']
    search_fields = ['title', 'description', 'auctioneer__username']
    readonly_fields = ['total_bids', 'total_views', 'created_at', 'updated_at']
    inlines = [ProductImageInline]
    prepopulated_fields = {'slug': ('title',)}
    fieldsets = (
        ('Informações Básicas', {
            'fields': ('title', 'slug', 'description', 'auctioneer', 'category')
        }),
        ('Configuração de Leilão', {
            'fields': ('starting_price', 'minimum_increment', 'current_bid', 'current_winner')
        }),
        ('Timeline', {
            'fields': ('start_datetime', 'end_datetime', 'created_at', 'updated_at')
        }),
        ('Status', {
            'fields': ('is_active', 'is_featured')
        }),
        ('Engajamento', {
            'fields': ('total_bids', 'total_views'),
            'classes': ('collapse',)
        }),
    )


@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    list_display = ['product', 'is_primary', 'order', 'uploaded_at']
    list_filter = ['is_primary', 'uploaded_at']
    ordering = ['product', 'order']


@admin.register(Bid)
class BidAdmin(admin.ModelAdmin):
    list_display = ['product', 'bidder', 'amount', 'is_auto_bid', 'created_at']
    list_filter = ['is_auto_bid', 'created_at']
    search_fields = ['product__title', 'bidder__username']
    readonly_fields = ['ip_address', 'created_at']
    
    def get_readonly_fields(self, request, obj=None):
        if obj:
            return self.readonly_fields + ['product', 'bidder', 'amount']
        return self.readonly_fields


@admin.register(BidHistory)
class BidHistoryAdmin(admin.ModelAdmin):
    list_display = ['bid', 'new_winner', 'previous_amount', 'new_amount', 'created_at']
    list_filter = ['created_at']
    search_fields = ['bid__product__title', 'new_winner__username']
    readonly_fields = ['created_at']


@admin.register(Watch)
class WatchAdmin(admin.ModelAdmin):
    list_display = ['user', 'product', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__username', 'product__title']
    readonly_fields = ['created_at']


@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    list_display = ['question', 'category', 'is_active', 'order']
    list_filter = ['is_active', 'category']
    search_fields = ['question', 'answer']
    ordering = ['order', '-created_at']
