from django.test import TestCase
from django.urls import reverse
from .models import Category, Product

class ShopTestCase(TestCase):
    def setUp(self):
        # Criar uma categoria para os produtos
        self.category = Category.objects.create(
            name='Test Category',
            slug='test-category'
        )
        
        # Criar um produto para os testes
        self.product = Product.objects.create(
            category=self.category,
            name='Test Product',
            slug='test-product',
            price=10.00
        )
    
    def test_product_detail_page(self):
        """Testa se a página de detalhes do produto é exibida corretamente"""
        response = self.client.get(
            reverse('shop:product_detail', args=[self.product.id, self.product.slug])
        )
        
        # Verificar se a página foi carregada corretamente
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test Product')
        self.assertContains(response, '10.00')
        
        # Verificar se o formulário do carrinho está presente
        self.assertContains(response, 'Adicionar ao carrinho')
    
    def test_product_list_page(self):
        """Testa se a página de listagem de produtos é exibida corretamente"""
        response = self.client.get(reverse('shop:product_list'))
        
        # Verificar se a página foi carregada corretamente
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test Product')
    
    def test_product_detail_add_to_cart(self):
        """Testa a adição de um produto ao carrinho pela página de detalhes"""
        # Adicionar produto ao carrinho via POST
        response = self.client.post(
            reverse('cart:cart_add', args=[self.product.id]),
            {'quantity': 1, 'override': False}
        )
        
        # Verificar se o redirecionamento ocorreu corretamente
        self.assertEqual(response.status_code, 302)
        
        # Verificar se o usuário foi redirecionado para a página do carrinho
        self.assertRedirects(response, reverse('cart:cart_detail'))