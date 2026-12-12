from decimal import ROUND_HALF_UP, Decimal

import stripe

from django.db import models
from django.conf import settings

from .constants import (
    DECIMAL_PLACES,
    MAX_DIGITS,
    MAX_LENGHT
)

stripe.api_key = settings.STRIPE_SECRET_KEY


class Item(models.Model):
    name = models.CharField(max_length=MAX_LENGHT)
    description = models.TextField()
    price = models.IntegerField()

    def __str__(self):
        return self.name

    def get_display_price(self):
        return f'{self.price / 100:.2f}'

    get_price = get_display_price


class Discount(models.Model):
    name = models.CharField(max_length=MAX_LENGHT)
    percent = models.DecimalField(
        max_digits=MAX_DIGITS,
        decimal_places=DECIMAL_PLACES,
        null=True,
        blank=True
    )
    coupon_id = models.CharField(
        max_length=MAX_LENGHT,
        blank=True,
        null=True
    )

    def __str__(self):
        if self.percent:
            return f'{self.name} ({self.percent}% off)'
        return self.name

    def save(self, *args, **kwargs):
        if not self.coupon_id and self.percent:
            coupon_data = {
                'name': self.name,
                'duration': 'once',
            }
            coupon_data['percent_off'] = float(self.percent)
            coupon = stripe.Coupon.create(**coupon_data)
            self.coupon_id = coupon.id
        super().save(*args, **kwargs)


class Tax(models.Model):
    name = models.CharField(max_length=MAX_LENGHT)
    percentage = models.DecimalField(
        max_digits=MAX_DIGITS,
        decimal_places=DECIMAL_PLACES
    )
    tax_rate_id = models.CharField(
        max_length=MAX_LENGHT,
        blank=True,
        null=True
    )

    def __str__(self):
        return f'{self.name} ({self.percentage}%)'

    def save(self, *args, **kwargs):
        if not self.tax_rate_id:
            tax_rate = stripe.TaxRate.create(
                display_name=self.name,
                percentage=float(self.percentage),
                inclusive=False,
            )
            self.tax_rate_id = tax_rate.id
        super().save(*args, **kwargs)


class Order(models.Model):
    items = models.ManyToManyField(Item)
    discount = models.ForeignKey(
        Discount,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    tax = models.ForeignKey(
        Tax,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Order #{self.id} - {self.items.count()} items'

    def get_total_price(self):
        total = Decimal(sum(item.price for item in self.items.all()))
        if self.discount and self.discount.percent:
            total = total * (Decimal(100) - self.discount.percent) / 100
        if self.tax:
            total = total * (Decimal(100) + self.tax.percentage) / 100
        return int(total.quantize(Decimal('1'), rounding=ROUND_HALF_UP))

    def get_display_total_price(self):
        return f"{self.get_total_price() / 100:.2f}"
