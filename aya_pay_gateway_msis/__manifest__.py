# -*- coding: utf-8 -*-
{
    'name': "Aya Payment Gateway MSIS",

    'summary': """
        Payment Acquirer: Aya Pay Implementation
    """,

    'description': """
        Aya Payment Acquirer
    """,

    'author': "Myanmar Software Integrated Solutions",
    'website': "http://www.myansis.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/15.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Payments',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base', 'payment', 'sale', 'kbz_payment_gateway_msis'],

    # always loaded
    'data': [
        'data/payment_acquirer_data.xml',
        'views/payment_acquirer_views.xml',
       
    ],
    # only loaded in demonstration mode
    'demo': [
        #'demo/demo.xml',
    ],
}
