def cart_count(request):
    cart = request.session.get('cart', {})
    total_items = sum(cart.values())  # Sum of all quantities
    return {'cart_count': total_items}