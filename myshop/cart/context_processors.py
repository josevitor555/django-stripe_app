from .cart import Cart

def cart(request):
    """
    Context processor para tornar o objeto Cart disponível em todos os templates.
    """
    return {'cart': Cart(request)}