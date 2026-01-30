# seed.py - Full History Generator (Jan 2025 - April 2026)
from app import app
from models import db, User, Sale, Purchase
from flask_bcrypt import Bcrypt
from datetime import date

bcrypt = Bcrypt()

def seed_data():
    with app.app_context():
        print("Wiping old data...")
        db.drop_all()
        db.create_all()

        print("Creating demo user...")
        hashed_pw = bcrypt.generate_password_hash('admin123').decode('utf-8')
        demo_user = User(username='Norman_Business_Ltd', password=hashed_pw)
        db.session.add(demo_user)
        db.session.commit()

        # Define the months we want to generate data for
        # 2025: Months 1-12 | 2026: Months 1-4
        periods = [
            (2025, m) for m in range(1, 13)
        ] + [
            (2026, m) for m in range(1, 5)
        ]

        print(f"Generating records for {len(periods)} months...")

        for year, month in periods:
            # Create a Sale for this month
            # Vary the amounts slightly so it looks realistic
            sale_amt = 100000 + (month * 2000) 
            new_sale = Sale(
                item_name=f"Consultancy Services {month}/{year}",
                amount_before_vat=sale_amt,
                vat_amount=sale_amt * 0.16,
                customer_pin=f"P05{month}12345{year % 100}Z",
                date=date(year, month, 15), # Middle of the month
                user_id=demo_user.id
            )

            # Create a Purchase for this month
            pur_amt = 40000 + (month * 1000)
            new_purchase = Purchase(
                item_name=f"Office Supplies & Rent {month}/{year}",
                amount_before_vat=pur_amt,
                vat_amount=pur_amt * 0.16,
                supplier_pin=f"A00{month}98765{year % 100}X",
                invoice_number=f"INV-{year}-{month:02d}",
                date=date(year, month, 10),
                user_id=demo_user.id
            )

            db.session.add(new_sale)
            db.session.add(new_purchase)

        db.session.commit()
        print(f"Success! {len(periods) * 2} records created.")
        print("You can now filter by any month from Jan 2025 to April 2026.")

if __name__ == '__main__':
    seed_data()