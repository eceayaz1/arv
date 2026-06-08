# -*- coding: utf-8 -*-
{
    'name': 'Theme ARV Ecommerce',
    'category': 'Theme/eCommerce',
    'version': '18.0.1.0.0',
    'sequence': 1,
    'author': 'Ayaz',
    'website': 'https://example.com',
    'summary': 'ARV ecommerce storefront theme for Odoo 18.',
    'depends': [
        'website',
        'web_editor',
        'stock',
        'website_sale',
        'website_sale_wishlist',
    ],
    'data': [
        'views/website_settings_views.xml',
        'views/theme_arv_templates.xml',
    ],
    'assets': {
        'web._assets_primary_variables': [
            ('before', 'website/static/src/scss/options/colors/user_color_palette.scss', '/theme_arv_ecommerce/static/src/scss/user_color_palette.scss'),
            ('before', 'website/static/src/scss/options/user_values.scss', '/theme_arv_ecommerce/static/src/scss/user_values.scss'),
        ],
        'website.assets_frontend': [
            '/theme_arv_ecommerce/static/src/scss/theme.scss',
            '/theme_arv_ecommerce/static/src/css/theme.css',
        ],
        'web.assets_frontend_lazy': [
            '/theme_arv_ecommerce/static/src/js/product_page.js',
            '/theme_arv_ecommerce/static/src/js/theme_arv.js',
        ],
    },
    'images': [
        'static/description/icon.png',
    ],
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}
