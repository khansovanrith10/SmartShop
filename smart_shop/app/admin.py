from django.contrib import admin
from django.utils.html import format_html

from .models import Cart, CartItem, Order, OrderItem, Payment, Product, Wishlist


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'room', 'price', 'discount_price', 'stock_count', 'rating', 'is_active', 'in_stock')
    list_filter = ('category', 'room', 'is_active', 'in_stock')
    list_editable = ('discount_price', 'stock_count', 'is_active', 'in_stock')
    search_fields = ('name', 'description', 'material')
    prepopulated_fields = {'slug': ('name',)}
    fieldsets = (
        ('Basics', {
            'fields': ('slug', 'name', 'category', 'room', 'badge'),
        }),
        ('Description', {
            'fields': ('description', 'long_description'),
        }),
        ('Pricing & Stock', {
            'fields': ('price', 'discount_price', 'stock_count', 'is_active', 'in_stock'),
        }),
        ('Appearance', {
            'fields': ('image', 'color', 'material'),
        }),
        ('Ratings', {
            'fields': ('rating', 'review_count'),
        }),
    )

    def image_preview(self, obj):
        return format_html(
            '<img src="https://images.unsplash.com/{}?w=80&h=80&fit=crop" '
            'style="border-radius:6px;" />',
            obj.image,
        )
    image_preview.short_description = 'Preview'


class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ('session_key', 'created_at', 'updated_at')
    inlines = (CartItemInline,)


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('product', 'product_name', 'unit_price', 'quantity')


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'email', 'first_name', 'last_name', 'total', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    list_editable = ('status',)
    search_fields = ('id', 'email', 'first_name', 'last_name', 'phone')
    readonly_fields = ('id', 'subtotal', 'shipping', 'total', 'created_at', 'updated_at')
    inlines = (OrderItemInline,)
    fieldsets = (
        ('Customer', {
            'fields': ('id', 'email', 'first_name', 'last_name', 'phone'),
        }),
        ('Shipping', {
            'fields': ('address', 'city', 'postal_code', 'notes'),
        }),
        ('Totals', {
            'fields': ('subtotal', 'shipping', 'total'),
        }),
        ('Status', {
            'fields': ('status', 'created_at', 'updated_at'),
        }),
    )


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('order', 'provider', 'status', 'amount', 'currency', 'created_at')
    list_filter = ('provider', 'status', 'created_at')
    list_editable = ('status',)
    readonly_fields = ('order', 'provider', 'amount', 'currency', 'created_at', 'updated_at')

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        if obj.status == Payment.Status.PAID:
            Order.objects.filter(
                pk=obj.order_id,
                status=Order.Status.PENDING,
            ).update(status=Order.Status.PROCESSING)

    def has_add_permission(self, request):
        return False


@admin.register(Wishlist)
class WishlistAdmin(admin.ModelAdmin):
    list_display = ('session_key', 'product', 'added_at')
    list_filter = ('added_at',)
    search_fields = ('session_key', 'product__name')
    readonly_fields = ('added_at',)
