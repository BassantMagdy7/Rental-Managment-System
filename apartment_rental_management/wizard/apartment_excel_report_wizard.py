import base64
import io
import xlsxwriter
from odoo import models, fields, api


class ApartmentExcelReportWizard(models.TransientModel):

    _name = 'apartment.report.excel.wizard'
    _description = 'Generate Apartment Excel Report'

    file_data = fields.Binary('Excel File', readonly=True)

    file_name = fields.Char('Filename', readonly=True, default='apartment_report.xlsx')

    state = fields.Selection([
        ('choose', 'Choose'),
        ('get', 'Get')
    ], default='choose')

    apartment_id = fields.Many2one('apartment.apartment', 'Apartment')

    apartment_ids = fields.Many2many(
        'apartment.apartment',
        'apartment_excel_wizard_rel',
        'wizard_id',
        'apartment_id',
        string='Selected Apartments'
    )

    report_type = fields.Selection([
        ('single', 'Single Apartment'),
        ('multiple', 'Selected Apartments'),
        ('all', 'All Apartments')
    ], string='Report Type', readonly=True)

    @api.model
    def default_get(self, fields_list):

        defaults = super().default_get(fields_list)

        context = self.env.context
        if context.get('active_model') == 'apartment.apartment':
            active_ids = context.get('active_ids', [])
            active_id = context.get('active_id')
            if len(active_ids) == 1 and active_id:
                defaults['apartment_id'] = active_id
                defaults['report_type'] = 'single'
            elif len(active_ids) > 1:
                defaults['apartment_ids'] = [(6, 0, active_ids)]
                defaults['report_type'] = 'multiple'
            else:
                defaults['report_type'] = 'all'

        return defaults

    def generate_excel_report(self):

        self.ensure_one()
        if self.report_type == 'single' and self.apartment_id:
            apartments = self.apartment_id
            filename = f'apartment_report_{apartments.name or apartments.number}.xlsx'
        elif self.report_type == 'multiple' and self.apartment_ids:
            apartments = self.apartment_ids
            filename = f'apartment_report_selected_{len(apartments)}_records.xlsx'
        else:
            apartments = self.env['apartment.apartment'].search([])
            filename = 'apartment_report_all.xlsx'

        output = io.BytesIO()
        workbook = xlsxwriter.Workbook(output)
        sheet = workbook.add_worksheet('Apartments')


        header_format = workbook.add_format({
            'bold': True,
            'font_color': 'white',
            'bg_color': '#4472C4',
            'border': 1
        })

        cell_format = workbook.add_format({
            'border': 1,
            'align': 'left'
        })

        # Define the column headers for the Excel sheet
        headers = ['Name', 'Number', 'Type', 'Rent Amount', 'Rent Per', 'Currently Rented', 'Rental Start',
                   'Rental End']

        # Write headers to the first row index 0
        for col, header in enumerate(headers):
            sheet.write(0, col, header, header_format)

        row = 1

        # Handle single apartment, multiple apartments or recordset
        if hasattr(apartments, '_name') and apartments._name == 'apartment.apartment':
            apartment_list = apartments
        else:
            apartment_list = [apartments]

        for apt in apartment_list:
            sheet.write(row, 0, apt.name or '', cell_format)
            sheet.write(row, 1, apt.number or '', cell_format)
            sheet.write(row, 2, apt.type_id.name or '', cell_format)
            sheet.write(row, 3, apt.rent_amount, cell_format)
            sheet.write(row, 4, apt.rent_per or '', cell_format)
            sheet.write(row, 5, 'Yes' if apt.is_rented else 'No', cell_format)
            sheet.write(row, 6, str(apt.current_rental_start or ''), cell_format)
            sheet.write(row, 7, str(apt.current_rental_end or ''), cell_format)
            row += 1

        for col in range(len(headers)):
            sheet.set_column(col, col, 15)

        workbook.close()
        output.seek(0)  # Reset stream position to the beginning

        self.write({
            'file_data': base64.b64encode(output.read()),
            'file_name': filename,
            'state': 'get',
        })

        return {
            'type': 'ir.actions.act_window',
            'res_model': 'apartment.report.excel.wizard',
            'view_mode': 'form',
            'res_id': self.id,
            'target': 'new',
            'context': self.env.context,
        }

    def generate_single_apartment_report(self):

        self.ensure_one()

        if not self.apartment_id and self.env.context.get('active_id'):
            self.apartment_id = self.env.context.get('active_id')

        return self.generate_excel_report()