from django.test import TestCase
from django.contrib.auth.models import User
from django.shortcuts import reverse
from shop.models import Category, Product
from .cart import Cart

class CartTestCase(TestCase):
    def setUp(self):
        # Criar um usuário para os testes
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        
        # Criar uma categoria para os produtos
        self.category = Category.objects.create(
            name='Test Category',
            slug='test-category'
        )
        
        # Criar produtos para os testes
        self.product1 = Product.objects.create(
            category=self.category,
            name='Test Product 1',
            slug='test-product-1',
            price=10.00
        )
        
        self.product2 = Product.objects.create(
            category=self.category,
            name='Test Product 2',
            slug='test-product-2',
            price=20.00
        )
    
    def test_cart_add_product(self):
        """Testa a adição de um produto ao carrinho"""
        # Criar uma sessão para o teste
        session = self.client.session
        session.save()
        
        # Adicionar produto ao carrinho via POST
        response = self.client.post(
            reverse('cart:cart_add', args=[self.product1.id]),
            {'quantity': 2, 'override': False}
        )
        
        # Verificar se o redirecionamento ocorreu corretamente
        self.assertEqual(response.status_code, 302)
        
        # Verificar se o produto foi adicionado ao carrinho
        cart = Cart(self.client.session)
        self.assertEqual(cart.get_total_price(), 20.00)  # 2 * 10.00
        self.assertEqual(len(cart), 2)
    
    def test_cart_remove_product(self):
        """Testa a remoção de um produto do carrinho"""
        # Primeiro adicionar um produto
        self.client.post(
            reverse('cart:cart_add', args=[self.product1.id]),
            {'quantity': 1, 'override': False}
        )
        
        # Depois remover o produto
        response = self.client.post(
            reverse('cart:cart_remove', args=[self.product1.id])
        )
        
        # Verificar se o redirecionamento ocorreu corretamente
        self.assertEqual(response.status_code, 302)
        
        # Verificar se o carrinho está vazio
        cart = Cart(self.client.session)
        self.assertEqual(len(cart), 0)
    
    def test_cart_update_quantity(self):
        """Testa a atualização da quantidade de um produto no carrinho"""
        # Adicionar produto ao carrinho
        self.client.post(
            reverse('cart:cart_add', args=[self.product1.id]),
            {'quantity': 1, 'override': False}
        )
        
        # Atualizar a quantidade do produto
        response = self.client.post(
            reverse('cart:cart_add', args=[self.product1.id]),
            {'quantity': 5, 'override': True}  # override=True para substituir
        )
        
        # Verificar se o redirecionamento ocorreu corretamente
        self.assertEqual(response.status_code, 302)
        
        # Verificar se a quantidade foi atualizada corretamente
        cart = Cart(self.client.session)
        self.assertEqual(cart.get_total_price(), 50.00)  # 5 * 10.00
        self.assertEqual(len(cart), 5)
    
    def test_cart_detail_view(self):
        """Testa a view de detalhes do carrinho"""
        # Adicionar produtos ao carrinho
        self.client.post(
            reverse('cart:cart_add', args=[self.product1.id]),
            {'quantity': 1, 'override': False}
        )
        
        self.client.post(
            reverse('cart:cart_add', args=[self.product2.id]),
            {'quantity': 2, 'override': False}
        )
        
        # Acessar a página de detalhes do carrinho
        response = self.client.get(reverse('cart:cart_detail'))
        
        # Verificar se a página foi carregada corretamente
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test Product 1')
        self.assertContains(response, 'Test Product 2')
        self.assertContains(response, '50.00')  # Preço total: 1*10.00 + 2*20.00
    
    def test_cart_clear(self):
        """Testa a limpeza completa do carrinho"""
        # Adicionar produtos ao carrinho
        self.client.post(
            reverse('cart:cart_add', args=[self.product1.id]),
            {'quantity': 1, 'override': False}
        )
        
        # Limpar o carrinho
        cart = Cart(self.client.session)
        cart.clear()
        
        # Verificar se o carrinho está vazio
        self.assertEqual(len(cart), 0)
        self.assertEqual(cart.get_total_price(), 0)