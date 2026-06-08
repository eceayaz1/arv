# Email Template Documentation

## Customer Statement Email Template

This folder contains the email template configuration for sending customer statements.

### Template: `mail_template_customer_statement.xml`

**ID:** `email_template_customer_statement`

**Model:** `res.partner`

#### Features

1. **Bilingual Support**
   - Turkish (tr_TR)
   - English (en_GB and others)
   - Automatically detects partner's language preference

2. **Professional Design**
   - Modern gradient header
   - Responsive HTML layout
   - Branded company information
   - Clear statement details section

3. **Dynamic Content**
   - Customer name and details
   - VAT number (if available)
   - Company information
   - Report generation date
   - Contact information (phone, email, website, address)

4. **Email Content Includes:**
   - Personalized greeting
   - Statement description
   - Statement details box with:
     - Customer name
     - VAT number
     - Company name
     - Report date
   - Important note section
   - Company contact footer

#### Usage

The template is automatically loaded when the module is installed or updated.

**To send customer statement via email:**

1. Go to Accounting → Reporting → Customer Statement
2. Select customer(s)
3. Choose date range and filters
4. Click "Send Email" button
5. The statement PDF will be automatically attached

#### Customization

To customize the email template:

1. Go to Settings → Technical → Email → Templates
2. Search for "Customer Statement" or "Müşteri Ekstresi"
3. Edit the template as needed

**Note:** The template uses `noupdate="1"`, so updates to the XML file won't override manual customizations unless you:
- Delete the template and update the module
- Or manually reset the template via database

#### Email Variables Available

- `{{ object.name }}` - Partner/Customer name
- `{{ object.email }}` - Partner email
- `{{ object.vat }}` - VAT number
- `{{ object.lang }}` - Partner language
- `{{ user.company_id.name }}` - Company name
- `{{ user.company_id.email }}` - Company email
- `{{ user.company_id.phone }}` - Company phone
- `{{ user.company_id.website }}` - Company website
- `{{ user.company_id.street }}` - Company address

#### Language Detection

The template automatically switches content based on the partner's language setting:
- If `object.lang == 'tr_TR'` → Turkish content
- Otherwise → English content

This ensures each customer receives the email in their preferred language.
