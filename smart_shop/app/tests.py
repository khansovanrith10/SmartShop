from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Cart, CartItem, Order, OrderItem, Payment, Product


class CheckoutPersistenceTests(TestCase):
    def setUp(self):
        self.product = Product.objects.create(
            slug='test-candle',
            name='Test Candle',
            category='Home Decor',
            room='Living',
            description='A test item',
            price='32.00',
            image='test-image',
            badge='',
            color='Brown',
            material='Natural wax',
            rating='4.9',
        )

    def test_product_is_rendered_from_database(self):
        response = self.client.get(reverse('shop_all'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test Candle')
        self.assertContains(response, 'value="test-candle"')

    def test_add_and_submit_order_persists_checkout_records(self):
        add_response = self.client.post(
            reverse('add_to_cart'),
            {'product_id': self.product.slug},
        )

        self.assertRedirects(add_response, reverse('checkout'))
        cart = Cart.objects.get()
        self.assertEqual(CartItem.objects.get(cart=cart).quantity, 1)
        checkout_response = self.client.get(reverse('checkout'))
        self.assertContains(checkout_response, 'app/khqr-payment.png')
        self.assertContains(checkout_response, '$40.00')
        self.assertNotContains(checkout_response, '$40.00.00')

        response = self.client.post(reverse('checkout'), {
            'email': 'customer@example.com',
            'first_name': 'Test',
            'last_name': 'Customer',
            'address': '123 Example Street',
            'city': 'Phnom Penh',
            'postal_code': '12000',
            'phone': '+85512345678',
        })

        order = Order.objects.get()
        self.assertRedirects(
            response,
            reverse('order_confirmation', kwargs={'order_id': order.pk}),
        )
        self.assertEqual(order.subtotal, 32)
        self.assertEqual(order.shipping, 8)
        self.assertEqual(order.total, 40)
        self.assertEqual(OrderItem.objects.get(order=order).product_name, 'Test Candle')
        self.assertEqual(order.payment.status, Payment.Status.PENDING)
        self.assertEqual(order.payment.amount, 40)
        confirmation = self.client.get(
            reverse('order_confirmation', kwargs={'order_id': order.pk}),
        )
        self.assertContains(confirmation, 'KHQR payment instructions')
        self.assertContains(confirmation, 'KHAN SOVANRITH')
        self.assertContains(confirmation, 'app/khqr-payment.png')
        self.assertContains(confirmation, 'Payment has not been verified')
        self.assertFalse(Cart.objects.exists())

        admin_user = get_user_model().objects.create_superuser(
            username='payment-admin',
            email='admin@example.com',
            password='test-password',
        )
        self.client.force_login(admin_user)
        admin_response = self.client.post(
            reverse('admin:app_payment_change', args=[order.payment.pk]),
            {
                'status': Payment.Status.PAID,
                'transaction_reference': 'KHQR-REF-001',
                '_save': 'Save',
            },
        )
        self.assertEqual(admin_response.status_code, 302)
        order.refresh_from_db()
        order.payment.refresh_from_db()
        self.assertEqual(order.payment.status, Payment.Status.PAID)
        self.assertEqual(order.payment.transaction_reference, 'KHQR-REF-001')
        self.assertEqual(order.status, Order.Status.PROCESSING)

    def test_invalid_checkout_does_not_create_an_order(self):
        self.client.post(reverse('add_to_cart'), {'product_id': self.product.slug})

        response = self.client.post(reverse('checkout'), {'email': 'not-an-email'})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Enter a valid email address')
        self.assertFalse(Order.objects.exists())
