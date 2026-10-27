import uuid

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.urls import reverse


class Product(models.Model):
    slug = models.SlugField(max_length=80, primary_key=True)
    name = models.CharField(max_length=160)
    category = models.CharField(max_length=80)
    room = models.CharField(max_length=40)
    description = models.CharField(max_length=255)
    long_description = models.TextField(blank=True, default='')
    price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    discount_price = models.DecimalField(
        max_digits=10, decimal_places=2,
        null=True, blank=True,
        validators=[MinValueValidator(0)],
        help_text='Sale price — leave blank if not on sale',
    )
    image = models.CharField(max_length=100)
    badge = models.CharField(max_length=40, blank=True)
    color = models.CharField(max_length=40)
    material = models.CharField(max_length=80)
    rating = models.DecimalField(max_digits=2, decimal_places=1, validators=[
        MinValueValidator(0),
        MaxValueValidator(5),
    ])
    review_count = models.PositiveIntegerField(default=0)
    stock_count = models.PositiveIntegerField(default=10)
    is_active = models.BooleanField(default=True)
    in_stock = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']
        db_table = "tbl_product"

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('product_detail', kwargs={'slug': self.slug})

    @property
    def effective_price(self):
        """Return the sale price if set, otherwise the regular price."""
        return self.discount_price if self.discount_price else self.price

    @property
    def discount_pct(self):
        """Return the integer discount percentage, or 0 if no sale."""
        if self.discount_price and self.discount_price < self.price:
            return round((1 - self.discount_price / self.price) * 100)
        return 0

    @property
    def stock_status(self):
        if not self.in_stock or self.stock_count == 0:
            return 'out_of_stock'
        if self.stock_count <= 3:
            return 'low_stock'
        return 'in_stock'


class Cart(models.Model):
    session_key = models.CharField(max_length=40, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "tbl_cart"

    def __str__(self):
        return f'Cart {self.pk}'


class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='cart_items')
    quantity = models.PositiveSmallIntegerField(
        default=1,
        validators=[MinValueValidator(1), MaxValueValidator(99)],
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['cart', 'product'], name='unique_product_per_cart'),
            models.CheckConstraint(condition=models.Q(quantity__gte=1), name='cart_item_quantity_positive'),
            models.CheckConstraint(condition=models.Q(quantity__lte=99), name='cart_item_quantity_max_99'),
        ]
        db_table = "tbl_cart_item"

    def __str__(self):
        return f'{self.quantity} × {self.product}'


class Order(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        PROCESSING = 'processing', 'Processing'
        SHIPPED = 'shipped', 'Shipped'
        DELIVERED = 'delivered', 'Delivered'
        COMPLETED = 'completed', 'Completed'
        CANCELLED = 'cancelled', 'Cancelled'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField()
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    address = models.CharField(max_length=255)
    city = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=30)
    phone = models.CharField(max_length=30)
    notes = models.TextField(blank=True, default='')
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    shipping = models.DecimalField(max_digits=10, decimal_places=2)
    total = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        db_table = "tbl_order"

    def __str__(self):
        return f'Order {self.pk}'

    @property
    def status_icon(self):
        icons = {
            'pending': 'hourglass-split',
            'processing': 'gear',
            'shipped': 'truck',
            'delivered': 'box-seam',
            'completed': 'check-circle-fill',
            'cancelled': 'x-circle',
        }
        return icons.get(self.status, 'circle')

    @property
    def status_color(self):
        colors = {
            'pending': 'warning',
            'processing': 'info',
            'shipped': 'primary',
            'delivered': 'success',
            'completed': 'success',
            'cancelled': 'danger',
        }
        return colors.get(self.status, 'secondary')


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(
        Product,
        on_delete=models.SET_NULL,
        related_name='order_items',
        null=True,
        blank=True,
    )
    product_name = models.CharField(max_length=160)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(99)])

    class Meta:
        constraints = [
            models.CheckConstraint(condition=models.Q(quantity__gte=1), name='order_item_quantity_positive'),
            models.CheckConstraint(condition=models.Q(quantity__lte=99), name='order_item_quantity_max_99'),
        ]
        db_table = "tbl_order_item"

    def __str__(self):
        return f'{self.quantity} × {self.product_name}'

    @property
    def line_total(self):
        return self.unit_price * self.quantity


class Payment(models.Model):
    class Provider(models.TextChoices):
        BAKONG_KHQR = 'bakong_khqr', 'Bakong KHQR'

    class Status(models.TextChoices):
        DEMO_ONLY = 'demo_only', 'Demo only - not payable'
        PENDING = 'pending', 'Pending'
        PAID = 'paid', 'Paid'
        FAILED = 'failed', 'Failed'
        REFUNDED = 'refunded', 'Refunded'

    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='payment')
    provider = models.CharField(max_length=30, choices=Provider.choices, default=Provider.BAKONG_KHQR)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DEMO_ONLY)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default='USD')
    transaction_reference = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "tbl_payment"

    def __str__(self):
        return f'{self.get_provider_display()} payment for {self.order_id}'


class Wishlist(models.Model):
    session_key = models.CharField(max_length=40)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='wishlisted_by')
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "tbl_wishlist"
        unique_together = ('session_key', 'product')
        ordering = ['-added_at']

    def __str__(self):
        return f'{self.session_key} → {self.product}'
