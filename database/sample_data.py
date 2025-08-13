from .models import User, Category, Product, Order, OrderItem
from datetime import datetime, timedelta
import random

class SampleDataGenerator:
    def __init__(self, session):
        self.session = session
        
    def generate_categories(self):
        """Generate sample categories"""
        categories_data = [
            {"name": "Electronics", "description": "Electronic devices and gadgets"},
            {"name": "Clothing", "description": "Apparel and fashion items"},
            {"name": "Books", "description": "Books and publications"},
            {"name": "Home & Garden", "description": "Home improvement and garden items"},
            {"name": "Sports", "description": "Sports equipment and accessories"},
            {"name": "Food & Beverages", "description": "Food and drink products"},
            {"name": "Automotive", "description": "Car parts and accessories"},
            {"name": "Health & Beauty", "description": "Health and beauty products"}
        ]
        
        categories = []
        for cat_data in categories_data:
            category = Category(**cat_data)
            self.session.add(category)
            categories.append(category)
        
        self.session.commit()
        return categories
    
    def generate_users(self):
        """Generate sample users"""
        users_data = [
            {"name": "John Smith", "email": "john.smith@company.com", "role": "Manager", "department": "Engineering"},
            {"name": "Sarah Johnson", "email": "sarah.johnson@company.com", "role": "Developer", "department": "Engineering"},
            {"name": "Mike Davis", "email": "mike.davis@company.com", "role": "Developer", "department": "Engineering"},
            {"name": "Lisa Wilson", "email": "lisa.wilson@company.com", "role": "Designer", "department": "Design"},
            {"name": "Tom Brown", "email": "tom.brown@company.com", "role": "Designer", "department": "Design"},
            {"name": "Emma Garcia", "email": "emma.garcia@company.com", "role": "Analyst", "department": "Marketing"},
            {"name": "David Lee", "email": "david.lee@company.com", "role": "Manager", "department": "Marketing"},
            {"name": "Anna Martinez", "email": "anna.martinez@company.com", "role": "Analyst", "department": "Sales"},
            {"name": "Chris Taylor", "email": "chris.taylor@company.com", "role": "Manager", "department": "Sales"},
            {"name": "Rachel Green", "email": "rachel.green@company.com", "role": "Developer", "department": "Engineering"}
        ]
        
        users = []
        for user_data in users_data:
            user = User(**user_data)
            self.session.add(user)
            users.append(user)
        
        self.session.commit()
        return users
    
    def generate_products(self, categories):
        """Generate sample products"""
        products_data = [
            {"name": "iPhone 15", "description": "Latest smartphone with advanced features", "price": 999.99, "stock": 50, "category_id": categories[0].id},
            {"name": "MacBook Pro", "description": "Professional laptop for developers", "price": 1999.99, "stock": 25, "category_id": categories[0].id},
            {"name": "Wireless Headphones", "description": "Noise-cancelling Bluetooth headphones", "price": 299.99, "stock": 100, "category_id": categories[0].id},
            {"name": "Designer T-Shirt", "description": "Premium cotton t-shirt", "price": 49.99, "stock": 200, "category_id": categories[1].id},
            {"name": "Jeans", "description": "Comfortable denim jeans", "price": 79.99, "stock": 150, "category_id": categories[1].id},
            {"name": "Python Programming Book", "description": "Complete guide to Python", "price": 39.99, "stock": 75, "category_id": categories[2].id},
            {"name": "Data Science Handbook", "description": "Comprehensive data science guide", "price": 59.99, "stock": 60, "category_id": categories[2].id},
            {"name": "Garden Tools Set", "description": "Complete set of garden tools", "price": 89.99, "stock": 40, "category_id": categories[3].id},
            {"name": "Yoga Mat", "description": "Premium yoga mat for fitness", "price": 29.99, "stock": 120, "category_id": categories[4].id},
            {"name": "Protein Powder", "description": "High-quality protein supplement", "price": 44.99, "stock": 80, "category_id": categories[5].id}
        ]
        
        products = []
        for prod_data in products_data:
            product = Product(**prod_data)
            self.session.add(product)
            products.append(product)
        
        self.session.commit()
        return products
    
    def generate_orders(self, users, products):
        """Generate sample orders"""
        orders = []
        order_items = []
        
        # Generate orders for the last 3 months
        for i in range(50):
            user = random.choice(users)
            order_date = datetime.utcnow() - timedelta(days=random.randint(1, 90))
            
            order = Order(
                user_id=user.id,
                total_amount=0,
                status=random.choice(['pending', 'completed', 'cancelled']),
                created_at=order_date
            )
            self.session.add(order)
            orders.append(order)
        
        self.session.commit()
        
        # Generate order items
        for order in orders:
            num_items = random.randint(1, 3)
            order_total = 0
            
            for _ in range(num_items):
                product = random.choice(products)
                quantity = random.randint(1, 5)
                unit_price = product.price
                
                order_item = OrderItem(
                    order_id=order.id,
                    product_id=product.id,
                    quantity=quantity,
                    unit_price=unit_price
                )
                self.session.add(order_item)
                order_items.append(order_item)
                
                order_total += quantity * unit_price
            
            # Update order total
            order.total_amount = order_total
        
        self.session.commit()
        return orders, order_items
    
    def generate_all_sample_data(self):
        """Generate all sample data"""
        print("Generating categories...")
        categories = self.generate_categories()
        
        print("Generating users...")
        users = self.generate_users()
        
        print("Generating products...")
        products = self.generate_products(categories)
        
        print("Generating orders...")
        orders, order_items = self.generate_orders(users, products)
        
        print(f"Generated {len(categories)} categories, {len(users)} users, {len(products)} products, {len(orders)} orders")
        return categories, users, products, orders, order_items 