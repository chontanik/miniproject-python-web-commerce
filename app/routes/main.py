from flask import Blueprint, render_template, request, session, redirect, url_for, flash, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from ..models import Product, Order, OrderItem, db
import os

main = Blueprint('main', __name__)

@main.route('/')
def index():
    # Recommended products
    recommended_products = Product.query.filter_by(is_recommended=True).limit(6).all()
    return render_template('index.html', recommended_products=recommended_products)

@main.route('/products')
def products():
    all_products = Product.query.all()
    return render_template('products.html', products=all_products)

@main.route('/product/<int:product_id>')
def product_detail(product_id):
    product = Product.query.get_or_404(product_id)
    return render_template('product_detail.html', product=product)

@main.route('/cart')
def cart():
    cart = session.get('cart', {})
    cart_items = []
    total_price = 0
    
    for product_id, quantity in cart.items():
        product = Product.query.get(product_id)
        if product:
            total = product.price * quantity
            total_price += total
            cart_items.append({'product': product, 'quantity': quantity, 'total': total})
            
    return render_template('cart.html', cart_items=cart_items, total_price=total_price)

@main.route('/add_to_cart/<int:product_id>', methods=['GET', 'POST'])
def add_to_cart(product_id):
    cart = session.get('cart', {})
    quantity = 1
    
    if request.method == 'POST':
        quantity = int(request.form.get('quantity', 1))
    
    cart[str(product_id)] = cart.get(str(product_id), 0) + quantity
    session['cart'] = cart
    flash(f'เพิ่มสินค้าลงตะกร้า {quantity} ชิ้นแล้ว', 'success')
    return redirect(request.referrer or url_for('main.products'))

@main.route('/remove_from_cart/<int:product_id>')
def remove_from_cart(product_id):
    cart = session.get('cart', {})
    if str(product_id) in cart:
        del cart[str(product_id)]
        session['cart'] = cart
        flash('ลบสินค้าออกจากตะกร้าแล้ว', 'info')
    return redirect(url_for('main.cart'))

@main.route('/checkout', methods=['GET', 'POST'])
@login_required
def checkout():
    cart = session.get('cart', {})
    if not cart:
        flash('ตะกร้าสินค้าว่างเปล่า', 'warning')
        return redirect(url_for('main.products'))
        
    total_price = 0
    items_to_create = []
    
    # Calculate total and prepare items
    for product_id, quantity in cart.items():
        product = Product.query.get(product_id)
        if product:
            total_price += product.price * quantity
            items_to_create.append((product, quantity))
    
    if request.method == 'POST':
        # Payment simulation: assume success
        payment_info = request.form.get('payment_info', '')
        
        slip_file = request.files.get('slip')
        payment_slip_filename = None
        
        if slip_file:
            filename = secure_filename(slip_file.filename)
            upload_folder = os.path.join(current_app.root_path, 'static/slips')
            os.makedirs(upload_folder, exist_ok=True)
            slip_file.save(os.path.join(upload_folder, filename))
            payment_slip_filename = filename

        new_order = Order(
            user_id=current_user.id,
            total_price=total_price,
            status='Paid (Pending Verification)',
            payment_info=payment_info,
            payment_slip=payment_slip_filename
        )
        db.session.add(new_order)
        db.session.commit()
        
        for product, quantity in items_to_create:
            order_item = OrderItem(
                order_id=new_order.id,
                product_id=product.id,
                product_name=product.name,
                quantity=quantity,
                price=product.price
            )
            db.session.add(order_item)
            
        db.session.commit()
        session['cart'] = {} # Clear cart
        flash('การสั่งซื้อสำเร็จ!', 'success')
        return redirect(url_for('main.index'))
        
    return render_template('checkout.html', total_price=total_price)
