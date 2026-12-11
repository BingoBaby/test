{
    'name': 'Lot Fine Weight (Khối lượng tinh theo lô)',
    'version': '19.0.1.0.0',
    'summary': 'Khối lượng tịnh, hàm lượng và khối lượng tinh trên lô/serial kim loại quý',
    'author': 'Ứng viên OpenERP PMAC',
    'category': 'Inventory/Inventory',
    'license': 'LGPL-3',
    'depends': ['stock'],
    'data': [
        'security/x_lot_fine_weight_security.xml',
        'views/stock_lot_views.xml',
    ],
    'installable': True,
}
