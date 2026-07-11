# -*- coding: utf-8 -*-
{
    'name': 'Product Sales & Purchase History Extension',
    'version': '19.0.1.0.0',
    'category': 'Sales/Management',
    'summary': 'View Sales, Purchase, and PoS line history on Product and Variant views instantly.',
    'description': """
Product Transaction History Extension
=====================================
This module provides complete transparency for your sales, procurement, and retail operations 
by aggregating historical transaction lines natively inside the product and product variant forms.
    """,
    'author': 'SAID KRAIM',
    'license': 'LGPL-3',
    'price': 21.00,
    'currency': 'EUR',
    'depends': ['product', 'sale_management', 'purchase', 'stock'],
    'data': [
        'security/ir.model.access.csv',

        'views/product_template.xml',
        'views/product_product.xml',
    ],

    'installable': True,
    'application': False,
    'auto_install': False,
}
