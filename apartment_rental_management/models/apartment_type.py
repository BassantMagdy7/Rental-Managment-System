from odoo import models, fields, api

class ApartmentType(models.Model):
    _name = 'apartment.type'
    _description = 'Apartment Type'

    name = fields.Char(string="Name", required=True)
    description = fields.Text(string="Description")
