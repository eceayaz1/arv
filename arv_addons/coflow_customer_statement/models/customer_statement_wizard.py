# -*- coding: utf-8 -*-
import base64
import io
from datetime import date, timedelta

import re
from odoo import api, fields, models, _
from odoo.exceptions import UserError
from odoo.tools import format_date, format_amount


class CustomerStatementWizard(models.TransientModel):
    _name = 'coflow.customer.statement.wizard'
    _description = 'Müşteri Ekstresi Wizard'

    _EMAIL_TRANSLATIONS = {
        'tr_TR': {
            'subject': 'Müşteri Ekstreniz - %s',
            'dear': 'Sayın',
            'body': 'Müşteri ekstreniz ekte yer almaktadır.',
            'regards': 'Saygılarımızla,',
            'filename': 'Müşteri Ekstresi',
        },
        'en_US': {
            'subject': 'Your Customer Statement - %s',
            'dear': 'Dear',
            'body': 'Please find your customer statement attached.',
            'regards': 'Best regards,',
            'filename': 'Customer Statement',
        },
        'nl_NL': {
            'subject': 'Uw klantafschrift - %s',
            'dear': 'Beste',
            'body': 'Uw klantafschrift vindt u in de bijlage.',
            'regards': 'Met vriendelijke groet,',
            'filename': 'Klantafschrift',
        },
    }

    name = fields.Char(
        string='Ekstre Adı',
        compute='_compute_name',
        store=False,
    )
    company_id = fields.Many2one(
        'res.company',
        string='Şirket',
        required=True,
        default=lambda self: self.env.company,
    )
    statement_type = fields.Selection([
        ('customer', 'Müşteri Ekstresi (Customer Statement)'),
        ('vendor', 'Tedarikçi Ekstresi (Vendor Statement)'),
    ], string='Ekstre Tipi', default='customer', required=True,
        help='Müşteri veya tedarikçi ekstresi seçin.')
    partner_ids = fields.Many2many(
        'res.partner',
        string='Müşteriler / Tedarikçiler',
        required=True,
        domain="[('customer_rank', '>', 0)] if statement_type == 'customer' else [('supplier_rank', '>', 0)]",
    )
    partner_id = fields.Many2one(
        'res.partner',
        string='Partner',
        compute='_compute_partner_id',
        store=False,
    )
    date_from = fields.Date(
        string='Başlangıç Tarihi',
        required=True,
        default=lambda self: date(2025, 1, 1),
    )
    date_to = fields.Date(
        string='Bitiş Tarihi',
        required=True,
        default=lambda self: date.today(),
    )
    move_state_filter = fields.Selection([
        ('posted', 'Sadece Onaylı (Posted)'),
        ('draft_posted', 'Taslak + Onaylı (Draft + Posted)'),
        ('all', 'Tümü (Draft + Posted + Cancel)'),
    ], string='Hareket Durumu', default='posted',
        help='Hangi durumdaki muhasebe hareketlerinin gösterileceğini seçin.')
    include_payments = fields.Boolean(
        string='Ödemeleri Dahil Et',
        default=True,
        help='İşaretlenirse ödeme kayıtları (tahsilat/tediye) da ekstrede gösterilir.',
    )
    payment_state_filter = fields.Selection([
        ('all', 'Tüm Ödemeler'),
        ('posted', 'Sadece Onaylı Ödemeler'),
        ('reconciled', 'Sadece Eşleştirilmiş Ödemeler'),
    ], string='Ödeme Durumu', default='all',
        help='Hangi durumdaki ödemelerin gösterileceğini seçin.')
    only_unreconciled = fields.Boolean(
        string='Sadece Açık Kalemler',
        default=False,
        help='İşaretlenirse sadece kapatılmamış (açık) satırlar gösterilir.',
    )
    show_foreign_currency = fields.Boolean(
        string='Döviz Bilgisi Göster',
        default=False,
        help='İşaretlenirse işlem para birimi bilgisi de gösterilir.',
    )
    include_initial_balance = fields.Boolean(
        string='Açılış Bakiyesi Dahil',
        default=True,
        help='İşaretlenirse başlangıç tarihinden önceki bakiye açılış olarak gösterilir.',
    )
    group_by_partner = fields.Boolean(
        string='Partner Bazında Grupla',
        default=True,
        help='Çoklu partner seçiminde her partner için ayrı bölüm oluşturur.',
    )
    show_invoice_lines = fields.Boolean(
        string='Fatura Satırlarını Göster',
        default=False,
        help='İşaretlenirse her fatura için ürün/hizmet satırları detaylı olarak gösterilir.',
    )
    journal_ids = fields.Many2many(
        'account.journal',
        string='Journals',
        help='Filter by specific journals. Leave empty to include all journals.',
        domain="[('company_id', '=', company_id)]",
    )
    report_template = fields.Selection([
        ('default', 'Varsayılan Şablon'),
        ('open_orders', 'Açık Sipariş + Faturalar Şablonu'),
    ], string='PDF Şablonu', default='default', required=True,
        help='PDF olarak dışa aktarırken kullanılacak şablonu seçin.\n'
             '• Varsayılan Şablon: Mevcut standart çıktı\n'
             '• Açık Sipariş + Faturalar Şablonu: Sadeleştirilmiş sütunlar (Tarih, Yevmiye Adı, Açıklama, Borç, Alacak, Bakiye) + Açık Sipariş listesi')
    # Preview sonuçları için
    line_ids = fields.One2many(
        'coflow.customer.statement.line',
        'wizard_id',
        string='Ekstre Satırları',
    )
    currency_id = fields.Many2one(
        'res.currency',
        string='Para Birimi',
        related='company_id.currency_id',
        readonly=True,
    )
    invoice_date = fields.Date(
        string='Fatura Tarihi',
        compute='_compute_invoice_date',
        store=False,
    )
    invoice_date_due = fields.Date(
        string='Vade Tarihi',
        compute='_compute_invoice_date_due',
        store=False,
    )
    amount_total_signed = fields.Monetary(
        string='Toplam Tutar',
        currency_field='currency_id',
        compute='_compute_amount_total_signed',
        store=False,
    )
    amount_residual_signed = fields.Monetary(
        string='Kalan Tutar',
        currency_field='currency_id',
        compute='_compute_amount_residual_signed',
        store=False,
    )
    amount_residual = fields.Monetary(
        string='Kalan Tutar (Unsigned)',
        currency_field='currency_id',
        compute='_compute_amount_residual',
        store=False,
    )
    amount_total = fields.Monetary(
        string='Toplam (Unsigned)',
        currency_field='currency_id',
        compute='_compute_amount_total',
        store=False,
    )
    state = fields.Selection([
        ('draft', 'Draft'),
        ('posted', 'Posted'),
        ('cancel', 'Cancelled'),
    ], string='Durum', compute='_compute_state', store=False)
    payment_state = fields.Selection([
        ('not_paid', 'Not Paid'),
        ('in_payment', 'In Payment'),
        ('paid', 'Paid'),
        ('partial', 'Partially Paid'),
        ('reversed', 'Reversed'),
        ('invoicing_legacy', 'Invoicing App Legacy'),
    ], string='Ödeme Durumu', compute='_compute_payment_state', store=False)

    def _compute_invoice_date(self):
        """Dummy compute method"""
        for wizard in self:
            wizard.invoice_date = False

    def _compute_invoice_date_due(self):
        """Dummy compute method"""
        for wizard in self:
            wizard.invoice_date_due = False

    def _compute_amount_total_signed(self):
        """Dummy compute method"""
        for wizard in self:
            wizard.amount_total_signed = 0.0

    def _compute_amount_residual_signed(self):
        """Dummy compute method"""
        for wizard in self:
            wizard.amount_residual_signed = 0.0

    def _compute_amount_residual(self):
        """Dummy compute method"""
        for wizard in self:
            wizard.amount_residual = 0.0

    def _compute_amount_total(self):
        """Dummy compute method"""
        for wizard in self:
            wizard.amount_total = 0.0

    def _compute_state(self):
        """Dummy compute method"""
        for wizard in self:
            wizard.state = 'draft'

    def _compute_payment_state(self):
        """Dummy compute method"""
        for wizard in self:
            wizard.payment_state = 'not_paid'

    def _compute_name(self):
        """Compute wizard name based on partners and dates"""
        for wizard in self:
            if wizard.partner_ids:
                partner_names = ', '.join(wizard.partner_ids.mapped('name')[:3])
                if len(wizard.partner_ids) > 3:
                    partner_names += f' (+{len(wizard.partner_ids) - 3})'
                wizard.name = f"{wizard.statement_type.capitalize()} - {partner_names}"
            else:
                wizard.name = "Müşteri Ekstresi"

    def _compute_partner_id(self):
        """Tekil partner erişimi gereken akışlar için ilk partneri döndür."""
        for wizard in self:
            wizard.partner_id = wizard.partner_ids[:1]

    @api.constrains('date_from', 'date_to')
    def _check_dates(self):
        for wizard in self:
            if wizard.date_from > wizard.date_to:
                raise UserError(_('Başlangıç tarihi bitiş tarihinden büyük olamaz.'))

    def _get_account_types(self):
        """Hesap tiplerini döndür (müşteri veya tedarikçi)"""
        if self.statement_type == 'vendor':
            return ['liability_payable']
        return ['asset_receivable']

    def _get_partner_lang(self, partner):
        """Partner için kullanılacak dili döndür."""
        lang = partner.lang or self.env.context.get('lang') or self.env.user.lang or 'en_US'
        return self._normalize_lang_code(lang)

    def _normalize_lang_code(self, lang_code):
        """Kısa dil kodlarını yüklü locale kodlarına eşleştir."""
        lang_map = {
            'tr': 'tr_TR',
            'en': 'en_US',
            'en_GB': 'en_GB',
            'nl': 'nl_NL',
        }
        return lang_map.get(lang_code, lang_code)

    def _get_statement_filename(self, extension, partner=None):
        """Dil bağlamına uygun dosya adını üret."""
        lang = self._get_partner_lang(partner) if partner else self.env.context.get('lang')
        translations = self._get_email_translations(lang)
        report_label = translations['filename'].replace(' ', '_')
        if partner:
            return f"{report_label}_{partner.name}_{self.date_from}_{self.date_to}.{extension}"
        return f"{report_label}_{self.date_from}_{self.date_to}.{extension}"

    def _get_email_subject(self, partner):
        """Partner diliyle e-posta konusu üret."""
        translations = self._get_email_translations(self._get_partner_lang(partner))
        return translations['subject'] % partner.name

    def _get_email_translations(self, lang_code):
        normalized_lang = self._normalize_lang_code(lang_code or 'en_US')
        if normalized_lang.startswith('en'):
            normalized_lang = 'en_US'
        elif normalized_lang.startswith('nl'):
            normalized_lang = 'nl_NL'
        elif normalized_lang.startswith('tr'):
            normalized_lang = 'tr_TR'
        return self._EMAIL_TRANSLATIONS.get(normalized_lang, self._EMAIL_TRANSLATIONS['en_US'])

    def _get_email_body(self, partner):
        """Partner diliyle e-posta gövdesi üret."""
        translations = self._get_email_translations(self._get_partner_lang(partner))
        return """
            <div style="margin: 0; padding: 0;">
                <p style="margin: 0 0 16px 0;">%s %s,</p>
                <p style="margin: 0 0 16px 0;">%s</p>
                <p style="margin: 0;">%s<br/>%s</p>
            </div>
        """ % (
            translations['dear'],
            partner.name,
            translations['body'],
            translations['regards'],
            self.company_id.name,
        )

    def _strip_html(self, html_text):
        """HTML etiketlerini temizle ve düz metin döndür"""
        if not html_text:
            return ''
        # HTML etiketlerini kaldır
        clean_text = re.sub(r'<[^>]+>', '', html_text)
        # &nbsp; ve benzeri HTML entitylerini temizle
        clean_text = re.sub(r'&[a-zA-Z]+;', ' ', clean_text)
        # Fazla boşlukları temizle
        clean_text = ' '.join(clean_text.split())
        return clean_text.strip()

    def _get_payment_memo(self, move):
        """
        Ödeme için memo/note alanını getir.
        Öncelik: narration (internal note) > ref (communication)
        """
        # Önce narration (internal note) kontrol et
        if move.narration:
            return self._strip_html(move.narration)
        # Sonra ref (payment communication) kontrol et
        if move.ref:
            return move.ref
        return ''

    def _get_move_line_domain(self, partner, date_from=None, date_to=None):
        """
        Move line domain oluştur
        """
        domain = [
            ('company_id', '=', self.company_id.id),
            ('partner_id', '=', partner.id),
            ('account_id.account_type', 'in', self._get_account_types()),
        ]

        # Hareket durumu filtresi
        if self.move_state_filter == 'posted':
            domain.append(('parent_state', '=', 'posted'))
        elif self.move_state_filter == 'draft_posted':
            domain.append(('parent_state', 'in', ('draft', 'posted')))

        if date_from:
            domain.append(('date', '>=', date_from))

        if date_to:
            domain.append(('date', '<=', date_to))

        if self.only_unreconciled:
            # Odoo 18'de amount_residual > 0 veya full_reconcile_id = False
            domain.append(('amount_residual', '!=', 0))

        # Journal filtresi
        if self.journal_ids:
            domain.append(('journal_id', 'in', self.journal_ids.ids))

        return domain

    def _compute_opening_balance(self, partner):
        """
        Başlangıç tarihinden önceki bakiyeyi hesapla
        """
        if not self.include_initial_balance:
            return 0.0

        domain = self._get_move_line_domain(partner, date_to=self.date_from - timedelta(days=1))
        # Eğer sadece açık kalemler seçiliyse, açılış bakiyesinde tüm hareketleri al
        if self.only_unreconciled:
            domain = [d for d in domain if d[0] != 'amount_residual']

        move_lines = self.env['account.move.line'].search(domain)
        return sum(move_lines.mapped('balance'))

    def _get_statement_lines(self, partner):
        """
        Partner için ekstre satırlarını getir
        """
        domain = self._get_move_line_domain(partner, self.date_from, self.date_to)

        move_lines = self.env['account.move.line'].search(
            domain,
            order='date asc, move_name asc, id asc'
        )

        return move_lines

    def _get_invoice_lines(self, move):
        """
        Fatura satırlarını getir (ürün/hizmet satırları)
        """
        invoice_lines = []
        # Sadece ürün/hizmet satırları (product_id olan veya display_type olmayan satırlar)
        for line in move.invoice_line_ids:
            if line.display_type in ('line_section', 'line_note'):
                continue
            invoice_lines.append({
                'product_code': line.product_id.default_code or '',
                'product_name': line.product_id.name or line.name or '',
                'description': line.name or '',
                'quantity': line.quantity,
                'uom': line.product_uom_id.name or '',
                'unit_price': line.price_unit,
                'discount': line.discount,
                'tax_names': ', '.join(line.tax_ids.mapped('name')) if line.tax_ids else '',
                'subtotal': line.price_subtotal,
                'total': line.price_total,
            })
        return invoice_lines

    def _get_open_orders(self, partner):
        """
        Partner için sevk bekleyen ve rezerveli (faturasız) sipariş satırlarını döndürür.
        - Sadece onaylanmış siparişler (state: sale/done)
        - Sadece stokta rezerve edilmiş miktarlar
        - Faturalanmış miktarlar düşülür
        - Düz liste döner (sipariş no gruplaması yok)
        Sale modülü kurulu değilse boş liste döner.
        """
        if 'sale.order' not in self.env:
            return []

        domain = [
            ('partner_id', 'child_of', partner.id),
            ('state', 'in', ('sale', 'done')),
            ('company_id', '=', self.company_id.id),
        ]
        orders = self.env['sale.order'].search(domain, order='date_order asc')

        items = []
        for order in orders:
            for line in order.order_line:
                if line.display_type in ('line_section', 'line_note'):
                    continue

                # Faturalanmamış miktar
                not_invoiced_qty = line.product_uom_qty - (line.qty_invoiced or 0.0)
                if not_invoiced_qty <= 0:
                    continue

                # Stokta rezerve edilmiş miktar
                reserved_qty = 0.0
                if 'stock.move' in self.env and hasattr(line, 'move_ids'):
                    for move in line.move_ids:
                        if move.state not in ('cancel', 'done'):
                            try:
                                reserved_qty += move.reserved_availability
                            except Exception:
                                pass

                if reserved_qty <= 0:
                    continue

                # Efektif rezerve = min(rezerve, faturalanmamış)
                effective_qty = min(reserved_qty, not_invoiced_qty)
                if effective_qty <= 0:
                    continue

                discount = line.discount or 0.0
                price_factor = line.price_unit * (1 - discount / 100)
                reserved_amount = effective_qty * price_factor

                items.append({
                    'product_code': line.product_id.default_code if line.product_id else '',
                    'product_name': line.product_id.name if line.product_id else (line.name or ''),
                    'uom': line.product_uom.name if line.product_uom else '',
                    'qty_reserved': effective_qty,
                    'unit_price': line.price_unit,
                    'discount': discount,
                    'reserved_amount': reserved_amount,
                })

        return items

    def _prepare_statement_data(self, partner):
        """
        Partner için ekstre verilerini hazırla
        """
        opening_balance = self._compute_opening_balance(partner)
        move_lines = self._get_statement_lines(partner)

        lines = []
        running_balance = opening_balance
        total_debit = 0.0
        total_credit = 0.0

        for ml in move_lines:
            running_balance += ml.balance
            total_debit += ml.debit
            total_credit += ml.credit

            # Reference alanını belirle: ödemeler için memo/narration, diğerleri için standart ref
            move_type = ml.move_id.move_type
            if move_type in ('entry',):
                # Payment veya journal entry için memo/narration kullan
                ref_value = self._get_payment_memo(ml.move_id)
            else:
                # Faturalar için standart ref
                ref_value = ml.ref or ml.move_id.ref or ''

            line_data = {
                'date': ml.date,
                'move_name': ml.move_id.name or '',
                'journal_name': ml.move_id.journal_id.name or '',
                'ref': ref_value,
                'name': ml.name or '',
                'date_maturity': ml.date_maturity,
                'debit': ml.debit,
                'credit': ml.credit,
                'balance': ml.balance,
                'running_balance': running_balance,
                'currency_id': ml.currency_id.id if ml.currency_id != ml.company_currency_id else False,
                'amount_currency': ml.amount_currency if ml.currency_id != ml.company_currency_id else 0.0,
                'move_line_id': ml.id,
                'move_id': ml.move_id.id,
                'move_type': ml.move_id.move_type,
                'invoice_lines': [],
            }

            # Fatura satırlarını ekle (eğer seçenek aktifse ve fatura ise)
            if self.show_invoice_lines and ml.move_id.move_type in ('out_invoice', 'out_refund', 'in_invoice', 'in_refund'):
                line_data['invoice_lines'] = self._get_invoice_lines(ml.move_id)

            lines.append(line_data)

        # Açık siparişleri yalnızca ilgili şablonda yükle
        open_orders = []
        if self.report_template == 'open_orders':
            open_orders = self._get_open_orders(partner)

        return {
            'partner': partner,
            'opening_balance': opening_balance,
            'lines': lines,
            'total_debit': total_debit,
            'total_credit': total_credit,
            'closing_balance': running_balance,
            'period_net': total_debit - total_credit,
            'open_orders': open_orders,
        }

    def _prepare_all_partners_data(self):
        """
        Tüm partnerlar için veri hazırla
        """
        data = []
        for partner in self.partner_ids:
            partner_data = self._prepare_statement_data(partner)
            data.append(partner_data)
        return data

    def _compute_aging_summary(self, partner):
        """
        Vade analizi özeti hesapla (0-30, 31-60, 61-90, 90+ gün)
        """
        today = date.today()

        domain = [
            ('company_id', '=', self.company_id.id),
            ('partner_id', '=', partner.id),
            ('account_id.account_type', 'in', self._get_account_types()),
            ('amount_residual', '!=', 0),
            ('parent_state', '=', 'posted'),
        ]

        move_lines = self.env['account.move.line'].search(domain)

        aging = {
            'current': 0.0,      # 0-30 gün
            'days_30_60': 0.0,   # 31-60 gün
            'days_60_90': 0.0,   # 61-90 gün
            'over_90': 0.0,      # 90+ gün
            'total': 0.0,
        }

        for ml in move_lines:
            due_date = ml.date_maturity or ml.date
            days_overdue = (today - due_date).days
            amount = ml.amount_residual

            if days_overdue <= 30:
                aging['current'] += amount
            elif days_overdue <= 60:
                aging['days_30_60'] += amount
            elif days_overdue <= 90:
                aging['days_60_90'] += amount
            else:
                aging['over_90'] += amount

            aging['total'] += amount

        return aging

    def action_preview(self):
        """
        Önizleme - Satırları wizard'a yükle
        """
        self.ensure_one()

        # Mevcut satırları temizle
        self.line_ids.unlink()

        lines_to_create = []

        for partner in self.partner_ids:
            partner_data = self._prepare_statement_data(partner)

            # Açılış bakiyesi satırı
            if self.include_initial_balance and partner_data['opening_balance'] != 0:
                lines_to_create.append({
                    'wizard_id': self.id,
                    'partner_id': partner.id,
                    'date': self.date_from,
                    'move_name': '',
                    'ref': '',
                    'name': _('Açılış Bakiyesi'),
                    'date_maturity': False,
                    'debit': partner_data['opening_balance'] if partner_data['opening_balance'] > 0 else 0,
                    'credit': -partner_data['opening_balance'] if partner_data['opening_balance'] < 0 else 0,
                    'running_balance': partner_data['opening_balance'],
                    'is_opening': True,
                })

            # Hareket satırları
            for line in partner_data['lines']:
                lines_to_create.append({
                    'wizard_id': self.id,
                    'partner_id': partner.id,
                    'date': line['date'],
                    'move_name': line['move_name'],
                    'ref': line['ref'],
                    'name': line['name'],
                    'date_maturity': line['date_maturity'],
                    'debit': line['debit'],
                    'credit': line['credit'],
                    'running_balance': line['running_balance'],
                    'currency_id': line['currency_id'],
                    'amount_currency': line['amount_currency'],
                    'move_line_id': line['move_line_id'],
                    'is_opening': False,
                })

        if lines_to_create:
            self.env['coflow.customer.statement.line'].create(lines_to_create)

        # Aynı wizard'ı yeniden aç (önizleme görünsün)
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'coflow.customer.statement.wizard',
            'res_id': self.id,
            'view_mode': 'form',
            'target': 'new',
            'context': self.env.context,
        }

    def action_print_pdf(self):
        """
        PDF raporu oluştur
        """
        self.ensure_one()

        if not self.partner_ids:
            raise UserError(_('Lütfen en az bir müşteri seçin.'))

        data = {
            'wizard_id': self.id,
            'company_id': self.company_id.id,
            'partner_ids': self.partner_ids.ids,
            'date_from': self.date_from,
            'date_to': self.date_to,
            'move_state_filter': self.move_state_filter,
            'include_payments': self.include_payments,
            'payment_state_filter': self.payment_state_filter,
            'only_unreconciled': self.only_unreconciled,
            'show_foreign_currency': self.show_foreign_currency,
            'include_initial_balance': self.include_initial_balance,
            'group_by_partner': self.group_by_partner,
            'show_invoice_lines': self.show_invoice_lines,
            'report_template': self.report_template,
        }

        partner_lang = self._get_partner_lang(self.partner_id)
        return self.env.ref(
            'coflow_customer_statement.action_report_customer_statement'
        ).with_context(lang=partner_lang).report_action(
            self.with_context(lang=partner_lang),
            data=data,
        )

    def action_export_xlsx(self):
        """
        XLSX veya CSV export
        """
        self.ensure_one()

        if not self.partner_ids:
            raise UserError(_('Lütfen en az bir müşteri seçin.'))

        try:
            import xlsxwriter
            return self._export_xlsx()
        except ImportError:
            # xlsxwriter yoksa CSV fallback
            return self._export_csv()

    def _export_xlsx(self):
        """
        XLSX formatında export
        """
        import xlsxwriter

        output = io.BytesIO()
        workbook = xlsxwriter.Workbook(output, {'in_memory': True})

        # Formatlar
        header_format = workbook.add_format({
            'bold': True,
            'bg_color': '#4472C4',
            'font_color': 'white',
            'border': 1,
            'align': 'center',
        })
        date_format = workbook.add_format({'num_format': 'dd.mm.yyyy', 'border': 1})
        money_format = workbook.add_format({'num_format': '#,##0.00', 'border': 1})
        text_format = workbook.add_format({'border': 1})
        total_format = workbook.add_format({
            'bold': True,
            'bg_color': '#D9E1F2',
            'border': 1,
            'num_format': '#,##0.00',
        })

        for partner in self.partner_ids:
            partner_lang = self._get_partner_lang(partner)
            partner_data = self.with_context(lang=partner_lang)._prepare_statement_data(
                partner.with_context(lang=partner_lang)
            )

            # Sheet adı (max 31 karakter)
            sheet_name = partner.name[:31] if partner.name else f'Partner_{partner.id}'
            worksheet = workbook.add_worksheet(sheet_name)

            # Kolon genişlikleri
            worksheet.set_column('A:A', 12)  # Tarih
            worksheet.set_column('B:B', 18)  # Belge No
            worksheet.set_column('C:C', 15)  # Referans
            worksheet.set_column('D:D', 40)  # Açıklama
            worksheet.set_column('E:E', 12)  # Vade
            worksheet.set_column('F:F', 15)  # Borç
            worksheet.set_column('G:G', 15)  # Alacak
            worksheet.set_column('H:H', 18)  # Bakiye

            # Başlık bilgileri
            worksheet.write(0, 0, _('Customer Statement: %s') % partner.name, header_format)
            worksheet.merge_range(0, 0, 0, 7, _('Customer Statement: %s') % partner.name, header_format)
            worksheet.write(1, 0, _('Period: %s - %s') % (self.date_from, self.date_to))
            worksheet.write(2, 0, _('Company: %s') % self.company_id.name)

            # Tablo başlıkları
            row = 4
            headers = [
                _('Date'),
                _('Document No'),
                _('Reference'),
                _('Description'),
                _('Due Date'),
                _('Debit'),
                _('Credit'),
                _('Balance'),
            ]
            for col, header in enumerate(headers):
                worksheet.write(row, col, header, header_format)

            row += 1

            # Açılış bakiyesi
            if self.include_initial_balance and partner_data['opening_balance'] != 0:
                worksheet.write(row, 0, self.date_from, date_format)
                worksheet.write(row, 1, '', text_format)
                worksheet.write(row, 2, '', text_format)
                worksheet.write(row, 3, _('Opening Balance'), text_format)
                worksheet.write(row, 4, '', text_format)
                worksheet.write(row, 5, partner_data['opening_balance'] if partner_data['opening_balance'] > 0 else 0, money_format)
                worksheet.write(row, 6, -partner_data['opening_balance'] if partner_data['opening_balance'] < 0 else 0, money_format)
                worksheet.write(row, 7, partner_data['opening_balance'], money_format)
                row += 1

            # Hareket satırları
            for line in partner_data['lines']:
                worksheet.write(row, 0, line['date'], date_format)
                worksheet.write(row, 1, line['move_name'], text_format)
                worksheet.write(row, 2, line['ref'], text_format)
                worksheet.write(row, 3, line['name'], text_format)
                worksheet.write(row, 4, line['date_maturity'] or '', date_format if line['date_maturity'] else text_format)
                worksheet.write(row, 5, line['debit'], money_format)
                worksheet.write(row, 6, line['credit'], money_format)
                worksheet.write(row, 7, line['running_balance'], money_format)
                row += 1

            # Toplamlar
            row += 1
            worksheet.write(row, 4, _('TOTAL:'), total_format)
            worksheet.write(row, 5, partner_data['total_debit'], total_format)
            worksheet.write(row, 6, partner_data['total_credit'], total_format)
            worksheet.write(row, 7, partner_data['closing_balance'], total_format)

        workbook.close()
        output.seek(0)

        # Dosya adı
        if len(self.partner_ids) == 1:
            filename = self.with_context(
                lang=self._get_partner_lang(self.partner_ids[0])
            )._get_statement_filename('xlsx', self.partner_ids[0])
        else:
            filename = self._get_statement_filename('xlsx')

        # Attachment oluştur ve indir
        attachment = self.env['ir.attachment'].create({
            'name': filename,
            'type': 'binary',
            'datas': base64.b64encode(output.read()),
            'res_model': self._name,
            'res_id': self.id,
            'mimetype': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        })

        return {
            'type': 'ir.actions.act_url',
            'url': f'/web/content/{attachment.id}?download=true',
            'target': 'self',
        }

    def _export_csv(self):
        """
        CSV fallback export (xlsxwriter yoksa)
        """
        import csv

        output = io.StringIO()
        writer = csv.writer(output, delimiter=';', quoting=csv.QUOTE_MINIMAL)

        # BOM for Excel UTF-8
        output.write('\ufeff')

        for partner in self.partner_ids:
            partner_lang = self._get_partner_lang(partner)
            partner_data = self.with_context(lang=partner_lang)._prepare_statement_data(
                partner.with_context(lang=partner_lang)
            )

            # Başlık
            writer.writerow([_('Customer Statement: %s') % partner.name])
            writer.writerow([_('Period: %s - %s') % (self.date_from, self.date_to)])
            writer.writerow([_('Company: %s') % self.company_id.name])
            writer.writerow([])

            # Tablo başlıkları
            writer.writerow([
                _('Date'),
                _('Document No'),
                _('Reference'),
                _('Description'),
                _('Due Date'),
                _('Debit'),
                _('Credit'),
                _('Balance'),
            ])

            # Açılış bakiyesi
            if self.include_initial_balance and partner_data['opening_balance'] != 0:
                writer.writerow([
                    str(self.date_from),
                    '',
                    '',
                    _('Opening Balance'),
                    '',
                    partner_data['opening_balance'] if partner_data['opening_balance'] > 0 else 0,
                    -partner_data['opening_balance'] if partner_data['opening_balance'] < 0 else 0,
                    partner_data['opening_balance'],
                ])

            # Satırlar
            for line in partner_data['lines']:
                writer.writerow([
                    str(line['date']),
                    line['move_name'],
                    line['ref'],
                    line['name'],
                    str(line['date_maturity']) if line['date_maturity'] else '',
                    line['debit'],
                    line['credit'],
                    line['running_balance'],
                ])

            # Toplamlar
            writer.writerow([])
            writer.writerow(['', '', '', '', _('TOTAL:'), partner_data['total_debit'], partner_data['total_credit'], partner_data['closing_balance']])
            writer.writerow([])
            writer.writerow([])

        # Dosya adı
        if len(self.partner_ids) == 1:
            filename = self.with_context(
                lang=self._get_partner_lang(self.partner_ids[0])
            )._get_statement_filename('csv', self.partner_ids[0])
        else:
            filename = self._get_statement_filename('csv')

        # Attachment oluştur
        attachment = self.env['ir.attachment'].create({
            'name': filename,
            'type': 'binary',
            'datas': base64.b64encode(output.getvalue().encode('utf-8')),
            'res_model': self._name,
            'res_id': self.id,
            'mimetype': 'text/csv',
        })

        return {
            'type': 'ir.actions.act_url',
            'url': f'/web/content/{attachment.id}?download=true',
            'target': 'self',
        }

    def action_send_email(self):
        """
        E-posta ile gönder
        """
        self.ensure_one()

        if not self.partner_ids:
            raise UserError(_('Lütfen en az bir müşteri seçin.'))

        template = self.env.ref(
            'coflow_customer_statement.email_template_customer_statement',
            raise_if_not_found=False,
        )
        if not template:
            raise UserError(_('Email template not found.'))

        for partner in self.partner_ids:
            if not partner.email:
                continue

            partner_lang = self._get_partner_lang(partner)

            # Her partner için ayrı PDF oluştur
            single_wizard = self.with_context(lang=partner_lang).copy({
                'partner_ids': [(6, 0, [partner.id])],
            })

            # PDF oluştur
            pdf_content, _unused = self.env['ir.actions.report'].with_context(
                lang=partner_lang
            )._render_qweb_pdf(
                'coflow_customer_statement.action_report_customer_statement',
                single_wizard.with_context(lang=partner_lang).ids,
                data={'wizard_id': single_wizard.id}
            )

            # Attachment oluştur
            filename = self.with_context(lang=partner_lang)._get_statement_filename('pdf', partner)
            attachment = self.env['ir.attachment'].create({
                'name': filename,
                'type': 'binary',
                'datas': base64.b64encode(pdf_content),
                'res_model': 'res.partner',
                'res_id': partner.id,
                'mimetype': 'application/pdf',
            })

            template.with_context(lang=partner_lang).send_mail(
                single_wizard.id,
                email_values={
                    'subject': self.with_context(lang=partner_lang)._get_email_subject(partner),
                    'body_html': self.with_context(lang=partner_lang)._get_email_body(partner),
                    'email_to': partner.email,
                    'email_from': self.env.company.email or self.env.user.email,
                    'attachment_ids': [(4, attachment.id)],
                },
                force_send=True,
            )

        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Başarılı'),
                'message': _('E-postalar gönderildi.'),
                'type': 'success',
                'sticky': False,
            }
        }


