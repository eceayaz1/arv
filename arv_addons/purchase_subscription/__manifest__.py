# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html).
{
    'name': 'Purchase Subscription',
    "version": "18.0.1.0.0",
    'summary': "An easy way to manage your provider's subscriptions.",
    'category': 'Purchases',
    'installable': True,
    'application': True,
    'license' : 'AGPL-3',
    'depends': ['base', 'mail', 'product', 'account', 'analytic'],
    'data': [
        'data/purchase_contract_data.xml',
        'security/purchase_subscription_security.xml',
        'security/ir.model.access.csv',
        'views/product_template_views.xml',
        'views/res_partner_views.xml',
        'views/purchase_subscription_views.xml',
        'views/account_invoice_views.xml',
    ],
    'author': 'Sudokeys',
    'description':
    """
        This module is used to trigger a recurrency provider invoice :
            - Rent
            - Telephone/ internet subscription
            - Any other regular payment that needs a recurrent invoice.
    """
}
