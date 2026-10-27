from decimal import Decimal

from django.db import migrations


PRODUCTS = [
    {
        'slug': 'relaxed-cotton-tee',
        'name': 'Relaxed Cotton Tee',
        'category': 'Apparel',
        'room': 'Bedroom',
        'description': 'Everyday comfort · Soft organic cotton',
        'price': '36.00',
        'image': 'photo-1521572163474-6864f9cf17ab',
        'badge': 'EVERYDAY',
        'color': 'White',
        'material': 'Organic cotton',
        'rating': '4.8',
    },
    {
        'slug': 'woven-throw-blanket',
        'name': 'Woven Throw Blanket',
        'category': 'Home Decor',
        'room': 'Living',
        'description': 'Soft layers · Textured cotton weave',
        'price': '84.00',
        'image': 'photo-1600369671236-e74521d4b6ad',
        'badge': 'COZY PICK',
        'color': 'Cream',
        'material': 'Cotton',
        'rating': '4.9',
    },
    {
        'slug': 'ceramic-breakfast-bowl',
        'name': 'Ceramic Breakfast Bowl',
        'category': 'Kitchen & Dining',
        'room': 'Dining',
        'description': 'Hand-finished · A table-ready staple',
        'price': '28.00',
        'image': 'photo-1493106641515-6b5631de4bb9',
        'badge': 'HANDMADE',
        'color': 'Sand',
        'material': 'Stoneware',
        'rating': '4.7',
    },
    {
        'slug': 'leather-card-holder',
        'name': 'Leather Card Holder',
        'category': 'Bags & Accessories',
        'room': 'Entryway',
        'description': 'Slim everyday carry · Naturally tanned',
        'price': '39.00',
        'image': 'photo-1627123424574-724758594e93',
        'badge': 'MADE TO LAST',
        'color': 'Brown',
        'material': 'Full-grain leather',
        'rating': '4.8',
    },
    {
        'slug': 'ribbed-glass-tumbler-set',
        'name': 'Ribbed Glass Tumbler Set',
        'category': 'Kitchen & Dining',
        'room': 'Dining',
        'description': 'Set of 4 · Clear ribbed glass',
        'price': '34.00',
        'image': 'photo-1513558161293-cdaf765edfd7',
        'badge': 'BEST SELLER',
        'color': 'Clear',
        'material': 'Glass',
        'rating': '4.8',
    },
    {
        'slug': 'minimalist-table-lamp',
        'name': 'Minimalist Table Lamp',
        'category': 'Home Decor',
        'room': 'Living',
        'description': 'Warm ambient light · Sculptural shape',
        'price': '118.00',
        'image': 'photo-1507473885765-e6ed057f782c',
        'badge': 'DESIGN FAVORITE',
        'color': 'Cream',
        'material': 'Ceramic and linen',
        'rating': '4.9',
    },
    {
        'slug': 'everyday-denim-apron',
        'name': 'Everyday Denim Apron',
        'category': 'Apparel',
        'room': 'Dining',
        'description': 'Durable kitchen layer · Adjustable fit',
        'price': '46.00',
        'image': 'photo-1547592180-85f173990554',
        'badge': '',
        'color': 'Indigo',
        'material': 'Cotton denim',
        'rating': '4.6',
    },
    {
        'slug': 'botanical-hand-soap',
        'name': 'Botanical Hand Soap',
        'category': 'Home Decor',
        'room': 'Living',
        'description': 'Gentle daily wash · Fresh botanical scent',
        'price': '18.00',
        'image': 'photo-1608571423902-eed4a5ad8108',
        'badge': 'NATURAL',
        'color': 'Amber',
        'material': 'Plant-based ingredients',
        'rating': '4.7',
    },
    {
        'slug': 'recycled-canvas-backpack',
        'name': 'Recycled Canvas Backpack',
        'category': 'Bags & Accessories',
        'room': 'Entryway',
        'description': 'Lightweight daily carry · Roomy interior',
        'price': '78.00',
        'image': 'photo-1553062407-98eeb64c6a62',
        'badge': 'RECYCLED',
        'color': 'Olive',
        'material': 'Recycled canvas',
        'rating': '4.8',
    },
    {
        'slug': 'acacia-salad-servers',
        'name': 'Acacia Salad Servers',
        'category': 'Kitchen & Dining',
        'room': 'Dining',
        'description': 'Set of 2 · Smooth carved handles',
        'price': '26.00',
        'image': 'photo-1547592180-85f173990554',
        'badge': 'HANDMADE',
        'color': 'Brown',
        'material': 'Acacia wood',
        'rating': '4.7',
    },
    {
        'slug': 'soft-knit-beanie',
        'name': 'Soft Knit Beanie',
        'category': 'Apparel',
        'room': 'Bedroom',
        'description': 'Warm ribbed knit · Easy everyday fit',
        'price': '32.00',
        'image': 'photo-1576871337622-98d48d1cf531',
        'badge': 'SEASONAL',
        'color': 'Charcoal',
        'material': 'Recycled wool blend',
        'rating': '4.6',
    },
    {
        'slug': 'terracotta-planter',
        'name': 'Terracotta Planter',
        'category': 'Home Decor',
        'room': 'Living',
        'description': 'Simple earthy finish · For indoor greens',
        'price': '44.00',
        'image': 'photo-1485955900006-10f4d324d411',
        'badge': '',
        'color': 'Terracotta',
        'material': 'Ceramic',
        'rating': '4.8',
    },
]


def seed_products(apps, schema_editor):
    Product = apps.get_model('app', 'Product')
    for product in PRODUCTS:
        values = product.copy()
        values['price'] = Decimal(values['price'])
        values['rating'] = Decimal(values['rating'])
        Product.objects.update_or_create(slug=values.pop('slug'), defaults=values)


def remove_seeded_products(apps, schema_editor):
    Product = apps.get_model('app', 'Product')
    Product.objects.filter(slug__in=[product['slug'] for product in PRODUCTS]).delete()


class Migration(migrations.Migration):
    dependencies = [
        ('app', '0005_order_notes_order_updated_at_product_discount_price_and_more'),
    ]

    operations = [
        migrations.RunPython(seed_products, remove_seeded_products),
    ]
