from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from ..models import Product, Order, db
import os

admin_bp = Blueprint('admin_bp', __name__, url_prefix='/admin')

@admin_bp.before_request
@login_required
def admin_required():
    if not current_user.is_admin:
        flash('สำหรับผู้ดูแลระบบเท่านั้น', 'danger')
        return redirect(url_for('main.index'))

@admin_bp.route('/dashboard')
def dashboard():
    products = Product.query.all()
    orders = Order.query.order_by(Order.created_at.desc()).all()
    return render_template('admin/dashboard.html', products=products, orders=orders)

@admin_bp.route('/add_product', methods=['GET', 'POST'])
def add_product():
    if request.method == 'POST':
        name = request.form.get('name')
        description = request.form.get('description')
        price = float(request.form.get('price'))
        is_recommended = 'is_recommended' in request.form
        
        image = request.files.get('image')
        image_filename = None
        if image:
            filename = secure_filename(image.filename)
            # Ensure folder exists
            upload_folder = os.path.join(current_app.root_path, 'static/images')
            os.makedirs(upload_folder, exist_ok=True)
            image.save(os.path.join(upload_folder, filename))
            image_filename = filename
            
        new_product = Product(
            name=name,
            description=description,
            price=price,
            image_filename=image_filename,
            is_recommended=is_recommended
        )
        db.session.add(new_product)
        db.session.commit()
        flash('เพิ่มสินค้าเรียบร้อย', 'success')
        return redirect(url_for('admin_bp.dashboard'))
        
    return render_template('admin/add_product.html')

@admin_bp.route('/delete_product/<int:product_id>')
def delete_product(product_id):
    product = Product.query.get_or_404(product_id)
    db.session.delete(product)
    db.session.commit()
    flash('ลบสินค้าเรียบร้อย', 'success')
    return redirect(url_for('admin_bp.dashboard'))

@admin_bp.route('/order_details/<int:order_id>')
def order_details(order_id):
    order = Order.query.get_or_404(order_id)
    return render_template('admin/order_details.html', order=order)

@admin_bp.route('/update_order_status/<int:order_id>/<string:action>')
def update_order_status(order_id, action):
    order = Order.query.get_or_404(order_id)
    if action == 'approve':
        order.status = 'Paid (Approved)'
        flash(f'อนุมัติคำสั่งซื้อ #{order.id} แล้ว', 'success')
    elif action == 'reject':
        order.status = 'Payment Rejected'
        flash(f'ปฏิเสธการชำระเงินคำสั่งซื้อ #{order.id} แล้ว', 'warning')
    
    db.session.commit()
    return redirect(url_for('admin_bp.order_details', order_id=order.id))
