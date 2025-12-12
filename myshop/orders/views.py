from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.admin.views.decorators import staff_member_required
from django.template.loader import render_to_string
from django.http import HttpResponse
from django.conf import settings
from .models import Order, OrderItem
from .forms import OrderCreateForm
from cart.cart import Cart  # Importa a classe Cart do seu app cart
from .tasks import order_created
import logging

# Configurar logger
logger = logging.getLogger(__name__)

@staff_member_required
def admin_order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    return render(request,
                  'admin/orders/order/detail.html',
                  {'order': order})

@staff_member_required
def admin_order_pdf(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    
    # Gerar uma resposta HTML simples em vez de PDF devido a problemas de compatibilidade
    html_content = f"""
    <html>
    <head>
        <title>Order {order.id} - Invoice</title>
        <style>
            body {{ font-family: Arial, sans-serif; }}
            table {{ border-collapse: collapse; width: 100%; }}
            th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
            th {{ background-color: #f2f2f2; }}
        </style>
    </head>
    <body>
        <h1>Invoice - Order #{order.id}</h1>
        <p><strong>Date:</strong> {order.created}</p>
        <p><strong>Customer:</strong> {order.first_name} {order.last_name}</p>
        <p><strong>Email:</strong> {order.email}</p>
        <p><strong>Address:</strong> {order.address}, {order.postal_code} {order.city}</p>
        <p><strong>Status:</strong> {'Paid' if order.paid else 'Pending'}</p>
        
        <h2>Items</h2>
        <table>
            <thead>
                <tr>
                    <th>Product</th>
                    <th>Price</th>
                    <th>Quantity</th>
                    <th>Total</th>
                </tr>
            </thead>
            <tbody>
    """
    
    total = 0
    for item in order.items.all():
        item_total = item.price * item.quantity
        total += item_total
        html_content += f"""
                <tr>
                    <td>{item.product.name}</td>
                    <td>R${item.price}</td>
                    <td>{item.quantity}</td>
                    <td>R${item_total}</td>
                </tr>
        """
    
    html_content += f"""
            </tbody>
            <tfoot>
                <tr>
                    <td colspan="3"><strong>Total</strong></td>
                    <td><strong>R${total}</strong></td>
                </tr>
            </tfoot>
        </table>
    </body>
    </html>
    """
    
    response = HttpResponse(html_content, content_type='text/html')
    response['Content-Disposition'] = f'attachment; filename=order_{order.id}.html'
    return response

def order_create(request):
    """
    Processa o checkout: valida o formulário e cria os objetos Order e OrderItem.
    """
    cart = Cart(request)
    
    if request.method == 'POST':
        form = OrderCreateForm(request.POST)
        
        if form.is_valid():
            # 1. Cria o objeto Order (Pedido)
            order = form.save() 
            
            # 2. Cria os objetos OrderItem (Itens do Pedido)
            for item in cart:
                OrderItem.objects.create(
                    order=order,
                    product=item['product'],
                    price=item['price'],
                    quantity=item['quantity']
                )
            
            # 3. Limpa o carrinho
            cart.clear()
            
            # launch asynchronous task
            order_created.delay(order.id)
            
            # set the order in the session
            request.session['order_id'] = order.id
            
            # redirect for payment
            return redirect('payment:process')
    else:
        # Requisição GET: exibe o formulário de criação do pedido
        form = OrderCreateForm()
        
    return render(request, 
                  'orders/order/create.html', 
                  {'cart': cart, 'form': form})