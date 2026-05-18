# Part of Odoo. See LICENSE file for full copyright and licensing details.
import json
import logging
import time
from odoo import _, api, fields, models
from odoo.http import request
from odoo.exceptions import UserError
_logger = logging.getLogger(__name__)
# kbzpay
import requests
import random
import string
import hashlib
import hmac
import time
import qrcode
import base64
from io import BytesIO
import datetime


APP_CODE = {
    "cashier_app": "01",
    "pos_app": "02"
}
BANK_CODE = {
    "kbzpay": "01",
    "kbzpay_master": "01",
    "kbzpay_multi": "01",
    "ayapay": "02",
    "uabpay": "03",
    "cash": "04",
    "bank": "05"
}


class PaymentAcquirer(models.Model):
    _inherit = 'payment.acquirer'

    provider = fields.Selection(selection_add=[('ayapay', "AyaPay")], ondelete={'ayapay': 'set default'})
    authorization_key = fields.Char(string = "Authorization Key")    
    accesstoken_url = fields.Char(string = "Access Token URL")

    merch_login_url = fields.Char(string = "Merchant Login URL")
    phone = fields.Char(string = "Phone Number")
    password = fields.Char(string = "Password")

    request_payment_url = fields.Char(string = "Request Payment URL")
    qr_request_payment_url = fields.Char(string = "QR Request Payment URL")


    @api.model
    def request_aya_pay_from_pos(self, **kwargs):        
        res = None
        dummy_ref_order_id = ''
        #pos_order = self.env['payment.transaction.history'].sudo().search([('id', '=', pos_order_id)])
        if not kwargs:
            kwargs = self.env.context.get('kwargs')
            acquirer = kwargs.get('acquirer_id')
            dummy_ref_order_id = kwargs.get('dummy_ref_order_id')
        else:
            pos_payment_method_id = kwargs.get('payment_method_id')[
                'acquirer_id'][0]
            acquirer = self.sudo().browse(pos_payment_method_id)
        import uuid
        if not dummy_ref_order_id:
            dummy_app_code = APP_CODE['pos_app']
            year_start = self.env.company.sudo().parent_id.sudo().platform_owner_start_date.year
            dummy_year_code = fields.Date.today().year+1 - year_start
            dummy_year_code = '90'+str(dummy_year_code) if len(str(dummy_year_code)) == 1 else '9'+str(dummy_year_code)

            dummy_month_code = fields.Date.today().month
            dummy_month_code = '20'+str(dummy_month_code) if len(str(dummy_month_code)) == 1 else '2'+str(dummy_month_code)

            dummy_payment_ac_code = BANK_CODE[acquirer.provider]

            random_number = random.randint(10**9, (10**10) - 1)
            post_fix = f"{random_number:010d}"

            dummy_ref_order_id = str(dummy_app_code) + str(dummy_year_code) + str(dummy_month_code) + str(dummy_payment_ac_code) + post_fix

            #dummy_ref_order_id = 'MSIS'+str(uuid.uuid4()).replace('-','')+'AYA'
        pay_amount = kwargs.get('pay_amount')

        if acquirer:
            if acquirer.provider == 'ayapay':
                access_token = acquirer.get_access_token()
                user_token = acquirer.get_user_token(access_token)

                response_qr_data = acquirer.request_qr_payment(access_token, user_token, dummy_ref_order_id, pay_amount)
            
                res = {
                    'payment_response': response_qr_data['data'],
                    'payment_status': response_qr_data['message'],
                    'pay_payment_ref': response_qr_data['data']['referenceNumber'],
                    'qr_image': response_qr_data['data']['qrdata'],
                    'dummy_order_id': dummy_ref_order_id,
                    'timeout': response_qr_data['data']['expiredAt']
                }
                print(res)
        return res
    
    def get_access_token(self):
        
        access_token = self.authorization_key
        payload='grant_type=client_credentials'
        url = self.accesstoken_url

        headers = {
            'Authorization': 'Basic ' + access_token,
            'Content-Type': 'application/x-www-form-urlencoded'
        }

        response = requests.request(
            "POST", url, headers=headers, data=payload, verify=False)
        access_token = json.loads(response.text)['access_token']
        return access_token
    
    def get_user_token(self, access_token):

        payload='phone=%s&password=%s' % (self.phone, self.password)
        url = self.merch_login_url

        headers = {
        'Content-Type': 'application/x-www-form-urlencoded',
        'Token': 'Bearer %s' % (access_token)
        }

        response = requests.request("POST", url, headers=headers, data=payload, verify=False)        
        user_token = json.loads(response.text)['token']['token']
        return user_token

    
    def request_qr_payment(self, access_token, user_token, dummy_ref_order_id, pay_amount):
        
        payload_prefix = 'amount=%s&externalTransactionId=%s'% (str(int(pay_amount)), str(dummy_ref_order_id))
        payload= payload_prefix + '&externalAdditionalData=QR%20Payment&currency=MMK' 
        url = self.qr_request_payment_url
        headers = {
        'Token': 'Bearer %s' % (access_token), #access token
        'Content-Type': 'application/x-www-form-urlencoded',
        'Accept-Language': 'en',
        'Authorization': 'Bearer %s' % user_token#user token
        }
        response = requests.request("POST", url, headers=headers, data=payload, verify=False)
        print(response.text)
        response_qr_data = json.loads(response.text)
        
        return response_qr_data
    
    @api.model
    def query_order_pos_payments_callback(self, **kwargs):
        if not kwargs:
            kwargs = request.jsonrequest['params'].get('kwargs')
        dummy_order_id = kwargs.get('dummy_order_id') if kwargs.get(
            'dummy_order_id') else kwargs.get('dummy_ref_order_id')
        obj_pos_payments_callback = self.env['pos.payments.callback'].search([('dummy_order_id','=',dummy_order_id)])
        res = {}
        if obj_pos_payments_callback:
            res = {
                'digital_payment_reference': obj_pos_payments_callback.code,
                'mm_order_id': obj_pos_payments_callback.dummy_order_id,
                'trade_status': 'Done' if obj_pos_payments_callback.status.upper() == 'DONE' else obj_pos_payments_callback.status.upper(),
                'total_amount': obj_pos_payments_callback.totalAmount,
                'trans_currency': obj_pos_payments_callback.currency.upper()
            }
        return res