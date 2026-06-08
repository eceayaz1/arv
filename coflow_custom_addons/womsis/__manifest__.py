# -*- coding: utf-8 -*-
{
    'name': "Vomsis Transaction",

    'summary': "Vomsis Banka Hareketlerinin ",

    'description': """Vomsis Banka Hareketlerinin  liste ve form Çalışması
    
    """,

    'author': "Coflow  Teknoloji",
    'website': "https://coflow.com.tr",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/15.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Accounting',
    'version': '0.46',

    # any module necessary for this one to work correctly
    'depends': ['base','contacts'],

    # always loaded
    'data': [
        'security/ir.model.access.csv',
        'views/views.xml',
        'views/bank_transaction.xml',
        'views/view_buton_menus.xml',
        #'views/templates.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
    ],
}

