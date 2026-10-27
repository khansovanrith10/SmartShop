from decimal import Decimal

from django.db import transaction
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST, require_GET

# pyrefly: ignore[missing-import]
from .forms import CheckoutForm, OrderTrackingForm
# pyrefly: ignore[missing-import]
from .models import Cart, CartItem, Order, OrderItem, Payment, Product, Wishlist


def _get_cart(request, create=False):
    session_key = request.session.session_key
    if not session_key and create:
        request.session.create()
        session_key = request.session.session_key

    cart = Cart.objects.filter(session_key=session_key).first() if session_key else None
    legacy_cart = request.session.get('cart', {})
    if legacy_cart and isinstance(legacy_cart, dict) and session_key:
        if cart is None:
            cart = Cart.objects.create(session_key=session_key)
        if cart is not None:
            valid_products = Product.objects.in_bulk(legacy_cart.keys(), field_name='slug')
            for product_id, quantity in legacy_cart.items():
                product = valid_products.get(product_id)
                if product is None or not isinstance(quantity, int) or quantity < 1:
                    continue
                item, created = CartItem.objects.get_or_create(
                    cart=cart,
                    product=product,
                    defaults={'quantity': min(quantity, 99)},
                )
                if not created:
                    item.quantity = min(item.quantity + quantity, 99)
                    item.save(update_fields=['quantity'])
        request.session.pop('cart', None)
        request.session.modified = True

    if cart is None and create:
        cart = Cart.objects.create(session_key=session_key)
    return cart


def _checkout_context(cart, form=None, checkout_error=''):
    items = []
    if cart is not None:
        for item in cart.items.select_related('product'):
            items.append({
                'id': item.product.slug,
                'name': item.product.name,
                'description': item.product.description,
                'image': item.product.image,
                'quantity': item.quantity,
                'unit_price': item.product.effective_price,
                'line_total': item.product.effective_price * item.quantity,
                'cart_item_id': item.pk,
            })

    subtotal = sum((item['line_total'] for item in items), Decimal('0.00'))
    shipping = Decimal('0.00') if subtotal >= Decimal('100.00') else (
        Decimal('8.00') if subtotal else Decimal('0.00')
    )
    return {
        'items': items,
        'subtotal': subtotal,
        'shipping': shipping,
        'total': subtotal + shipping,
        'form': form or CheckoutForm(),
        'checkout_error': checkout_error,
    }


def home(request):
    featured = Product.objects.filter(is_active=True, in_stock=True).order_by('-rating')[:4]
    return render(request, 'home.html', {
        'title': 'Haven & Home — Thoughtful Goods for Everyday Living',
        'featured_products': featured,
    })


def shop_all(request):
    room_filter = request.GET.get('room', '').strip().title()
    search_q = request.GET.get('q', '').strip()
    category_filter = request.GET.get('category', '').strip()

    if room_filter not in {'Living', 'Bedroom', 'Dining', 'Entryway'}:
        room_filter = ''

    qs = Product.objects.filter(is_active=True, in_stock=True)

    if search_q:
        qs = qs.filter(
            Q(name__icontains=search_q) |
            Q(description__icontains=search_q) |
            Q(category__icontains=search_q) |
            Q(material__icontains=search_q)
        )

    # Get wishlist slugs for this session
    session_key = request.session.session_key
    wishlist_slugs = set()
    if session_key:
        wishlist_slugs = set(
            Wishlist.objects.filter(session_key=session_key).values_list('product_id', flat=True)
        )

    return render(request, 'ShopAll/index.html', {
        'products': qs,
        'room_filter': room_filter,
        'search_q': search_q,
        'category_filter': category_filter,
        'wishlist_slugs': wishlist_slugs,
    })


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug, is_active=True)
    related = Product.objects.filter(
        is_active=True, in_stock=True, category=product.category
    ).exclude(slug=slug)[:4]

    session_key = request.session.session_key
    in_wishlist = False
    if session_key:
        in_wishlist = Wishlist.objects.filter(session_key=session_key, product=product).exists()

    return render(request, 'product_detail.html', {
        'product': product,
        'related': related,
        'in_wishlist': in_wishlist,
    })

@require_POST
def add_to_cart(request):
    qty = max(1, min(int(request.POST.get('quantity', 1) or 1), 99))
    product = Product.objects.filter(
        slug=request.POST.get('product_id', ''),
        is_active=True,
        in_stock=True,
    ).first()
    if product is None:
        return redirect('shop_all')

    cart = _get_cart(request, create=True)
    item, created = CartItem.objects.get_or_create(
        cart=cart,
        product=product,
        defaults={'quantity': qty},
    )
    if not created:
        item.quantity = min(item.quantity + qty, 99)
        item.save(update_fields=['quantity'])

    next_url = request.POST.get('next', '')
    if next_url:
        return redirect(next_url)
    return redirect('checkout')


@require_POST
def remove_from_cart(request, product_id):
    cart = _get_cart(request)
    if cart is not None:
        CartItem.objects.filter(cart=cart, product_id=product_id).delete()
    return redirect('checkout')


@require_POST
def update_cart_quantity(request, product_id):
    """AJAX-friendly: increase or decrease quantity by 1."""
    action = request.POST.get('action', '')  # 'inc' or 'dec'
    cart = _get_cart(request)
    if cart is None:
        return redirect('checkout')

    item = CartItem.objects.filter(cart=cart, product_id=product_id).first()
    if item:
        if action == 'inc':
            item.quantity = min(item.quantity + 1, 99)
            item.save(update_fields=['quantity'])
        elif action == 'dec':
            if item.quantity <= 1:
                item.delete()
            else:
                item.quantity -= 1
                item.save(update_fields=['quantity'])
    return redirect('checkout')



