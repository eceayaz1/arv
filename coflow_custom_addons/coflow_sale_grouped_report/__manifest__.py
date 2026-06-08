# -*- coding: utf-8 -*-
{
    'name': 'Sale Order Grouped Product Report',
    'summary': 'Aynı ürün birden fazla fiyat satırında girildiğinde ürün adını tek seferde gösterir.',
    'version': '18.0.1.0.0',
    'author': 'Coflow',
    'website': 'https://coflow.com.tr',
    'category': 'Sales/Sales',
    'depends': ['sale'],
    'data': [
        'report/sale_report_grouped.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
    'license': 'LGPL-3',
}
