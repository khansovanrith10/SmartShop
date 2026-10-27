from django.db.models import Sum

from .models import Cart, Wishlist


def cart_count(request):
    session_key = request.session.session_key
    if not session_key:
        return {'cart_count': 0, 'wishlist_count': 0}

    cart_total = Cart.objects.filter(session_key=session_key).aggregate(
        total=Sum('items__quantity'),
    )['total']

    wishlist_total = Wishlist.objects.filter(session_key=session_key).count()

    return {
        'cart_count': cart_total or 0,
        'wishlist_count': wishlist_total,
    }
