# -*- coding: utf-8 -*-
{
    'name': 'ARV Style Invoice Template (NL)',
    'summary': 'Custom Dutch invoice template with Article Code, VAT%, and bank details',
    'version': '18.0.1.0.1',
    'license': 'LGPL-3',
    'author': 'Coflow Teknoloji',
    'website': 'https://coflow.com.tr',
    'live_test_url': 'https://coflow.com.tr',
    'category': 'Accounting/Reporting',
    'depends': ['account', 'web'],
    'data': [
        'data/report_paperformat.xml',
        'reports/report_invoice_action.xml',
        'reports/report_invoice_template.xml',
    ],
    'assets': {
        'web.report_assets_common': [
            'coflow_invoice_arv/static/src/css/report_arv.css',
        ],
    },
    'installable': True,
    'application': False,
}