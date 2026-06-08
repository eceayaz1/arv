{
    "name": "Coflow Signup Profile",
    "version": "18.0.1.0.0",
    "category": "Website",
    "summary": "Extends website signup with customer profile fields",
    "depends": [
        "auth_signup",
        "website_sale",
    ],
    "data": [
        "data/mail_template_data.xml",
        "views/auth_signup_templates.xml",
        "views/product_template_views.xml",
        "views/product_pricelist_item_views.xml",
        "views/product_website_templates.xml",
        "views/res_partner_views.xml",
        "views/website_settings_views.xml",
    ],
    "assets": {
        "web.assets_frontend": [
            "coflow_signup_profile/static/src/scss/signup.scss",
            "coflow_signup_profile/static/src/js/login.js",
        ],
    },
    "installable": True,
    "application": False,
    "license": "LGPL-3",
}
