from decimal import Decimal
from types import SimpleNamespace
from unittest import mock

from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Discount, Item, Order, Tax


def make_session(session_id='cs_test_123'):
    return SimpleNamespace(id=session_id)


class ModelTests(TestCase):
    def setUp(self):
        self.a = Item.objects.create(name='A', description='a', price=1000)
        self.b = Item.objects.create(name='B', description='b', price=2500)

    def test_display_price(self):
        self.assertEqual(self.a.get_display_price(), '10.00')

    def test_order_total_plain(self):
        order = Order.objects.create()
        order.items.add(self.a, self.b)
        self.assertEqual(order.get_total_price(), 3500)
        self.assertEqual(order.get_display_total_price(), '35.00')

    @mock.patch('payment.models.stripe.TaxRate.create')
    @mock.patch('payment.models.stripe.Coupon.create')
    def test_order_total_with_discount_and_tax(self, coupon, tax_rate):
        coupon.return_value = SimpleNamespace(id='coupon_1')
        tax_rate.return_value = SimpleNamespace(id='txr_1')
        discount = Discount.objects.create(name='10', percent=Decimal('10'))
        tax = Tax.objects.create(name='VAT', percentage=Decimal('20'))
        order = Order.objects.create(discount=discount, tax=tax)
        order.items.add(self.a, self.b)
        # 3500 - 10% = 3150, + 20% = 3780
        self.assertEqual(order.get_total_price(), 3780)

    @mock.patch('payment.models.stripe.Coupon.create')
    def test_discount_creates_coupon_once(self, coupon):
        coupon.return_value = SimpleNamespace(id='coupon_1')
        discount = Discount.objects.create(name='5', percent=Decimal('5'))
        discount.save()
        self.assertEqual(discount.coupon_id, 'coupon_1')
        coupon.assert_called_once()

    @mock.patch('payment.models.stripe.TaxRate.create')
    def test_tax_creates_rate(self, tax_rate):
        tax_rate.return_value = SimpleNamespace(id='txr_1')
        tax = Tax.objects.create(name='VAT', percentage=Decimal('18'))
        self.assertEqual(tax.tax_rate_id, 'txr_1')


@override_settings(STRIPE_PUBLIC_KEY='pk_test_from_settings')
class ViewTests(TestCase):
    def setUp(self):
        self.item = Item.objects.create(name='Book', description='d', price=1500)

    def test_item_page_uses_key_from_settings(self):
        response = self.client.get(reverse('item_detail', args=[self.item.id]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'pk_test_from_settings')
        self.assertContains(response, 'Book')

    def test_item_404(self):
        self.assertEqual(self.client.get('/item/999/').status_code, 404)
        self.assertEqual(self.client.get('/buy/999/').status_code, 404)

    @mock.patch('payment.views.stripe.checkout.Session.create')
    def test_buy_item_returns_session_id(self, create):
        create.return_value = make_session()
        response = self.client.get(reverse('buy_item', args=[self.item.id]))
        self.assertEqual(response.json(), {'id': 'cs_test_123'})
        kwargs = create.call_args.kwargs
        self.assertEqual(kwargs['mode'], 'payment')
        self.assertEqual(
            kwargs['line_items'][0]['price_data']['unit_amount'], 1500
        )
        self.assertTrue(kwargs['success_url'].endswith('/success/'))

    @mock.patch('payment.views.stripe.checkout.Session.create')
    @mock.patch('payment.models.stripe.TaxRate.create')
    @mock.patch('payment.models.stripe.Coupon.create')
    def test_buy_order_passes_discount_and_tax(self, coupon, tax_rate, create):
        coupon.return_value = SimpleNamespace(id='coupon_1')
        tax_rate.return_value = SimpleNamespace(id='txr_1')
        create.return_value = make_session('cs_order')
        order = Order.objects.create(
            discount=Discount.objects.create(name='d', percent=Decimal('10')),
            tax=Tax.objects.create(name='t', percentage=Decimal('20')),
        )
        order.items.add(self.item)
        response = self.client.get(reverse('buy_order', args=[order.id]))
        self.assertEqual(response.json(), {'id': 'cs_order'})
        kwargs = create.call_args.kwargs
        self.assertEqual(kwargs['discounts'], [{'coupon': 'coupon_1'}])
        self.assertEqual(kwargs['line_items'][0]['tax_rates'], ['txr_1'])

    def test_order_page(self):
        order = Order.objects.create()
        order.items.add(self.item)
        response = self.client.get(reverse('order_detail', args=[order.id]))
        self.assertContains(response, 'Total: $15.00')

    def test_success_and_cancel_pages(self):
        self.assertEqual(self.client.get(reverse('success')).status_code, 200)
        self.assertEqual(self.client.get(reverse('cancel')).status_code, 200)
