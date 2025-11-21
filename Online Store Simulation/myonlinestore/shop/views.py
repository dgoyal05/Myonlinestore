from urllib import request
from django.contrib import messages
from django.shortcuts import render, get_object_or_404, redirect
from .models import Order, Product, OrderItem, CartItem
from django.contrib.auth.decorators import login_required

# Create your views here.
def product_list(request):
    products = Product.objects.all()
    return render(request, 'shop/product_list.html', {'products': products})


# Add to cart view
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    quantity= int(request.POST.get('quantity', 1))
    cart = request.session.get('cart', {})
    cart[str(product_id)] = cart.get(str(product_id), 0) + quantity
    request.session['cart'] = cart
    messages.success(request, f'Added {quantity} x {product.name} to your cart.')
    return redirect('product_list')

# View cart page

def view_cart(request):
    cart = request.session.get('cart', {})
    cart_items = []
    total = 0

    for product_id, quantity in cart.items():
        try:
            product = Product.objects.get(id=product_id)
            subtotal = product.price * quantity
            total += subtotal
            cart_items.append({
                'product': product,
                'quantity': quantity,
                'subtotal': round(subtotal, 2)
            })
        except Product.DoesNotExist:
            continue  # Skip missing products

    context = {
        'cart_items': cart_items,
        'total': round(total, 2)
    }
    return render(request, 'shop/cart.html', context)

#Update cart 
def update_cart(request):
    cart = request.session.get('cart', {})
    for product_id in cart.keys():
        new_qty = int(request.POST.get(f'quantity_{product_id}', cart[product_id]))
        cart[product_id] = new_qty
    request.session['cart'] = cart
    return redirect('view_cart')

#Checkout view
def checkout(request):
    cart = request.session.get('cart', {})
    if not cart:
        return redirect('view_cart')

    total_price = 0
    for product_id, quantity in cart.items():
        product = Product.objects.get(id=product_id)
        total_price += product.price * quantity

    order = Order.objects.create(user=request.user, total_price=total_price)

    for product_id, quantity in cart.items():
        product = Product.objects.get(id=product_id)
        OrderItem.objects.create(order=order, product=product, quantity=quantity, price=product.price)

    request.session['cart'] = {}  # Clear cart
    return render(request, 'shop/order_confirmation.html', {'order': order})
#Order History View
@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'shop/order_history.html', {'orders': orders})
#Signup View
from .forms import CustomUserCreationForm
def signup(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Account created successfully! Please log in.")
            return redirect('login')
    else:
        form = CustomUserCreationForm()
    return render(request, 'registration/signup.html', {'form': form})
#Search Products View
def search_products(request):
    query = request.GET.get('q', '')
    products = Product.objects.filter(name__icontains=query) if query else []
    return render(request, 'shop/search_results.html', {'products': products, 'query': query})