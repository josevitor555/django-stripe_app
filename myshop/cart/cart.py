from decimal import Decimal
from django.conf import settings
from shop.models import Product  # Assumindo que 'shop' é o app com o modelo Product

class Cart:
    def __init__(self, request):
        """
        Inicializa o carrinho.
        """
        self.session = request.session
        cart = self.session.get(settings.CART_SESSION_ID)
        
        if not cart:
            # Salva um carrinho vazio na sessão
            cart = self.session[settings.CART_SESSION_ID] = {}
            
        self.cart = cart
        
    def add(self, product, quantity=1, override_quantity=False):
        """
        Adiciona um produto ao carrinho ou atualiza sua quantidade.
        """
        product_id = str(product.id)
        
        if product_id not in self.cart:
            # Armazena o preço como string para serialização JSON
            self.cart[product_id] = {
                'quantity': 0,
                'price': str(product.price)
            }
            
        if override_quantity:
            self.cart[product_id]['quantity'] = quantity
        else:
            self.cart[product_id]['quantity'] += quantity
            
        self.save()
        
    def save(self):
        """
        Marca a sessão como 'modificada' para garantir que seja salva.
        """
        self.session.modified = True
        
    def remove(self, product):
        """
        Remove um produto do carrinho.
        """
        product_id = str(product.id)
        if product_id in self.cart:
            del self.cart[product_id]
            self.save()

    def __iter__(self):
        """
        Itera sobre os itens no carrinho e obtém os objetos Product do banco de dados.
        """
        product_ids = self.cart.keys()
        # Filter out any non-digit keys and convert to integers
        product_ids_int = []
        for id_str in product_ids:
            if id_str.isdigit():
                product_ids_int.append(int(id_str))
        
        # Get products from database
        products = Product.objects.filter(id__in=product_ids_int)
        
        # Create a mapping of product id to product object
        product_dict = {product.id: product for product in products}
        
        cart = self.cart.copy()
        for item_key, item_value in cart.items():
            # Only process items with valid numeric IDs
            if item_key.isdigit():
                product_id = int(item_key)
                # Only yield items where we found the product in the database
                if product_id in product_dict:
                    item_value['product'] = product_dict[product_id]
                    item_value['price'] = Decimal(item_value['price'])
                    item_value['total_price'] = Decimal(item_value['price']) * item_value['quantity']
                    yield item_value

    def __len__(self):
        """
        Conta todos os itens no carrinho.
        """
        return sum(item['quantity'] for item in self.cart.values())
        
    def get_total_price(self):
        """
        Calcula o custo total dos itens no carrinho.
        """
        # Converte para string para evitar problemas de formatação em templates antes de usar floatformat
        return sum(Decimal(item['price']) * item['quantity'] for item in self.cart.values())
        
    def clear(self):
        """
        Remove o carrinho da sessão.
        """
        del self.session[settings.CART_SESSION_ID]
        self.save()