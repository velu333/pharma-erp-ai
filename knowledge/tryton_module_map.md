# Tryton Module Map

## Standard Modules

### sale

Models:
- sale.sale
- sale.line

Purpose:
Customer sales orders.

Extension method:
- Python: PoolMeta
- XML: view inheritance


### purchase

Models:
- purchase.purchase
- purchase.line

Purpose:
Supplier purchase orders.


## Custom Modules

### pharma_sale_extension

Framework:
Tryton

Extends:
sale

Base Model:
sale.sale

Custom Field:
customer_reference


### pharma_purchase

Framework:
Tryton

Extends:
purchase

Base Model:
purchase.purchase

Depends:
- purchase