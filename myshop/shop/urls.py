from django.urls import path
from . import views

# Define o namespace da aplicação, útil para referenciar URLs em templates
app_name = 'shop'

urlpatterns = [
    # 1. product_list (Lista todos os produtos)
    # URL: /
    path('', views.product_list, name='product_list'),

    # 2. product_list (Filtra produtos por categoria)
    # URL: /<slug-da-categoria>/
    path('<slug:category_slug>/',
         views.product_list,
         name='product_list_by_category'),

    # 3. product_detail (Exibe detalhes de um produto específico)
    # URL: /<id-do-produto>/<slug-do-produto>/
    path('<int:id>/<slug:slug>/',
         views.product_detail,
         name='product_detail'),
]
