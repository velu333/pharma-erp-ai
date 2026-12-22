# Tryton Sale Extension - Add Purchase Order Reference Field

## 1. Document Information

  Item                   Value
  ---------------------- -----------------------
  Custom Module          pharma_sale_extension
  Framework              Tryton ERP
  Tryton Version         7.6
  Database               PostgreSQL 16
  Base Module Extended   sale
  Target Model           sale.sale
  Custom Field           purchase_order_ref

------------------------------------------------------------------------

# 2. Business Requirement

Sales users need a **Purchase Order Reference** field on the standard
Tryton Sales Order screen to store the customer's PO number.

------------------------------------------------------------------------

# 3. Technical Approach

Do **not** modify the standard `sale` module.

Create a custom extension module that:

-   Extends `sale.sale` using `PoolMeta`
-   Adds a new database field
-   Extends the standard Sale form
-   Displays the field in the UI

------------------------------------------------------------------------

# 4. Module Structure

``` text
pharma_sale_extension/
├── __init__.py
├── sale.py
├── sale.xml
├── tryton.cfg
└── view/
    └── sale_form.xml
```

------------------------------------------------------------------------

# 5. Configure the Module

**File:** `tryton.cfg`

``` ini
[tryton]
version=7.6.0

depends:
    sale

xml:
    sale.xml
```

------------------------------------------------------------------------

# 6. Extend the Sale Model

**File:** `sale.py`

``` python
from trytond.model import fields
from trytond.pool import PoolMeta

class Sale(metaclass=PoolMeta):
    __name__ = "sale.sale"

    purchase_order_ref = fields.Char(
        "Purchase Order Ref",
    )
```

------------------------------------------------------------------------

# 7. Register the View Extension

**File:** `sale.xml`

``` xml
<?xml version="1.0"?>
<tryton>
    <data>
        <record model="ir.ui.view" id="sale_view_form">
            <field name="model">sale.sale</field>
            <field name="inherit" ref="sale.sale_view_form"/>
            <field name="name">sale_form</field>
        </record>
    </data>
</tryton>
```

------------------------------------------------------------------------

# 8. Extend the Sale Form

**File:** `view/sale_form.xml`

``` xml
<?xml version="1.0"?>
<data>
    <xpath expr="/form" position="inside">
        <label name="purchase_order_ref"/>
        <field name="purchase_order_ref"/>
    </xpath>
</data>
```

------------------------------------------------------------------------

# 9. Restart Tryton

``` bash
docker compose restart tryton
```

------------------------------------------------------------------------

# 10. Upgrade the Module

``` bash
docker exec -it tryton-server bash

trytond-admin \
-c /etc/trytond.conf \
-d pharma_dev \
-u pharma_sale_extension
```

------------------------------------------------------------------------

# 11. Verify Database Column

``` sql
\d sale_sale
```

Expected:

``` text
purchase_order_ref | varchar
```

------------------------------------------------------------------------

# 12. Verify Module Activation

``` sql
select name, state
from ir_module
where name='pharma_sale_extension';
```

Expected:

``` text
pharma_sale_extension | activated
```

------------------------------------------------------------------------

# 13. Verify View Registration

``` sql
select id, name, module
from ir_ui_view
where module='pharma_sale_extension';
```

------------------------------------------------------------------------

# 14. Test in the UI

1.  Open Sales → Sales Orders.
2.  Open a Sale.
3.  Confirm **Purchase Order Ref** is visible.
4.  Enter a value.
5.  Save.
6.  Reopen and verify persistence.

------------------------------------------------------------------------

# 15. Troubleshooting

### Field exists in database but not in UI

Check:

``` sql
select id, name, module
from ir_ui_view
where module='pharma_sale_extension';
```

### XML not loading

Verify `tryton.cfg` contains:

``` ini
xml:
    sale.xml
```

### Invalid XML

Correct structure:

-   `sale.xml` registers the inherited view.
-   `view/sale_form.xml` contains only the `<data>` element and
    `<xpath>` modifications.

------------------------------------------------------------------------

# 16. Reusable Development Pattern

``` text
Requirement
    ↓
Create Extension Module
    ↓
Extend Model (PoolMeta)
    ↓
Add Field
    ↓
Register View
    ↓
Modify Form XML
    ↓
Upgrade Module
    ↓
Verify Database
    ↓
Verify UI
```

------------------------------------------------------------------------

# 17. Knowledge Tags

-   Tryton
-   Tryton 7.6
-   PoolMeta
-   sale.sale
-   fields.Char
-   XML View Inheritance
-   ir.ui.view
-   PostgreSQL
-   Module Upgrade
-   ERP Customization
