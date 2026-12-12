from django.contrib import admin

from .models import Item, Order, Discount, Tax


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'name',
        'display_price'
    )
    list_display_links = (
        'name',
    )

    @admin.display(description='Price ($)', ordering='price')
    def display_price(self, obj):
        return f"${obj.price / 100:.2f}"


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'display_total_price',
        'discount',
        'tax',
        'created_at'
    )
    filter_horizontal = (
        'items',
    )
    readonly_fields = (
        'created_at',
    )

    @admin.display(description='Total ($)')
    def display_total_price(self, obj):
        return f"${obj.get_total_price() / 100:.2f}"


@admin.register(Discount)
class DiscountAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'name',
        'percent',
        'coupon_id'
    )
    readonly_fields = (
        'coupon_id',
    )


@admin.register(Tax)
class TaxAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'name',
        'percentage',
        'tax_rate_id'
    )
    readonly_fields = (
        'tax_rate_id',
    )
