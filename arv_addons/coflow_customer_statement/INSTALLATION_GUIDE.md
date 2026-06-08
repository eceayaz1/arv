# Customer Statement Module - Installation & Setup Guide

## Installation Steps

### 1. Module Installation

1. **Copy the module** to your Odoo addons directory:
   ```
   /odoo/18/server/petcareapp/coflow_customer_statement
   ```

2. **Restart Odoo server**:
   ```bash
   sudo systemctl restart odoo
   # or
   python odoo-bin -c odoo.conf
   ```

3. **Update Apps List**:
   - Go to Apps
   - Click "Update Apps List"
   - Search for "Customer Statement" or "Müşteri Ekstresi"
   - Click "Install"

### 2. Email Template Setup

The email template is automatically installed with the module. To verify:

1. Go to **Settings → Technical → Email → Templates**
2. Search for "Customer Statement" or "Müşteri Ekstresi"
3. You should see the template with ID: `email_template_customer_statement`

### 3. Language Configuration

#### Enable English (UK)

1. Go to **Settings → Translations → Languages**
2. Click "Add Language"
3. Select "English (United Kingdom)" - `en_GB`
4. Click "Add"

#### Load Translations

1. Go to **Settings → Translations → Load a Translation**
2. Select "English (United Kingdom)"
3. Click "Load"

The module will automatically load both Turkish and English (UK) translations.

### 4. User Configuration

To use the module in English:

1. Click on your **username** (top right)
2. Click **"My Profile"** or **"Preferences"**
3. Change **Language** to "English (United Kingdom)"
4. Save

### 5. Outgoing Email Server Configuration

For the "Send Email" feature to work, configure your outgoing email server:

1. Go to **Settings → Technical → Outgoing Mail Servers**
2. Create or configure a mail server:
   - **Description**: Your SMTP Server Name
   - **SMTP Server**: smtp.gmail.com (or your provider)
   - **SMTP Port**: 587 (TLS) or 465 (SSL)
   - **Connection Security**: TLS (STARTTLS) or SSL/TLS
   - **Username**: your-email@domain.com
   - **Password**: your-password or app-password

3. Click "Test Connection" to verify

## Module Features

### 1. Customer Statement Wizard

Access: **Accounting → Reporting → Customer Statement**

Features:
- Select multiple customers
- Date range selection
- Filter by movement status (Posted/Draft/All)
- Include/exclude payments
- Show/hide foreign currency
- Include opening balance
- Group by partner
- Show invoice line details

### 2. Actions Available

1. **Preview** - View statement in wizard
2. **PDF** - Generate PDF report
3. **Excel/CSV** - Export to spreadsheet
4. **Send Email** - Send via email with PDF attachment

### 3. Partner Smart Button

On any customer/partner form:
- Look for "Customer Statement" button
- Click to generate statement directly

## Email Template Features

### Bilingual Support

The email automatically switches between Turkish and English based on the customer's language preference:

**Turkish Version:**
- Subject: "Müşteri Ekstreniz - [Customer Name]"
- Turkish email content

**English Version:**
- Subject: "Your Customer Statement - [Customer Name]"
- English email content

### Email Content Includes:

1. **Header Section**
   - Professional gradient header
   - "Customer Statement" / "Müşteri Ekstresi" title

2. **Main Content**
   - Personalized greeting
   - Statement description
   - Statement details box with:
     - Customer name
     - VAT number (if available)
     - Company name
     - Report date and time

3. **Important Note Section**
   - Highlighted reminder to review statement

4. **Footer**
   - Company contact information:
     - Phone
     - Email
     - Website
     - Physical address
   - Auto-generated disclaimer

### PDF Attachment

- Automatically generated and attached
- Filename format: `Musteri_Ekstresi_[CustomerName]_[DateFrom]_[DateTo].pdf`
- Contains complete statement details

## Security & Permissions

The module includes two security groups:

1. **Customer Statement User** (Basic access)
   - Can view and generate statements
   - Can send emails

2. **Customer Statement Manager** (Full access)
   - All user permissions
   - Can configure settings
   - Can manage templates

To assign permissions:
1. Go to **Settings → Users & Companies → Users**
2. Select a user
3. Go to **"Access Rights"** tab
4. Look for "Customer Statement" groups
5. Assign appropriate group

## Troubleshooting

### Email Not Sending

1. **Check outgoing mail server** configuration
2. **Verify customer email** address is set
3. **Check email template** exists (Settings → Technical → Email → Templates)
4. **Check logs** for error messages

### Template Not Found

If you see "Email template not found" error:

1. Go to **Settings → Technical → Email → Templates**
2. Search for template ID: `email_template_customer_statement`
3. If not found, update the module:
   - Apps → Customer Statement → Upgrade

### Wrong Language in Email

1. Check **customer's language** setting:
   - Open customer record
   - Check "Lang" field
   - Set to "Turkish" (tr_TR) or "English (United Kingdom)" (en_GB)

2. **Reload translations** if needed:
   - Settings → Translations → Load a Translation

## Customization

### Customize Email Template

1. Go to **Settings → Technical → Email → Templates**
2. Search for "Customer Statement"
3. Click on the template
4. Edit as needed:
   - Subject
   - Body HTML
   - Email From/To
5. Save

**Note:** Manual changes will be preserved during module updates due to `noupdate="1"` flag.

### Add Custom Fields to Email

You can add any field from `res.partner` model:

```html
{{ object.field_name }}
```

Examples:
- `{{ object.phone }}` - Customer phone
- `{{ object.mobile }}` - Customer mobile
- `{{ object.ref }}` - Customer reference

## Support

For issues or questions:
- Module Author: Coflow Teknoloji, Ali Zeynel AĞCA
- Website: https://coflow.com.tr

---

**Version:** 18.0.1.0.0
**License:** LGPL-3
**Last Updated:** 2026-01-10
