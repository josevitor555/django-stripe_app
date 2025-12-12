from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from shop.models import Product
from .cart import Cart
from .forms import CartAddProductForm

@require_POST
def cart_add(request, product_id):
    """
    Adiciona um produto ao carrinho ou atualiza sua quantidade (POST).
    """
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    form = CartAddProductForm(request.POST)

    if form.is_valid():
        cd = form.cleaned_data
        cart.add(
            product=product,
            quantity=cd['quantity'],
            override_quantity=cd['override']
        )
    
    return redirect('cart:cart_detail')


@require_POST
def cart_remove(request, product_id):
    """
    Remove um produto específico do carrinho (POST).
    """
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    cart.remove(product)
    
    return redirect('cart:cart_detail')


def cart_detail(request):
    """
    Exibe o conteúdo do carrinho (GET).
    """
    cart = Cart(request)
    
    # Adiciona o formulário de atualização a cada item do carrinho
    for item in cart:
        item['update_quantity_form'] = CartAddProductForm(
            initial={
                'quantity': item['quantity'],
                'override': True # Força a substituição da quantidade
            }
        )
    return render(request, 'cart/detail.html', {'cart': cart})