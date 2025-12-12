# Configuração do Celery para o Projeto MyShop

## Estrutura de Arquivos Criada

1. `myshop/celery.py` - Configuração principal do Celery
2. `myshop/__init__.py` - Inicialização do Celery com Django

## Configurações Adicionadas ao settings.py

```python
# Configurações do Celery
# Usando RabbitMQ como broker (requer Docker com RabbitMQ em execução)
CELERY_BROKER_URL = 'amqp://guest:guest@localhost:5679//'
CELERY_RESULT_BACKEND = 'rpc://'
```

## Como Executar o Celery com RabbitMQ (Recomendado)

Para testar as tarefas assíncronas em desenvolvimento com RabbitMQ:

1. **Iniciar o RabbitMQ com Docker**:
   ```bash
   docker run -d -p 5672:5672 -p 15672:15672 rabbitmq:management
   ```

2. **Iniciar o worker do Celery** (em um terminal separado):
   ```bash
   cd myshop
   celery -A myshop worker --loglevel=info
   ```

3. **(Opcional) Iniciar o Flower para monitoramento**:
   ```bash
   celery -A myshop flower
   ```

4. **Executar o servidor Django** (em outro terminal):
   ```bash
   python manage.py runserver
   ```

## Configuração Alternativa para Desenvolvimento Local Simples

Se você não quiser usar Docker/RabbitMQ, pode usar a configuração em memória:

```python
# Configurações do Celery para desenvolvimento simples
CELERY_BROKER_URL = 'memory://'
CELERY_RESULT_BACKEND = 'cache+memory://'
```

## Testando a Tarefa Assíncrona

Quando um pedido for criado, a tarefa `order_created` será executada automaticamente para enviar um e-mail de confirmação.