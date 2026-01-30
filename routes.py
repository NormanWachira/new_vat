from flask import render_template, redirect, url_for, flash, request, make_response, send_file
from flask_login import login_user, logout_user, login_required, current_user
from flask_bcrypt import Bcrypt
from app import app, login_manager
from models import db, User, Purchase, Sale
from datetime import datetime
from sqlalchemy import func
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
import pandas as pd
from io import BytesIO
import os

bcrypt = Bcrypt(app)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# --- AUTHENTICATION ROUTES ---

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        confirm_pw = request.form.get('confirm_password')

        # Basic check
        if password != confirm_pw:
            flash('Passwords do not match!', 'danger')
            return redirect(url_for('register'))

        # Check if user already exists
        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            flash('Username already exists. Please choose another.', 'danger')
            return redirect(url_for('register'))

        hashed_pw = bcrypt.generate_password_hash(password).decode('utf-8')
        new_user = User(username=username, password=hashed_pw)
        db.session.add(new_user)
        db.session.commit()
        
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        if user and bcrypt.check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for('dashboard'))
        flash('Login Unsuccessful. Check username and password', 'danger')
    return render_template('login.html')

@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('login'))

# --- CORE FUNCTIONALITY ---

@app.route('/dashboard')
@login_required
def dashboard():
    month = request.args.get('month', datetime.now().month, type=int)
    year = request.args.get('year', datetime.now().year, type=int)

    input_vat = db.session.query(func.sum(Purchase.vat_amount)).filter(
        Purchase.user_id == current_user.id,
        db.extract('month', Purchase.date) == month,
        db.extract('year', Purchase.date) == year
    ).scalar() or 0.0

    output_vat = db.session.query(func.sum(Sale.vat_amount)).filter(
        Sale.user_id == current_user.id,
        db.extract('month', Sale.date) == month,
        db.extract('year', Sale.date) == year
    ).scalar() or 0.0

    net_vat = output_vat - input_vat

    return render_template('dashboard.html', input_vat=input_vat, output_vat=output_vat, net_vat=net_vat, month=month, year=year)

@app.route('/add_record', methods=['GET', 'POST'])
@login_required
def add_record():
    if request.method == 'POST':
        rtype = request.form.get('type')
        item = request.form.get('item_name')
        amount = float(request.form.get('amount'))
        pin = request.form.get('pin')
        inv = request.form.get('invoice_no')
        vat = amount * 0.16 # KRA Rate

        if rtype == 'purchase':
            rec = Purchase(item_name=item, amount_before_vat=amount, vat_amount=vat, supplier_pin=pin, invoice_number=inv, user_id=current_user.id)
        else:
            rec = Sale(item_name=item, amount_before_vat=amount, vat_amount=vat, customer_pin=pin, user_id=current_user.id)
        
        db.session.add(rec)
        db.session.commit()
        flash('Transaction recorded!', 'success')
        return redirect(url_for('dashboard'))
    return render_template('add_record.html')

@app.route('/reports')
@login_required
def reports():
    purchases = Purchase.query.filter_by(user_id=current_user.id).order_by(Purchase.date.desc()).all()
    sales = Sale.query.filter_by(user_id=current_user.id).order_by(Sale.date.desc()).all()
    return render_template('reports.html', purchases=purchases, sales=sales)

# --- DELETE ROUTES ---

@app.route('/delete_sale/<int:id>')
@login_required
def delete_sale(id):
    sale = Sale.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    db.session.delete(sale)
    db.session.commit()
    flash('Sale deleted.', 'info')
    return redirect(url_for('reports'))

@app.route('/delete_purchase/<int:id>')
@login_required
def delete_purchase(id):
    pur = Purchase.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    db.session.delete(pur)
    db.session.commit()
    flash('Purchase deleted.', 'info')
    return redirect(url_for('reports'))

# --- EXPORT ROUTES ---

