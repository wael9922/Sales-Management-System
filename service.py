from sqlalchemy.orm import Session, joinedload, selectinload
from models import Sale, SaleItem, Category, Product
from sqlalchemy import select, func
from exceptions import *


#=========================== Sales Management ===============================

def create_sale(session : Session, order, customer_name):
    """Create a sale and add it to the database"""

    try:
        sale = Sale(customer_name=customer_name.title())
        total = 0
        for product_id, quantity in order.items():
            product = session.get(Product, product_id)
            if product:
                if quantity <= product.stock_quantity:
                    price = product.price
                    total += (price * quantity)
                    item = SaleItem(
                        quantity=quantity,
                        unit_price=price
                    )
                    product.stock_quantity -= quantity
                    product.sale_items.append(item)
                    sale.sale_items.append(item)
                else:
                    session.rollback()
                    raise OutOfStock(f"Product {product.name} is out of stock")
            else:
                session.rollback()
                raise InvalidProductID("Transaction failed due to invalid product ID ")

        sale.total = total
        session.add(sale)
        session.commit()
        print("Sale Added Successfully")
        return

    except Exception:
        session.rollback()
        raise


def add_sale_items(session: Session, sale: Sale):
    """Adds one or more items to an existing sale."""
    new_total = sale.total

    any_items_left = True
    while any_items_left:
        product_id = int(input("Enter Product ID: "))
        quantity = int(input("Enter Quantity: "))

        product = session.get(Product, product_id)
        if not product:
            raise InvalidProductID

        if quantity > product.stock_quantity:
            raise OutOfStock(f"Product {product.name} is out of stock")

        SaleItem(
            quantity=quantity,
            unit_price=product.price,
            sale=sale,
            product=product
        )

        product.stock_quantity -= quantity

        new_total += quantity * product.price
        any_items_left = input("Any items left? '1' Yes / '0' No: ") != "0"

    sale.total = new_total


def remove_sale_items(session: Session, sale: Sale):
    """Removes one or more items from an existing sale and restores stock."""
    new_total = sale.total

    any_items_left = True
    while any_items_left:
        sale_item_id = int(input("Enter Sale Item ID: "))
        sale_item = session.get(SaleItem, sale_item_id)

        if not sale_item:
            raise InvalidSaleItemID(f"No item found for ID: {sale_item_id}")

        product = session.get(Product, sale_item.product_id)
        if product:
            product.stock_quantity += sale_item.quantity  # restore stock

        new_total -= sale_item.unit_price * sale_item.quantity
        session.delete(sale_item)

        any_items_left = input("Any items left? '1' Yes / '0' No: ") != "0"

    sale.total = new_total


def edit_sale_items(session: Session, sale: Sale):

    new_total = sale.total

    any_items_left = True
    while any_items_left:
        sale_item_id = int(input("Enter Sale Item ID: "))
        sale_item = session.get(SaleItem, sale_item_id)

        if not sale_item:
            raise InvalidSaleItemID(f"No item found for ID: {sale_item_id}")

        product = session.get(Product, sale_item.product_id)

        new_quantity = int(input("Enter Quantity: "))

        difference = (sale_item.quantity - new_quantity)

        if difference > 0: # decrease quantity
            product.stock_quantity += difference
            new_total -= sale_item.unit_price * difference

        elif difference < 0: # increase quantity
            if abs(difference) > product.stock_quantity:
                raise OutOfStock(f"Product {product.name} is out of stock")

            product.stock_quantity += difference
            new_total -= sale_item.unit_price * difference

        sale_item.quantity = new_quantity
        any_items_left = input("Any items left? '1' Yes / '0' No: ") != "0"

    sale.total = new_total


def remove_sale(session: Session, sale_id):

    sale = session.get(Sale, sale_id)
    if not sale:
        raise InvalidSaleID(f"No sale found for ID: {sale_id}")
    for item in sale.sale_items:
        item.product.stock_quantity += item.quantity
    session.delete(sale)
    session.commit()


def update_sale(session: Session, sale_id, password):
    supervisor_password = "1234"
    if supervisor_password != password:
        raise UnauthorizedAccess("You're not authorized to edit this sale")

    sale = session.get(Sale, sale_id)
    if not sale:
        raise InvalidSaleID(f"No sale found for ID: {sale_id}")

    choice = input("1. Add Item\n2. Remove Item\n3. Update Item Details\n")

    if choice == "1":
        add_sale_items(session, sale)
    elif choice == "2":
        remove_sale_items(session, sale)
    elif choice == "3":
        edit_sale_items(session, sale)

    session.commit()


