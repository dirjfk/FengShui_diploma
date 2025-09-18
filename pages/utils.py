from django.shortcuts import redirect

from .models import Products, Order, OrderProduct, User


class CartForAuthenticatedUser:
    def __init__(self, request, product_id=None, action=None):
        self.user = request.user
        self.request = request
        if product_id is not None and action is not None:
            self.add_or_delete(product_id, action)

    def get_cart_info(self):
        order, created = Order.objects.get_or_create(user=self.user)
        order_products = order.orderproduct_set.all()

        cart_total_price = order.get_cart_total_price
        cart_total_quantity = order.get_cart_total_quantity

        context = {
            'cart_total_price': cart_total_price,
            'cart_total_quantity': cart_total_quantity,
            'order': order,
            'products': order_products
        }
        return context

    def add_or_delete(self, product_id, action):
        order = self.get_cart_info()['order']
        product = Products.objects.get(pk=product_id)
        order, create = OrderProduct.objects.get_or_create(order=order, product=product)

        if action == 'add':
            order.quantity += 1
            order.save()
        else:
            order.quantity -= 1
            if order.quantity <= 0:
                order.delete()
            else:
                order.save()

    def clear(self):
        order = self.get_cart_info()['order']
        order_products = order.orderproduct_set.all()
        for product in order_products:
            product.delete()

        order.save()


def get_cart_data(request):
    cart = CartForAuthenticatedUser(request)
    cart_info = cart.get_cart_info()
    context = {
        'cart_total_price': cart_info['cart_total_price'],
        'cart_total_quantity': cart_info['cart_total_quantity'],
        'order': cart_info['order'],
        'products': cart_info['products']
    }
    return context
