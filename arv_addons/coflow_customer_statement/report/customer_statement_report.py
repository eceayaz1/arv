# -*- coding: utf-8 -*-
from odoo import api, models


class CustomerStatementReport(models.AbstractModel):
    _name = 'report.coflow_customer_statement.report_customer_statement'
    _description = 'Müşteri Ekstresi Rapor'

    _TRANSLATED_LABELS = {
        'tr_TR': {
            'customer_statement': 'Müşteri Ekstresi',
            'open_orders_template': 'Açık Sipariş + Faturalar Şablonu',
            'customer': 'Müşteri:',
            'vat': 'Vergi No:',
            'address': 'Adres:',
            'period': 'Dönem:',
            'company': 'Şirket:',
            'report_date': 'Rapor Tarihi:',
            'posted_moves': 'Sadece Onaylı Hareketler',
            'draft_posted_moves': 'Taslak + Onaylı Hareketler',
            'all_moves': 'Tüm Hareketler',
            'payments_included': 'Ödemeler Dahil',
            'open_items_only': 'Sadece Açık Kalemler',
            'opening_balance_included': 'Açılış Bakiyesi Dahil',
            'invoice_details': 'Fatura Detayları',
            'date': 'Tarih',
            'document_no': 'Belge No',
            'reference': 'Referans',
            'description': 'Açıklama',
            'due': 'Vade',
            'debit': 'Borç',
            'credit': 'Alacak',
            'balance': 'Bakiye',
            'opening_balance': 'Açılış Bakiyesi',
            'product_code': 'Ürün Kodu',
            'product_service': 'Ürün / Hizmet',
            'quantity': 'Miktar',
            'unit': 'Birim',
            'unit_price': 'Birim Fiyat',
            'discount': 'İskonto%',
            'tax': 'Vergi',
            'total': 'Toplam',
            'period_total': 'DÖNEM TOPLAMI:',
            'closing_balance': 'KAPANIŞ BAKİYESİ:',
            'overdue_analysis': 'VADESİ GEÇMİŞ ANALİZİ (Açık Kalemler)',
            'period_short': 'Dönem',
            'amount': 'Tutar',
            'total_upper': 'TOPLAM',
            'days_0_30': '0-30 Gün',
            'days_31_60': '31-60 Gün',
            'days_61_90': '61-90 Gün',
            'days_90_plus': '90+ Gün',
            'account_moves': 'HESAP HAREKETLERİ',
            'journal_name': 'Yevmiye Adı',
            'pending_reservations': 'SEVK BEKLEYEN REZERVASYONLAR',
            'reservation_hint': 'Onaylı · Stokta Rezerveli · Faturalanmamış',
            'no_reservations': 'Sevk bekleyen rezervasyon bulunmamaktadır.',
            'product_name': 'Ürün Adı',
            'reserved_qty': 'Rezerve Miktarı',
            'reserved_amount': 'Rezerve Tutar',
            'total_reserved_amount': 'TOPLAM REZERVE TUTAR:',
            'closing_balance_invoices': 'Kapanış Bakiyesi (Faturalar):',
            'reserved_shipment_amount': 'Rezerve Sevkiyat Tutarı:',
            'total_exposure': 'TOPLAM BORÇ:',
            'footer_generated': 'Bu ekstre %s tarafından %s tarihinde oluşturulmuştur.',
            'footer_contact': 'Herhangi bir sorunuz için lütfen bizimle iletişime geçin.',
        },
        'en_US': {
            'customer_statement': 'Customer Statement',
            'open_orders_template': 'Open Orders + Invoices Template',
            'customer': 'Customer:',
            'vat': 'VAT Number:',
            'address': 'Address:',
            'period': 'Period:',
            'company': 'Company:',
            'report_date': 'Report Date:',
            'posted_moves': 'Posted Movements Only',
            'draft_posted_moves': 'Draft + Posted Movements',
            'all_moves': 'All Movements',
            'payments_included': 'Payments Included',
            'open_items_only': 'Open Items Only',
            'opening_balance_included': 'Opening Balance Included',
            'invoice_details': 'Invoice Details',
            'date': 'Date',
            'document_no': 'Document No',
            'reference': 'Reference',
            'description': 'Description',
            'due': 'Due',
            'debit': 'Debit',
            'credit': 'Credit',
            'balance': 'Balance',
            'opening_balance': 'Opening Balance',
            'product_code': 'Product Code',
            'product_service': 'Product / Service',
            'quantity': 'Quantity',
            'unit': 'Unit',
            'unit_price': 'Unit Price',
            'discount': 'Discount%',
            'tax': 'Tax',
            'total': 'Total',
            'period_total': 'PERIOD TOTAL:',
            'closing_balance': 'CLOSING BALANCE:',
            'overdue_analysis': 'OVERDUE ANALYSIS (Open Items)',
            'period_short': 'Period',
            'amount': 'Amount',
            'total_upper': 'TOTAL',
            'days_0_30': '0-30 Days',
            'days_31_60': '31-60 Days',
            'days_61_90': '61-90 Days',
            'days_90_plus': 'Over 90 Days',
            'account_moves': 'ACCOUNT MOVEMENTS',
            'journal_name': 'Journal Name',
            'pending_reservations': 'PENDING DELIVERY RESERVATIONS',
            'reservation_hint': 'Confirmed · Reserved in Stock · Not Invoiced',
            'no_reservations': 'There are no pending delivery reservations.',
            'product_name': 'Product Name',
            'reserved_qty': 'Reserved Quantity',
            'reserved_amount': 'Reserved Amount',
            'total_reserved_amount': 'TOTAL RESERVED AMOUNT:',
            'closing_balance_invoices': 'Closing Balance (Invoices):',
            'reserved_shipment_amount': 'Reserved Shipment Amount:',
            'total_exposure': 'TOTAL EXPOSURE:',
            'footer_generated': 'This statement was generated by %s on %s.',
            'footer_contact': 'Please contact us if you have any questions.',
        },
        'nl_NL': {
            'customer_statement': 'Klantafschrift',
            'open_orders_template': 'Open orders + facturen sjabloon',
            'customer': 'Klant:',
            'vat': 'Btw-nummer:',
            'address': 'Adres:',
            'period': 'Periode:',
            'company': 'Bedrijf:',
            'report_date': 'Rapportdatum:',
            'posted_moves': 'Alleen geboekte boekingen',
            'draft_posted_moves': 'Concept + geboekte boekingen',
            'all_moves': 'Alle boekingen',
            'payments_included': 'Betalingen inbegrepen',
            'open_items_only': 'Alleen open posten',
            'opening_balance_included': 'Openingssaldo inbegrepen',
            'invoice_details': 'Factuurdetails',
            'date': 'Datum',
            'document_no': 'Documentnr.',
            'reference': 'Referentie',
            'description': 'Omschrijving',
            'due': 'Vervaldatum',
            'debit': 'Debet',
            'credit': 'Credit',
            'balance': 'Saldo',
            'opening_balance': 'Openingssaldo',
            'product_code': 'Productcode',
            'product_service': 'Product / Dienst',
            'quantity': 'Hoeveelheid',
            'unit': 'Eenheid',
            'unit_price': 'Stukprijs',
            'discount': 'Korting%',
            'tax': 'Belasting',
            'total': 'Totaal',
            'period_total': 'PERIODETOTAAL:',
            'closing_balance': 'EINDSALDO:',
            'overdue_analysis': 'VERVALLEN ANALYSE (Open posten)',
            'period_short': 'Periode',
            'amount': 'Bedrag',
            'total_upper': 'TOTAAL',
            'days_0_30': '0-30 dagen',
            'days_31_60': '31-60 dagen',
            'days_61_90': '61-90 dagen',
            'days_90_plus': 'Meer dan 90 dagen',
            'account_moves': 'REKENINGMUTATIES',
            'journal_name': 'Dagboeknaam',
            'pending_reservations': 'WACHTENDE LEVERINGSRESERVERINGEN',
            'reservation_hint': 'Bevestigd · In voorraad gereserveerd · Niet gefactureerd',
            'no_reservations': 'Er zijn geen wachtende leveringsreserveringen.',
            'product_name': 'Productnaam',
            'reserved_qty': 'Gereserveerde hoeveelheid',
            'reserved_amount': 'Gereserveerd bedrag',
            'total_reserved_amount': 'TOTAAL GERESERVEERD BEDRAG:',
            'closing_balance_invoices': 'Eindsaldo (facturen):',
            'reserved_shipment_amount': 'Gereserveerd verzendbedrag:',
            'total_exposure': 'TOTALE BLOOTSTELLING:',
            'footer_generated': 'Dit afschrift is gegenereerd door %s op %s.',
            'footer_contact': 'Neem contact met ons op als u vragen heeft.',
        },
    }

    @api.model
    def _get_report_labels(self, lang):
        normalized_lang = (lang or 'en_US').split('.')[0]
        if normalized_lang.startswith('en'):
            normalized_lang = 'en_US'
        elif normalized_lang.startswith('nl'):
            normalized_lang = 'nl_NL'
        elif normalized_lang.startswith('tr'):
            normalized_lang = 'tr_TR'
        return dict(self._TRANSLATED_LABELS.get(normalized_lang, self._TRANSLATED_LABELS['en_US']))

    @api.model
    def _get_report_values(self, docids, data=None):
        """
        QWeb raporu için veri hazırla
        """
        if data and data.get('wizard_id'):
            wizard = self.env['coflow.customer.statement.wizard'].browse(data['wizard_id'])
        else:
            wizard = self.env['coflow.customer.statement.wizard'].browse(docids)

        if not wizard.exists():
            return {}

        partners_data = []

        for partner in wizard.partner_ids:
            partner_lang = wizard._get_partner_lang(partner)
            partner_in_lang = partner.with_context(lang=partner_lang)
            wizard_in_lang = wizard.with_context(lang=partner_lang)
            partner_statement = wizard_in_lang._prepare_statement_data(partner_in_lang)
            aging = wizard_in_lang._compute_aging_summary(partner_in_lang)
            labels = self._get_report_labels(partner_lang)

            partners_data.append({
                'partner': partner_in_lang,
                'statement': partner_statement,
                'aging': aging,
                'lang': partner_lang,
                'labels': labels,
            })

        return {
            'doc_ids': docids,
            'doc_model': 'coflow.customer.statement.wizard',
            'docs': wizard,
            'data': data,
            'partners_data': partners_data,
            'company': wizard.company_id,
            'date_from': wizard.date_from,
            'date_to': wizard.date_to,
            'move_state_filter': wizard.move_state_filter,
            'include_payments': wizard.include_payments,
            'payment_state_filter': wizard.payment_state_filter,
            'only_unreconciled': wizard.only_unreconciled,
            'show_foreign_currency': wizard.show_foreign_currency,
            'include_initial_balance': wizard.include_initial_balance,
            'show_invoice_lines': wizard.show_invoice_lines,
            'report_template': wizard.report_template,
        }
