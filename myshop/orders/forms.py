from django import forms
from .models import Order

class OrderCreateForm(forms.ModelForm):
    """
    Formulário baseado no modelo Order para coletar os dados do cliente.
    """
    class Meta:
        model = Order
        # Campos que o cliente preencherá
        fields = ['first_name', 'last_name', 'email', 'address', 
                  'postal_code', 'city']