import stripe

from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.conf import settings

from .models import Item, Order

stripe.api_key = settings.STRIPE_SECRET_KEY


@require_http_methods(['GET'])
def buy_item(request, id):
    item = get_object_or_404(Item, id=id)
    session = stripe.checkout.Session.create(
        payment_methods_types=['card'],
        line_items=[{
            'price_data': {
                'currency': 'usd',
                'unit_amount': item.price,
                'product_data': {
                    'name': item.name,
                    'description': item.description,
                },
            },
            'quantity': 1,
        }],
        mode='payment',
        success_url='https://example.com/success',
        cancel_url='https://example.com/cancel',
    )
    return JsonResponse({'id': session.id})


@require_http_methods(["GET"])
def item_detail(request, id):
    item = get_object_or_404(Item, id=id)
    context = {
        'item': item,
        'stripe_public_key': settings.STRIPE_PUBLIC_KEY,
    }
    return render(request, 'payment/item.html', context)


@require_http_methods(["GET"])
def buy_order(request, id):
    order = get_object_or_404(Order, id=id)
    line_items = []
    for item in order.items.all():
        line_items.append({
            'price_data': {
                'currency': 'usd',
                'unit_amount': item.price,
                'product_data': {
                    'name': item.name,
                    'description': item.description,
                },
            },
            'quantity': 1,
        })
    session_params = {
        'payment_method_types': ['card'],
        'line_items': line_items,
        'mode': 'payment',
        'success_url': 'https://example.com/success',
        'cancel_url': 'https://example.com/cancel',
    }
    if order.discount and order.discount.stripe_coupon_id:
        session_params['discounts'] = [{'coupon': order.discount.stripe_coupon_id}]
    if order.tax and order.tax.stripe_tax_rate_id:
        session_params['tax_rates'] = [order.tax.stripe_tax_rate_id]
    session = stripe.checkout.Session.create(**session_params)
    return JsonResponse({'id': session.id})


@require_http_methods(["GET"])
def order_detail(request, id):
    order = get_object_or_404(Order, id=id)
    context = {
        'order': order,
        'stripe_public_key': settings.STRIPE_PUBLIC_KEY,
    }
    return render(request, 'payment/order.html', context)
