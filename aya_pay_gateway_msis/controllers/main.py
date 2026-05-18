# -*- coding: utf-8 -*-
import base64
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad
import json
from odoo import http
from odoo.http import request
# from datetime import datetime, timedelta, time
import logging

_logger = logging.getLogger(__name__)
'''
pycrypto              2.6.1
pycryptodome          3.17
crypto                1.4.1
'''

class AyaPaymentGateway(http.Controller):
    # @http.route('/kbzpay/request-qr-code', type='json', auth='user', method=['GET'])
    # def request_qr_code(self, **kwargs): # kwargs in 'pos_payment_method_id' and 'pos order id'.
    #     res = None
    #     if 'pos_payment_method_id' in kwargs and kwargs['pos_payment_method_id']:
    #         acquirer = request.env['payment.acquirer'].sudo().search([('pos_payment_methods', '=', kwargs['pos_payment_method_id'])])
    #         if 'pos_order_id' in kwargs and kwargs['pos_order_id']:
    #             if acquirer.provider == 'kbzpay':
    #                 res = acquirer.kbz_payment_request(kwargs['pos_order_id'], kwargs['pos_payment_method_id'])
    #     return res

    '''
kwargs
{'paymentResult': '2i+CHy9eUP/JpqajcaMc...faQO/x2CvY',
 'checksum': '2b6f1625ee6ceb4b7999...9b3ee5745c',
  'refundResult': '', 
  'externalTransactionId': 'MSISb9a27321f4ed495e...817abbcAYA'}

    '''
    
    @http.route('/payment/notify/ayapay', type="http", auth='public',csrf=False)
    def notify_ayapay(self, **kwargs):
        _logger.info("============NotifyReceived===========")
        res = kwargs
        _logger.info(f"{res}")
        # Decoding Process
        encrypted_data = res['paymentResult']
        encryption_key = res['checksum']

        
        decrypted_data = self.decrypt_aes(
            res['paymentResult'], 'PQnMsxy2UPIVDoL6Gp3HAplr2e7WzYiz')
        if decrypted_data:
            vals = {
                'dummy_order_id': str(decrypted_data['externalTransactionId']),
                'transRefId': str(decrypted_data['transRefId']),
                'code': str(decrypted_data['code']),
                'referenceNumber': str(decrypted_data['referenceNumber']),
                'amount': decrypted_data['amount'],
                'totalAmount': decrypted_data['totalAmount'],
                'status': decrypted_data['status'],
                'currency': decrypted_data['currency']
            }
            request.env['pos.payments.callback'].sudo().create(vals)
            # obj_CashierAppPayments = request.env['cashier.app.payments'].sudo().search(
            #     [('dummy_order_id', '=', vals['dummy_order_id'])])
            # if obj_CashierAppPayments:
            #     obj_CashierAppPayments.sudo().write({
            #         'state': 'done'
            #     })
            
        else:
            print("Decryption failed.")

        # obj_CashierAppPayments = request.env['cashier.app.payments'].sudo().search(
        #     [('dummy_order_id', '=', res['merch_order_id'])])
        # # if not obj_CashierAppPayments.digital_payment_status:
        # #     obj_CashierAppPayments.sudo().digital_payment_status = res['trade_status']
        # if res['trade_status'] == 'PAY_SUCCESS':
        #     obj_CashierAppPayments.sudo().write({
        #         'digital_payment_status': res['trade_status'],
        #         'state': 'done',
        #         'digital_payment_reference': res['mm_order_id']
        #     })

  
    def decrypt_aes(self,data, key):
        try:
            decrypt_key = key.encode('utf-8')
            data = base64.b64decode(data)

            # Create AES cipher object with ECB mode
            cipher = AES.new(decrypt_key, AES.MODE_ECB)

            # Decrypt the data
            res = unpad(cipher.decrypt(data), AES.block_size).decode('utf-8')
            decrypted_data = json.loads(res)
            return decrypted_data

        except Exception as e:
            print(e)
            # Handle the exception as needed
            return None



