from celery import shared_task
from django.core.mail import send_mail
from django.core.mail import EmailMessage
from django.template.loader import render_to_string
from django.conf import settings
from .models import Order
import logging

# Configurar logger
logger = logging.getLogger(__name__)

@shared_task
def order_created(order_id):
    """
    Task to send an e-mail notification when an order is
    successfully created.
    """
    order = Order.objects.get(id=order_id)
    subject = f'Order nr. {order.id}'
    message = (
        f'Dear {order.first_name},\n\n'
        f'You have successfully placed an order.'
        f'Your order ID is {order.id}.'
    )
    mail_sent = send_mail(
        subject, message, 'admin@myshop.com', [order.email]
    )
    
    return mail_sent

@shared_task
def payment_completed(order_id):
    """
    Task to send an email notification when a payment is completed.
    """
    try:
        order = Order.objects.get(id=order_id)
        
        # CORREÇÃO: Usar .get_total_cost() com parênteses
        total_cost = order.get_total_cost() 

        # Create invoice email
        subject = f'My Shop - Invoice nr. {order.id}'
        message = (
            f'Dear {order.first_name},\n\n'
            f'Thank you for your purchase. Your payment has been processed successfully.\n\n'
            f'Order ID: {order.id}\n'
            f'Total amount: R${total_cost:.2f}\n\n'  # Valor já formatado em reais
            f'Best regards,\n'
            f'My Shop Team'
        )
        
        email = EmailMessage(
            subject,
            message,
            'admin@myshop.com',
            [order.email]
        )
        
        # Send email
        email.send()
        # Seu pedido AGORA ESTÁ MARCADO COMO PAGO, se a view stripe_webhook estiver correta
        logger.info(f"Invoice email sent for order {order_id}")
        
    except Order.DoesNotExist:
        # Tratamento de erro aprimorado com logging
        logger.error(f"Order with ID {order_id} not found.")
        # Não levante o erro ('raise') aqui para evitar o crash do Worker
    except Exception as e:
        # Se houver outro erro (ex: e-mail), loga e o CeleryWorker não deve travar
        logger.error(f"Failed to process payment_completed for order {order_id}: {str(e)}")
        # Não levante o erro ('raise') aqui para evitar o crash do Worker