from sqlalchemy.orm import Session
from database import engine
from service import *
from extensions import *
from exceptions import *


while True:

    choice  = input("1. Sales\n2. Categories\n3. Products\n4. Reports\n")

    # Adding sales
    if choice == "1":

        sub_choice = input("1. Add Sale\n2. Edit Sale\n3. View Sales\n4. Delete Sale\n")

        if sub_choice == "1":
            with Session(engine) as session:
                any_items_left = True

                products = query_products(session) # get products list
                view_products(products) # print the products list

                order = {}

                customer_name = input("Enter Customer Name: ")
                try:
                    while any_items_left:
                        product = int(input("Enter Product ID: "))

                        if product in order.keys():
                            raise DuplicateProductID("Sale can't have two entries for the same product")

                        quantity = int(input("Enter Quantity: "))
                        order[product] = quantity
                        any_items_left = input("Any items left? '1' Yes / '0' No: ") != "0"

                except DuplicateProductID:
                    continue

                create_sale(session, order, customer_name)

        elif sub_choice == "2":
            sale_id = int(input("Enter the ID of the sale to update: "))
            try:
                with Session(engine) as session:

                    password = input("Enter Authorization Password: ")
                    update_sale(session, sale_id, password)

            except UnauthorizedAccess as error:
                print(error)
                continue

            except InvalidSaleID as error:
                print(error)
                continue

            except OutOfStock as error:
                print(error)
                continue

            except InvalidSaleItemID as error:
                print(error)
                continue

            except InvalidProductID as error:
                print(error)
                continue


        elif sub_choice == "3":
            with Session(engine) as session:
                sales = query_sales(session)
                view_sales(sales)

        elif sub_choice == "4":
            try:
                with Session(engine) as session:
                    sale_id = int(input("Enter the ID of the sale to delete: "))
                    remove_sale(session, sale_id)

            except InvalidSaleID as error:
                print(error)
                continue

        else:
            print(f"{sub_choice} is invalid command ID")
            continue

    elif choice == "2":
        sub_choice = input("1. Add Category\n2. Remove Category\n3. View Categories\n4. Update Category\n")

        if sub_choice == "1":
            with Session(engine) as session:
                any_category_left = True
                categories = []
                while any_category_left:
                    category = input("Enter a Category Name: ")
                    categories.append(category.title())
                    any_category_left = input("Any categories left? '1' Yes / '0' No: ") != "0"

                create_category(session, categories)

        elif sub_choice == "2":
            category_id = int(input("Enter a Category ID: "))
            try:
                with Session(engine) as session:
                    remove_category(session, category_id)
            except InvalidCategoryID as error:
                print(error)
                continue

        elif sub_choice == "3":
            with Session(engine) as session:
                categories = query_categories(session)
                view_categories(categories)

        elif sub_choice == "4":
            category_id = int(input("Enter a Category ID: "))
            new_category_name = input("Enter New Category Name: ").title()

            try:
                with Session(engine) as session:
                    update_category(session, category_id, new_category_name)

            except InvalidCategoryID as error:
                print(error)
                continue

        else:
            print(f"{sub_choice} is invalid command ID")
            continue


    elif choice == "3": # Product Management
        sub_choice = input("1. Add Product\n2. Edit Product\n3. View Products\n4. Delete Product\n")

        if sub_choice == "1": # Add Product
            with Session(engine) as session:
                any_product_left = True
                products = []
                categories = query_categories(session)
                view_categories(categories)
                category_id = int(input("Enter Category ID: "))

                while any_product_left:
                    product_name = input("Enter a Product Name: ").title()
                    price = float(input("Enter Product Price: "))
                    stock = int(input("Enter How many in Stock Available: "))
                    product_data = {
                        "name" : product_name.title(),
                        "price" : price,
                        "stock" : stock
                    }
                    products.append(product_data)
                    any_product_left = input("Any product left? '1' Yes / '0' No: ") != "0"

                add_product(session ,category_id, products)

        elif sub_choice == "2": # Update Product
            try:
                with Session(engine) as session:
                    product_id = int(input("Enter Product ID: "))
                    update_choice = input("1. Update Name\n2. Update Stock\n3. Update Price\n")

                    if update_choice == "1":
                        new_product_name = input("Enter New Product Name: ").title()
                        update_product(session, product_id, update_choice, new_product_name)
                    elif update_choice == "2":
                        new_stock = int(input("Enter New Stock Quantity: "))
                        update_product(session, product_id, update_choice, new_stock)
                    elif update_choice == "3":
                        new_price = float(input("Enter New Price: "))
                        update_product(session, product_id, update_choice, new_price)
                    else:
                        print(f"{update_choice} is invalid Update Choice")

            except InvalidProductID as error:
                print(error)
                continue

        elif sub_choice == "3": # View Products
            with Session(engine) as session:
                products = query_products(session)
                view_products(products)

        elif sub_choice == "4":
            product_id = int(input("Enter Product ID: "))
            try:
                with Session(engine) as session:
                    remove_product(session, product_id)

            except InvalidProductID as error:
                print(error)
                continue
        else:
            print(f"{sub_choice} is invalid command ID")
            continue

    elif choice == "4":

        sub_choice = input("1. Top Selling Products\n2. Revenue by Category\n3. Product Low in Stock\n4. Total Revenue\n")

        if sub_choice == "1":

            top = int(input("Enter The Number of Top Products You Want to See: "))
            with Session(engine) as session:
                top_selling_products = get_top_selling_product(session, top)

                print("ID | Product Name | Total Units Sold")
                for row in top_selling_products:
                    print(f'{row["product_id"]} | {row["product_name"]} | {row["unit_sold"]}')

        elif sub_choice == "2":

            with Session(engine) as session:
                categories = get_revenue_by_category(session)

                print("ID | Category | Revenue")
                for row in categories:
                    print(f'{row["id"]} | {row["name"]} | {row["revenue"]}')

        elif sub_choice == "3":
            with Session(engine) as session:
                products = get_low_stock_products(session)

            print("ID | Name | Stock Quantity")
            for row in products:
                print(f'{row["id"]} | {row["name"]} | {row["stock"]}')

        elif sub_choice == "4":
            with Session(engine) as session:
                total_revenue = get_total_revenue(session)
                print(f"Total Revenue: {total_revenue}")

        else:
            print(f"{sub_choice} is invalid command ID")
            continue

    else:
        print(f"{choice} is invalid command ID")
        continue
