from decimal import Decimal

from django.db import migrations


PRODUCTS = [
    {
        'slug': 'linen-lounge-pants',
        'name': 'Linen Lounge Pants',
        'category': 'Apparel',
        'room': 'Bedroom',
        'description': 'Relaxed fit · Natural flax',
        'price': '68.00',
        'image': 'photo-1616486338812-3dadae4b4ace',
        'badge': 'ESSENTIAL',
        'color': 'Natural',
        'material': 'Organic cotton',
        'rating': '4.9',
    },
    {
        'slug': 'handmade-stoneware-set',
        'name': 'Handmade Stoneware Set',
        'category': 'Kitchen & Dining',
        'room': 'Dining',
        'description': 'Set of 4 · Warm sand',
        'price': '54.00',
        'image': 'photo-1499933374294-4584851497cc',
        'badge': 'BEST SELLER',
        'color': 'Sand',
        'material': 'Stoneware',
        'rating': '4.8',
    },
    {
        'slug': 'pour-over-candle',
        'name': 'The Pour-Over Candle',
        'category': 'Home Decor',
        'room': 'Living',
        'description': 'Warm cedar · 40 hour burn',
        'price': '32.00',
        'image': 'photo-1507473885765-e6ed057f782c',
        'badge': 'HAND POURED',
        'color': 'Brown',
        'material': 'Natural wax',
        'rating': '4.9',
    },
    {
        'slug': 'canvas-market-tote',
        'name': 'Canvas Market Tote',
        'category': 'Bags & Accessories',
        'room': 'Entryway',
        'description': 'Everyday carry · Recycled canvas',
        'price': '42.00',
        'image': 'photo-1494438639946-1ebd1d20bf85',
        'badge': 'MADE TO LAST',
        'color': 'Natural',
        'material': 'Recycled cotton',
        'rating': '4.7',
    },
    {
        'slug': 'weekend-carryall',
        'name': 'Weekend Carryall',
        'category': 'Bags & Accessories',
        'room': 'Entryway',
        'description': 'Room for more · Heritage canvas',
        'price': '96.00',
        'image': 'photo-1598300056393-4aac492f4344',
        'badge': '',
        'color': 'Brown',
        'material': 'Recycled cotton',
        'rating': '4.8',
    },
    {
        'slug': 'olivewood-serving-board',
        'name': 'Olivewood Serving Board',
        'category': 'Kitchen & Dining',
        'room': 'Dining',
        'description': 'Hand-carved · Natural grain',
        'price': '48.00',
        'image': 'photo-1600607687939-ce8a6c25118c',
        'badge': 'HANDMADE',
        'color': 'Green',
        'material': 'Olivewood',
        'rating': '4.9',
    },
    {
        'slug': 'marina-wool-cushion-cover',
        'name': 'Marina Wool Cushion Cover',
        'category': 'Home Decor',
        'room': 'Living',
        'description': 'Soft woven texture · 18 × 18 in',
        'price': '58.00',
        'image': 'photo-1616486029423-aaa4789e8c9a',
        'badge': 'COZY PICK',
        'color': 'Natural',
        'material': 'Organic cotton',
        'rating': '4.8',
    },
    {
        'slug': 'wildflower-vase',
        'name': 'Everlasting Wildflower Vase',
        'category': 'Home Decor',
        'room': 'Living',
        'description': 'One-of-a-kind · Handmade ceramic',
        'price': '72.00',
        'image': 'photo-1600210492486-724fe5c67fb0',
        'badge': '',
        'color': 'Sand',
        'material': 'Stoneware',
        'rating': '5.0',
    },
]


def seed_products(apps, schema_editor):
    Product = apps.get_model('app', 'Product')
    if Product._meta.db_table not in schema_editor.connection.introspection.table_names():
        return
    for product in PRODUCTS:
        values = product.copy()
        values['price'] = Decimal(values['price'])
        values['rating'] = Decimal(values['rating'])
        Product.objects.update_or_create(slug=values.pop('slug'), defaults=values)


def remove_seeded_products(apps, schema_editor):
    Product = apps.get_model('app', 'Product')
    if Product._meta.db_table not in schema_editor.connection.introspection.table_names():
        return
    Product.objects.filter(slug__in=[product['slug'] for product in PRODUCTS]).delete()


class Migration(migrations.Migration):
    dependencies = [
        ('app', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(seed_products, remove_seeded_products),
    ]
