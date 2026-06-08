# -*- coding: utf-8 -*-
{
    'name': 'Customer Statement',
    'version': '18.0.2.0.0',
    'category': 'Accounting/Accounting',
    'summary': 'Customer Statement Report with Weekly Auto-Send & Follow-up Reminders',
    'description': """
Customer Statement Module
=========================

This module provides Customer/Vendor Statement reports commonly used in accounting.

Features (v2.0.0):
------------------
* **Haftalık Otomatik Ekstre Maili** — Scheduler ile PDF ekstre otomatik gönderilir
* **Follow-up Hatırlatma Sistemi** — Vadesi geçmiş borçlular için çok seviyeli hatırlatma
* **Gönderim Loglama** — Tüm ekstre ve follow-up gönderimlerini takip edin
* **Opt-out** — Müşteri kartından otomatik gönderimi durdurabilirsiniz
* **Multi-company** desteği
* Partner bazlı ekstre oluşturma
* Tarih aralığı seçimi
* Açılış bakiyesi hesaplama
* Kümülatif bakiye (running balance)
* Açık kalemler filtresi
* Multiple Journal Filter
* PDF rapor çıktısı
* XLSX/CSV dışa aktarma
* Manuel e-posta gönderimi
* Partner formunda smart button
* Türkçe / İngilizce çift dil desteği
    """,
    'author': 'Coflow Teknoloji, Ali Zeynel AĞCA, Coflow Türkiye Odoo Partner',
    'website': 'https://coflow.com.tr',
    'license': 'LGPL-3',
    'price': 75,
    'currency': 'EUR',
    'depends': [
        'account',
        'mail',
    ],
    'data': [
        # 1) Güvenlik grupları
        'security/security.xml',
        # 2) Eski modeller için CSV (bu modeller zaten DB'de mevcut)
        'security/ir.model.access.csv',
        # 3) Yeni modeller için XML erişim kuralları
        #    'search' attribute kullanır — external ID yerine model adından arama yapar
        #    Bu sayede upgrade sırasındaki ir.model.data timing sorunu önlenir
        'security/ir_model_access_new_models.xml',
        # 4) E-posta şablonları
        'data/mail_template_customer_statement.xml',
        'data/mail_template_followup.xml',
        # 5) Varsayılan follow-up seviyeleri (noupdate=1)
        'data/statement_followup_levels.xml',
        # 6) Cron jobs
        'data/ir_cron.xml',
        # 7) Views
        'views/customer_statement_wizard_views.xml',
        'views/statement_followup_views.xml',
        'views/statement_config_views.xml',
        'views/statement_log_views.xml',
        'views/res_partner_views.xml',
        'views/menuitems.xml',
        # 8) Raporlar
        'report/customer_statement_report.xml',
        'report/customer_statement_templates.xml',
    ],
    'images': [
        'static/description/cover.png',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
}
