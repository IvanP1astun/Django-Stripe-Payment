import stripe

from django.conf import settings
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from django.views.decorators.http import require_http_methods

from .models import Item, Order

stripe.api_key = settings.STRIPE_SECRET_KEY


def _line_item(item):
    return {
        'price_data': {
            'currency': settings.STRIPE_CURRENCY,
            'unit_amount': item.price,
            'product_data': {
                'name': item.name,
                'description': item.description or item.name,
            },
        },
        'quantity': 1,
    }


def _redirect_urls(request):
    return {
        'success_url': request.build_absolute_uri(reverse('success')),
        'cancel_url': request.build_absolute_uri(reverse('cancel')),
    }


@require_http_methods(['GET'])
def buy_item(request, id):
    item = get_object_or_404(Item, id=id)
    session = stripe.checkout.Session.create(
        payment_method_types=['card'],
        line_items=[_line_item(item)],
        mode='payment',
        **_redirect_urls(request),
    )
    return JsonResponse({'id': session.id})


@require_http_methods(['GET'])
def item_detail(request, id):
    item = get_object_or_404(Item, id=id)
    context = {
        'item': item,
        'stripe_public_key': settings.STRIPE_PUBLIC_KEY,
    }
    return render(request, 'payment/item.html', context)


@require_http_methods(['GET'])
def buy_order(request, id):
    order = get_object_or_404(Order, id=id)
    session_params = {
        'payment_method_types': ['card'],
        'line_items': [_line_item(item) for item in order.items.all()],
        'mode': 'payment',
        **_redirect_urls(request),
    }
    if order.discount and order.discount.coupon_id:
        session_params['discounts'] = [{'coupon': order.discount.coupon_id}]
    if order.tax and order.tax.tax_rate_id:
        # Налог Stripe применяется к каждой позиции заказа.
        for line in session_params['line_items']:
            line['tax_rates'] = [order.tax.tax_rate_id]
    session = stripe.checkout.Session.create(**session_params)
    return JsonResponse({'id': session.id})


@require_http_methods(['GET'])
def order_detail(request, id):
    order = get_object_or_404(Order, id=id)
    context = {
        'order': order,
        'stripe_public_key': settings.STRIPE_PUBLIC_KEY,
    }
    return render(request, 'payment/order.html', context)


@require_http_methods(['GET'])
def success(request):
    return render(request, 'payment/result.html', {
        'title': 'Оплата прошла успешно',
        'text': 'Спасибо за покупку!',
    })


@require_http_methods(['GET'])
def cancel(request):
    return render(request, 'payment/result.html', {
        'title': 'Оплата отменена',
        'text': 'Платёж не был выполнен. Вы можете попробовать ещё раз.',
    })
