from odoo import http
from odoo.http import request

class WebsiteApartmentController(http.Controller):
       # Create a new public webpage in the website module
       # This page will be accessible via the "/new-1" route
       # Fetch all available not rented apartments from the database
       # Render and display them using the QWeb template (available_apartments_page)

    @http.route(['/new-1'], type='http', auth='public', website=True)
    def available_apartments(self):
        apartments = request.env['apartment.apartment'].sudo().search([('is_rented', '=', False)])
        return request.render("apartment_rental_management.available_apartments_page", {
            'apartments': apartments
        })