def query_sales(session : Session):
    sales = session.query(Sale).all()
    return sales


def query_sale(session : Session, sale_id):
    sale = session.get(Sale, sale_id)
    return sale


#=========================== Category Management ===============================
def create_category(session : Session, categories):

    for category_name in categories:
        category =  Category(name=category_name)
        session.add(category)

    session.commit()

    if len(categories) == 1:
        print("Category Added Successfully")
    else:
        print("Categories Added Successfully")

    return


def update_category(session: Session, category_id, new_name):
    category = session.get(Category, category_id)

    if not category:
        raise InvalidCategoryID(f"No Category was found for ID: {category_id}")

    category.name = new_name
    session.commit()
    return


def query_categories(session: Session):
    """query categories from categories table
        argument:
            session: Sqlalchemy ORM session
        Return:
            categories: list of categories object
    """
    categories = session.query(Category).all()
    return categories


def remove_category(session: Session, category_id):
    category_to_remove = session.get(Category, category_id)

    if not category_to_remove:
        raise InvalidCategoryID(f"No Category was found for ID: {category_id}")

    session.delete(category_to_remove)
    session.commit()

    print("Category removed successfully")

    return

#=========================== Product Management ===============================
def add_product(session, category_id, products):
    category = session.get(Category, category_id)

    if not category:
        raise InvalidCategoryID(f"No Category was found for ID: {category_id}")

    for product_data in products:
        product = Product(
            name=product_data["name"],
            price=product_data["price"],
            stock_quantity=product_data["stock"],
            category=category
        )
        session.add(product)
    session.commit()

    if len(products) == 1:
        print("Product Added Successfully")
    else:
        print(f"{len(products)} Products Added Successfully")

    return


def remove_product(session: Session, product_id):
    product_to_remove = session.get(Product, product_id)

    if not product_to_remove:
        raise InvalidProductID(f"No Product found for ID: {product_id}")

    session.delete(product_to_remove)
    session.commit()
    print("Product removed successfully")
    return


def update_product(session: Session, product_id, update_choice, new_value):
    product_to_update = session.get(Product, product_id)

    if not product_to_update:
        raise InvalidProductID(f"No Product was found for ID: {product_id}")

    if update_choice == "1":
        product_to_update.name = new_value
    elif update_choice == "2":
        product_to_update.stock_quantity = new_value
    elif update_choice == "3":
        product_to_update.price = new_value

    session.commit()
    print("Product updated successfully")

    return


def query_products(session: Session):
    """query products from products table
        argument:
            session: Sqlalchemy ORM session
        Return:
            products: list of products object
    """
    products = session.query(Product).all()
    return products

# =========================== Reports Management ===============================

def get_top_selling_product(session : Session, top):

    stmt = select(
        Product.id,
        Product.name,
        func.sum(
            SaleItem.quantity
        ).label("total_units_sold")

    ).join(
        Product.sale_items
    ).group_by(
        Product.id,
        Product.name
    ).order_by(
        func.sum(SaleItem.quantity).desc()
    ).limit(top)

    query_result = session.execute(stmt).all()

    report = []

    for row in query_result:
        new_row = {}
        new_row["product_id"] = row.id
        new_row["product_name"] = row.name
        new_row["units_sold"] = row.total_units_sold
        report.append(new_row)

    return report


def get_revenue_by_category(session : Session):

    stmt = select(
        Category.id,
        Category.name,
        func.sum(
            SaleItem.unit_price * SaleItem.quantity
        ).label("total_revenue")
    ).join(
        Product
    ).join(
        SaleItem
    ).group_by(
        Category.id,
        Category.name
    ).order_by(
        func.sum(
            SaleItem.unit_price * SaleItem.quantity
        ).desc()
    )

    query_result = session.execute(stmt).all()

    report = []

    for category in query_result:
        new_row = {}
        new_row["id"] = category.id
        new_row["name"] = category.name
        new_row["revenue"] = category.total_revenue
        report.append(new_row)

    return report


def get_low_stock_products(session : Session):

    stmt = select(
        Product
    ).where(Product.stock_quantity < 5)

    query_result = session.execute(stmt).scalars().all()

    products = []

    for product in query_result:
        new_row = {}
        new_row["id"] = product.id
        new_row["name"] = product.name
        new_row["stock"] = product.stock_quantity
        products.append(new_row)

    return products


def get_total_revenue(session : Session):

    stmt = select(
        func.sum(Sale.total).label("total_revenue")
    )

    total_revenue = session.execute(stmt).scalar()

    return total_revenue