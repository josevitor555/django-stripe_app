from django.db import models
from django.conf import settings
from shop.models import Product  # Importa o modelo Product do app shop

class Order(models.Model):
    """
    Representa um pedido feito pelo cliente.
    """
    first_name = models.CharField(max_length=50, verbose_name='Primeiro Nome')
    last_name = models.CharField(max_length=50, verbose_name='Sobrenome')
    email = models.EmailField()
    address = models.CharField(max_length=250, verbose_name='Endereço')
    postal_code = models.CharField(max_length=20, verbose_name='Código Postal')
    city = models.CharField(max_length=100, verbose_name='Cidade')
    
    # Campos de controle e status
    created = models.DateTimeField(auto_now_add=True, verbose_name='Criado em')
    updated = models.DateTimeField(auto_now=True, verbose_name='Atualizado em')
    paid = models.BooleanField(default=False, verbose_name='Pago')
    stripe_id = models.CharField(max_length=250, blank=True)

    class Meta:
        ordering = ['-created']
        verbose_name = 'Pedido'
        verbose_name_plural = 'Pedidos'

    def __str__(self):
        return f'Order {self.id}'

    def get_total_cost(self):
        """
        Calcula o custo total de todos os itens neste pedido.
        """
        return sum(item.get_cost() for item in self.items.all())

    def get_stripe_url(self):
        if not self.stripe_id:
            # sem pagamento associado
            return ''
        
        # O _test_ no SECRET_KEY define se é ambiente de teste ou real
        if '_test_' in settings.STRIPE_SECRET_KEY:
            # Caminho do Stripe para pagamentos de teste
            path = '/test/'
        else:
            # Caminho do Stripe para pagamentos reais
            path = '/'
            
        # Retorna o link completo para o Dashboard do Stripe
        return f'https://dashboard.stripe.com{path}payments/{self.stripe_id}'


class OrderItem(models.Model):
    """
    Representa um produto específico dentro de um pedido (Order).
    O preço é fixo para evitar discrepâncias se o preço do produto mudar depois da compra.
    """
    # Chave estrangeira para o pedido pai
    order = models.ForeignKey(Order, 
                              related_name='items', 
                              on_delete=models.CASCADE)
                              
    # Chave estrangeira para o produto do catálogo
    product = models.ForeignKey(Product, 
                                related_name='order_items', 
                                on_delete=models.CASCADE)
                                
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Preço Unitário')
    quantity = models.PositiveIntegerField(default=1, verbose_name='Quantidade')

    class Meta:
        verbose_name = 'Item do Pedido'
        verbose_name_plural = 'Itens do Pedido'

    def __str__(self):
        return str(self.id)

    def get_cost(self):
        """
        Calcula o custo total deste item.
        """
        return self.price * self.quantity