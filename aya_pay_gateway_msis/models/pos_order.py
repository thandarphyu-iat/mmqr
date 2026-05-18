from odoo import fields, models, api, _
import json


class PosOrder(models.Model):
    _inherit = 'pos.order'

    @api.model
    def _payment_fields(self, order, ui_paymentline):
        res = super(PosOrder, self)._payment_fields(order, ui_paymentline)
        payment_acq = self.env['pos.payment.method'].search([('id','=',res['payment_method_id'])]).acquirer_id
        if payment_acq and payment_acq.provider == 'ayapay':
            res['dummy_order_id'] = ui_paymentline['dummy_order_id']
            obj_pos_payments_callback = self.env['pos.payments.callback'].search(
                [('dummy_order_id', '=', ui_paymentline['dummy_order_id'])])
            res['transaction_id'] = obj_pos_payments_callback.transRefId
            res['prepay_id'] = obj_pos_payments_callback.referenceNumber
        return res
