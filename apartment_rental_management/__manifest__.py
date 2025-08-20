{
    "name": "Apartment Rental Management",
    "version": "17.0.1.1.1",
    "author": "Bassant Magdy",
    "category": "Real Estate",
    "depends": ["base", "account", "web", "website"],
    "summary": "Manage apartments and rental invoicing",
    "description": "Module to manage apartment listings, rental types, and auto-generate rent invoices based on duration and payment type.",
    "data": [
        'security/ir.model.access.csv',
        'data/apartment_sequence.xml',
        'views/apartment_type.xml',
        'views/apartment_rental.xml',
        'views/apartment_invoice_wizard.xml',
        'views/apartment_excel_wizard.xml',
        'reports/apartment_report_actions.xml',
        'views/apartment.xml',
        'views/website_apartment_template.xml',
        'views/menus.xml',
        'demo/demo.xml'
    ],
     "demo": [
       'demo/demo.xml'
     ],
    # JS & OWL Assets
    "assets": {
        "web.assets_backend": [
            "apartment_rental_management/static/src/components/apartment_dashboard.js",
            "apartment_rental_management/static/src/components/apartment_dashboard.xml",
        ],
    },
    "installable": True,
    "application": True,
}