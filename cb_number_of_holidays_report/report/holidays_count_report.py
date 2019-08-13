from odoo import api, fields, models, _
from odoo.exceptions import UserError
import math


class HolidaysCountReport(models.AbstractModel):
    _name = 'report.cb_number_of_holidays_report.report_holidays_count'

    @api.model
    def get_report_values(self, docids, data=None):
        if not data.get('form'):
            raise UserError(_(
                "Form content is missing, this report cannot be printed."))

        date_from = data['form']['date_from']
        date_to = data['form']['date_to']

        docs = []

        for employee in self.env['hr.employee'].browse(
                data['form']['employee_ids']):
            holidays = self.env['hr.holidays'].search(
                [('employee_id', '=', employee.id),
                 ('type', '=', 'remove'),
                 ('date_from', '<=', date_to),
                 ('date_to', '>=', date_from),
                 ('state', '=', 'validate'),
                 ('count_in_hours', '=', False)
                 ]
            )

            days_count = 0.0
            date_from_day = fields.Datetime.from_string(date_from)
            date_to_day = fields.Datetime.from_string(date_to)
            for holiday in holidays:
                if date_from >= holiday.date_from and (
                        date_to <= holiday.date_to):
                    days = (date_to_day - date_from_day).days
                elif date_from < holiday.date_from and (
                        date_to > holiday.date_to):
                    days = abs(holiday.number_of_days)
                elif date_from >= holiday.date_from and (
                        date_to >= holiday.date_to):
                    time_delta = fields.Datetime.from_string(
                        holiday.date_to) - date_from_day
                    days = math.ceil(
                        time_delta.days + float(time_delta.seconds) / 86400)
                else:
                    time_delta = date_to_day - fields.Datetime.from_string(
                        holiday.date_from)
                    days = math.ceil(
                        time_delta.days + float(time_delta.seconds) / 86400)
                days_count += days
            docs.append({
                'employee': employee.name,
                'num_of_days': days_count,
            })

        return {
            'doc_ids': data['ids'],
            'doc_model': data['model'],
            'date_from': date_from,
            'date_to': date_to,
            'docs': docs,
        }
