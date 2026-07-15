

def view_products(products):
    print("------------products---------------")
    print("ID | Name | Price | Stock Quantity")
    for product in products:
        print(f"{product.id} | {product.name} | {product.price} | {product.stock_quantity}")
        print("--------------------------------")


def view_categories(categories):
    print("------------categories---------------")
    print("ID | Name ")
    for category in categories:
        print(f"{category.id} | {category.name}")
        print("--------------------------------")

def view_sales(sales):
    print("------------categories---------------")
    print("ID | Customer Name | Created_at | Total ")
    for sale in sales:
        print(f"{sale.id} | {sale.customer_name} | {sale.created_at} | {sale.total}")