class CustomerStatementLine(models.TransientModel):
    _name = 'coflow.customer.statement.line'
    _description = 'Müşteri Ekstresi Satırı'
    _order = 'partner_id, date, id'

    wizard_id = fields.Many2one(
        'coflow.customer.statement.wizard',
        string='Wizard',
        ondelete='cascade',
    )
    partner_id = fields.Many2one(
        'res.partner',
        string='Müşteri',
    )
    date = fields.Date(string='Tarih')
    move_name = fields.Char(string='Belge No')
    ref = fields.Char(string='Referans')
    name = fields.Char(string='Açıklama')
    date_maturity = fields.Date(string='Vade Tarihi')
    debit = fields.Float(string='Borç', digits='Account')
    credit = fields.Float(string='Alacak', digits='Account')
    running_balance = fields.Float(string='Bakiye', digits='Account')
    currency_id = fields.Many2one('res.currency', string='Döviz')
    amount_currency = fields.Float(string='Döviz Tutarı', digits='Account')
    move_line_id = fields.Many2one('account.move.line', string='Muhasebe Satırı')
    is_opening = fields.Boolean(string='Açılış Satırı', default=False)

    def action_open_move(self):
        """
        İlgili muhasebe fişini aç
        """
        self.ensure_one()
        if self.move_line_id:
            return {
                'type': 'ir.actions.act_window',
                'res_model': 'account.move',
                'res_id': self.move_line_id.move_id.id,
                'view_mode': 'form',
                'target': 'current',
            }
        return False
