from django.contrib import admin
from .models import ShippingRegion, ShippingCompany, Shipping, ShippingTracking, ShippingReturn


@admin.register(ShippingRegion)
class ShippingRegionAdmin(admin.ModelAdmin):
    list_display = ['name', 'base_cost', 'cost_per_kg', 'estimated_days', 'is_active']
    list_filter = ['is_active']
    search_fields = ['name', 'states']


@admin.register(ShippingCompany)
class ShippingCompanyAdmin(admin.ModelAdmin):
    list_display = ['name', 'is_active', 'is_default']
    list_filter = ['is_active', 'is_default']
    fieldsets = (
        ('Informações Básicas', {'fields': ('name', 'is_active', 'is_default')}),
        ('Configuração API', {'fields': ('api_url', 'api_key')}),
    )


class ShippingTrackingInline(admin.TabularInline):
    model = ShippingTracking
    extra = 0
    fields = ['status', 'location', 'timestamp']
    readonly_fields = ['timestamp']


@admin.register(Shipping)
class ShippingAdmin(admin.ModelAdmin):
    list_display = ['id', 'product', 'winner', 'status', 'payment_status', 'shipping_cost', 'created_at']
    list_filter = ['status', 'payment_status', 'created_at']
    search_fields = ['product__title', 'winner__username', 'tracking_code']
    inlines = [ShippingTrackingInline]
    readonly_fields = ['created_at', 'updated_at', 'shipped_at', 'delivered_at']
    fieldsets = (
        ('Informações Básicas', {
            'fields': ('product', 'winner', 'auctioneer', 'region', 'shipping_company')
        }),
        ('Valores', {
            'fields': ('final_bid_amount', 'shipping_cost', 'total_value')
        }),
        ('Rastreamento', {
            'fields': ('tracking_code', 'tracking_url', 'status', 'shipped_at', 'delivered_at')
        }),
        ('Endereço de Entrega', {
            'fields': ('delivery_address', 'delivery_city', 'delivery_state', 'delivery_zip_code', 'delivery_recipient_name', 'delivery_recipient_phone')
        }),
        ('Pagamento', {
            'fields': ('payment_status',)
        }),
        ('Notas', {
            'fields': ('notes',)
        }),
        ('Datas', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(ShippingTracking)
class ShippingTrackingAdmin(admin.ModelAdmin):
    list_display = ['shipping', 'status', 'location', 'timestamp']
    list_filter = ['status', 'timestamp']
    search_fields = ['shipping__tracking_code', 'status']
    readonly_fields = ['timestamp']


@admin.register(ShippingReturn)
class ShippingReturnAdmin(admin.ModelAdmin):
    list_display = ['shipping', 'reason', 'status', 'refund_amount', 'requested_at']
    list_filter = ['reason', 'status', 'requested_at']
    search_fields = ['shipping__tracking_code']
