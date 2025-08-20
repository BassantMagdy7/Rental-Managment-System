Apartment Rental Management (Odoo Custom Module)
This custom Odoo module is designed to manage apartment rentals. It provides models, invoicing automation, reports, dashboards, and website integration to simplify apartment rental operations.
Features
1. Apartment Management

Create and manage apartments with the following fields:

Name

Type (linked to another module/model)

Number (auto-generated sequence)

Rent Amount

Rent Per: (Day / Month / Year)

Invoice Generation Button:

Opens a popup to specify:

Rent Duration (Day / Month / Year)

Payment Type:

Full Payment

Yearly

Monthly (only available if rent is per Year)

Generates invoices based on payment type:

Monthly → Creates 12 invoices if duration = 1 year.

Yearly → Creates 1 invoice per year.

Full Payment → Creates a single invoice.

2. Reports

PDF and Excel Reports:

Summarize apartment information.

Show current rent and status.

3. Dashboard (OWL JS)

Interactive dashboard with:

Total apartments

Rented apartments

Total amounts paid

4. Website Integration

Public page to display available apartments and their rent details.