@app.route('/export_pdf')
@login_required
def export_pdf():
    buffer = BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter

    # --- Header Section ---
    p.setFont("Helvetica-Bold", 16)
    p.drawCentredString(width/2, height - 50, "KENYA REVENUE AUTHORITY")
    p.setFont("Helvetica", 12)
    p.drawCentredString(width/2, height - 70, "VAT3 - MONTHLY TAX RETURN SUMMARY")
    p.line(50, height - 80, width - 50, height - 80)

    # --- User Info ---
    p.setFont("Helvetica-Bold", 10)
    # Use Business Name if available, otherwise fallback to Username
    display_name = current_user.business_name if current_user.business_name else current_user.username
    p.drawString(50, height - 110, f"TAXPAYER: {display_name.upper()}")
    
    # Show KRA PIN if available
    pin_display = current_user.kra_pin if current_user.kra_pin else "NOT SET"
    p.drawString(50, height - 125, f"KRA PIN: {pin_display}")
    
    p.drawString(50, height - 140, f"DATE GENERATED: {datetime.now().strftime('%d-%m-%Y')}")

    # --- VAT3 Summary Box ---
    p.rect(50, height - 250, 500, 100) # Draw the summary box
    p.setFont("Helvetica-Bold", 11)
    p.drawString(60, height - 170, "SECTION")
    p.drawString(400, height - 170, "AMOUNT (KES)")
    p.line(50, height - 175, 550, height - 175)

    # Calculate Totals
    total_sales_vat = sum(s.vat_amount for s in Sale.query.filter_by(user_id=current_user.id).all())
    total_pur_vat = sum(p.vat_amount for p in Purchase.query.filter_by(user_id=current_user.id).all())
    net_payable = total_sales_vat - total_pur_vat

    p.setFont("Helvetica", 10)
    p.drawString(60, height - 195, "Total Output VAT (Sales)")
    p.drawRightString(530, height - 195, f"{total_sales_vat:,.2f}")
    
    p.drawString(60, height - 215, "Total Input VAT (Purchases)")
    p.drawRightString(530, height - 215, f"{total_pur_vat:,.2f}")

    p.line(380, height - 225, 530, height - 225)
    p.setFont("Helvetica-Bold", 11)
    p.drawString(60, height - 240, "NET VAT PAYABLE / (REFUNDABLE)")
    p.drawRightString(530, height - 240, f"{net_payable:,.2f}")

    # --- Footer ---
    p.setFont("Helvetica-Oblique", 8)
    p.drawCentredString(width/2, 30, "This is a computer-generated summary for tax preparation purposes only.")

    p.showPage()
    p.save()
    buffer.seek(0)
    return send_file(buffer, as_attachment=True, download_name="KRA_VAT3_Summary.pdf", mimetype='application/pdf')

import pandas as pd
from io import BytesIO

@app.route('/export_excel')
@login_required
def export_excel():
    # 1. Fetch data from DB
    sales = Sale.query.filter_by(user_id=current_user.id).all()
    purchases = Purchase.query.filter_by(user_id=current_user.id).all()

    # 2. Format Sales Data for KRA (Output VAT)
    sales_list = [{
        'Date': s.date.strftime('%d/%m/%Y'),
        'Customer PIN': s.customer_pin,
        'Description': s.item_name,
        'Taxable Amount (KES)': s.amount_before_vat,
        'VAT Amount (16%)': s.vat_amount
    } for s in sales]

    # 3. Format Purchase Data for KRA (Input VAT)
    purchases_list = [{
        'Date': p.date.strftime('%d/%m/%Y'),
        'Supplier PIN': p.supplier_pin,
        'Invoice Number': p.invoice_number,
        'Description': p.item_name,
        'Taxable Amount (KES)': p.amount_before_vat,
        'VAT Amount (16%)': p.vat_amount
    } for p in purchases]

    # 4. Use Pandas to write to a buffer (in-memory file)
    output = BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        pd.DataFrame(sales_list).to_excel(writer, sheet_name='Sales_Output_VAT', index=False)
        pd.DataFrame(purchases_list).to_excel(writer, sheet_name='Purchases_Input_VAT', index=False)

    output.seek(0)

    return send_file(
        output, 
        as_attachment=True, 
        download_name=f"KRA_VAT_Return_{current_user.username}.xlsx",
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )


@app.route('/settings', methods=['GET', 'POST'])
@login_required
def settings():
    if request.method == 'POST':
        current_user.business_name = request.form.get('business_name')
        current_user.kra_pin = request.form.get('kra_pin')
        db.session.commit()
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('settings'))
    return render_template('settings.html')