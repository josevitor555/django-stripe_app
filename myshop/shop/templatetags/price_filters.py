from django import template
from decimal import Decimal

register = template.Library()

@register.filter
def brl_price(value):
    """
    Converts a USD price to BRL format with R$ symbol
    """
    try:
        # Convert to float if it's not already
        if isinstance(value, str):
            value = float(value)
        elif isinstance(value, Decimal):
            value = float(value)
        
        # Format as BRL with R$ symbol
        return f"R$ {value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    except (ValueError, TypeError):
        # If conversion fails, return the original value
        return value