@require_POST
def toggle_wishlist(request, slug):
    product = get_object_or_404(Product, slug=slug, is_active=True)
    if not request.session.session_key:
        request.session.create()
    session_key = request.session.session_key

    obj, created = Wishlist.objects.get_or_create(session_key=session_key, product=product)
    if not created:
        obj.delete()
        in_wishlist = False
    else:
        in_wishlist = True

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({'in_wishlist': in_wishlist, 'product': product.name})

    next_url = request.POST.get('next', request.META.get('HTTP_REFERER', '/'))
    return redirect(next_url)


def wishlist(request):
    session_key = request.session.session_key
    items = []
    if session_key:
        items = Wishlist.objects.filter(session_key=session_key).select_related('product')
    return render(request, 'wishlist.html', {'wishlist_items': items})


def checkout(request):
    cart = _get_cart(request)
    form = CheckoutForm(request.POST or None)
    if request.method == 'POST':
        if cart is None or not cart.items.exists():
            return redirect('checkout')
        if form.is_valid():
            with transaction.atomic():
                cart = Cart.objects.select_for_update().filter(pk=cart.pk).first()
                if cart is None:
                    return redirect('checkout')
                cart_items = list(cart.items.select_related('product').order_by('pk'))
                if not cart_items:
                    return redirect('checkout')

                unavailable = [
                    item.product.name for item in cart_items
                    if not item.product.is_active or not item.product.in_stock
                ]
                if unavailable:
                    return render(request, 'checkout.html', _checkout_context(
                        cart,
                        form,
                        'One or more items are no longer available. Please review your cart.',
                    ))

                subtotal = sum(
                    (item.product.effective_price * item.quantity for item in cart_items),
                    Decimal('0.00'),
                )
                shipping = Decimal('0.00') if subtotal >= Decimal('100.00') else Decimal('8.00')
                order = Order.objects.create(
                    email=form.cleaned_data['email'],
                    first_name=form.cleaned_data['first_name'],
                    last_name=form.cleaned_data['last_name'],
                    address=form.cleaned_data['address'],
                    city=form.cleaned_data['city'],
                    postal_code=form.cleaned_data['postal_code'],
                    phone=form.cleaned_data['phone'],
                    notes=form.cleaned_data.get('notes', ''),
                    subtotal=subtotal,
                    shipping=shipping,
                    total=subtotal + shipping,
                )
                OrderItem.objects.bulk_create([
                    OrderItem(
                        order=order,
                        product=item.product,
                        product_name=item.product.name,
                        unit_price=item.product.effective_price,
                        quantity=item.quantity,
                    )
                    for item in cart_items
                ])
                Payment.objects.create(
                    order=order,
                    provider=Payment.Provider.BAKONG_KHQR,
                    status=Payment.Status.PENDING,
                    amount=order.total,
                )
                cart.delete()
            return redirect('order_confirmation', order_id=order.pk)

    return render(request, 'checkout.html', _checkout_context(cart, form))


def order_confirmation(request, order_id):
    order = get_object_or_404(
        Order.objects.prefetch_related('items').select_related('payment'),
        pk=order_id,
    )
    return render(request, 'order_confirmation.html', {'order': order})


def order_tracking(request):
    """Public order tracker — looks up by order UUID + email."""
    form = OrderTrackingForm(request.GET or None)
    order = None
    error = ''

    ORDER_STEPS = [
        ('pending',    'Order Placed',   'hourglass-split'),
        ('processing', 'Processing',     'gear'),
        ('shipped',    'Shipped',        'truck'),
        ('delivered',  'Out for Delivery', 'box-seam'),
        ('completed',  'Delivered',      'check-circle-fill'),
    ]
    STEP_ORDER = [s[0] for s in ORDER_STEPS]

    if form.is_valid():
        try:
            order = Order.objects.prefetch_related('items').select_related('payment').get(
                pk=form.cleaned_data['order_id'],
                email__iexact=form.cleaned_data['email'],
            )
        except Order.DoesNotExist:
            error = 'No order found with that ID and email combination. Please double-check and try again.'

    # Determine which steps are "completed" relative to current status
    completed_steps = set()
    if order and order.status in STEP_ORDER:
        idx = STEP_ORDER.index(order.status)
        completed_steps = set(STEP_ORDER[:idx])

    return render(request, 'order_tracking.html', {
        'form': form,
        'order': order,
        'error': error,
        'order_steps': ORDER_STEPS,
        'completed_steps': completed_steps,
    })

@require_GET
def search_suggestions(request):
    q = request.GET.get('q', '').strip()
    if len(q) < 2:
        return JsonResponse({'results': []})

    products = Product.objects.filter(
        is_active=True,
        in_stock=True,
    ).filter(
        Q(name__icontains=q) | Q(category__icontains=q) | Q(material__icontains=q)
    ).values('slug', 'name', 'category', 'price', 'image', 'discount_price')[:8]

    results = []
    for p in products:
        eff = p['discount_price'] or p['price']
        results.append({
            'slug': p['slug'],
            'name': p['name'],
            'category': p['category'],
            'price': float(eff),
            'image': p['image'],
            'url': f"/products/{p['slug']}/",
        })
    return JsonResponse({'results': results})
