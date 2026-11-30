from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import redirect, render

from cart.cart import Cart
from shop.models import Product
from .forms import OrderCreateForm
from .models import Order, OrderItem


@login_required
def order_create(request):
    cart = Cart(request)
    if len(cart) == 0:
        return redirect('cart:cart_detail')

    if request.method == 'POST':
        form = OrderCreateForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                items = list(cart)
                # Блокуємо рядки товарів і перевіряємо залишок ДО створення замовлення
                products = {
                    p.id: p for p in Product.objects.select_for_update()
                    .filter(id__in=[i['product'].id for i in items])
                }
                for item in items:
                    product = products[item['product'].id]
                    if product.stock < item['quantity']:
                        messages.error(request, f'Недостатньо «{product.title}» на складі (є {product.stock}).')
                        return redirect('cart:cart_detail')

                order = Order.objects.create(user=request.user)
                address = form.save(commit=False)  # раніше адреса взагалі не зберігалась
                address.order = order
                address.save()

                for item in items:
                    product = products[item['product'].id]
                    product.stock -= item['quantity']
                    product.save(update_fields=['stock'])
                    OrderItem.objects.create(
                        order=order, product=product,
                        price=item['price'], quantity=item['quantity'],
                    )

            cart.clear()
            return render(request, 'orders/order/created.html', {'order': order})
    else:
        user = request.user
        form = OrderCreateForm(initial={
            'full_name': f'{user.first_name} {user.last_name}'.strip(),
            'email': user.email,
            'phone': user.phone or '',
        })

    return render(request, 'orders/order/create.html', {'cart': cart, 'form': form})
