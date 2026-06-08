{
    'name': 'Partner Extension',
    'version': '1.1',
    'summary': 'Müşteri Tipi alanı ekler',
    'category': 'Custom',
    'depends': ['base', 'contacts'],
    'data': [
        'views/res_partner_view.xml',
    ],
    'installable': True,
    'auto_install': False,
    'application' : True,
}
