# Relatório de Requisitos Funcionais - Sistema de Pagamento

## Visão Geral

Este documento apresenta os requisitos funcionais do sistema de pagamento do e-commerce Django-Stripe, com foco especial na implementação atual e nas limitações relacionadas ao PIX.

## Requisitos Funcionais Atuais

### 1. Processamento de Pedidos
- O sistema permite que clientes adicionem produtos ao carrinho
- Os pedidos são criados com informações básicas do cliente (nome, sobrenome, e-mail, endereço, código postal, cidade)
- Cada pedido contém itens com preço unitário e quantidade
- O sistema calcula automaticamente o custo total do pedido

### 2. Integração com Stripe
- O sistema utiliza a API do Stripe para processar pagamentos
- Atualmente configurado para aceitar apenas pagamentos por cartão de crédito/débito
- Configurado para operar em Real Brasileiro (BRL)
- O sistema mantém o status de pagamento (pago/não pago)
- Cada pedido tem um ID do Stripe associado para rastreamento

### 3. Fluxo de Pagamento
- O cliente é redirecionado para a página de checkout do Stripe
- Após o pagamento bem-sucedido, o sistema atualiza o status do pedido
- Uma notificação por e-mail é enviada ao cliente após o pagamento

### 4. Webhooks
- O sistema implementa webhooks do Stripe para receber notificações de pagamento
- Quando um pagamento é confirmado, o status do pedido é atualizado automaticamente
- Tarefas assíncronas são acionadas para processamento adicional

## Limitações e Restrições - PIX

### Situação Atual
- O sistema foi projetado para suportar PIX, mas atualmente está desabilitado
- No arquivo `payment/views.py`, a linha `'payment_method_types': ['card', 'pix']` está comentada
- Atualmente, apenas pagamentos por cartão são permitidos: `'payment_method_types': ['card']`

### Motivo da Limitação
Conforme solicitado, o PIX não pode ser habilitado devido às seguintes razões:

1. **Requisitos de Cadastro Empresarial**
   - Para habilitar o PIX na conta Stripe, é necessário:
     - Cadastro como empresa (PJ)
     - Documentação legal completa
     - Conformidade fiscal e tributária

2. **Requisitos de Pessoa em Adimplência**
   - A conta do comerciante deve estar em dia com obrigações financeiras
   - Nenhuma pendência com órgãos reguladores
   - Histórico de transações positivo

3. **Realização de Primeiras Vendas**
   - É necessário ter um histórico mínimo de vendas realizadas
   - O Stripe exige um volume mínimo de transações para habilitar métodos de pagamento adicionais
   - Pode ser necessário um período de carência após a criação da conta

## Recomendações

### Para Habilitar PIX Futuramente
1. **Cumprir Requisitos Legais**
   - Registrar a empresa formalmente
   - Obter CNPJ e demais documentos necessários
   - Verificar conformidade fiscal e tributária

2. **Estabelecer Histórico de Vendas**
   - Processar um volume mínimo de vendas com cartão de crédito/débito
   - Manter um histórico consistente de transações bem-sucedidas
   - Aguardar o período necessário conforme políticas do Stripe

3. **Modificações no Código**
   - Quando os requisitos forem cumpridos, descomentar as linhas relevantes no arquivo `payment/views.py`:
     ```python
     # Card and Pix Payments
     'payment_method_types': ['card', 'pix'],
     
     # Expiration Time = 24 Hours (1 Day)
     'payment_method_options': {
         'pix': {'expires_after_seconds': 86400}
     },
     ```

## Considerações Técnicas

### Segurança
- O sistema utiliza tokens seguros do Stripe para processar pagamentos
- Webhooks são protegidos com verificação de assinatura
- Dados sensíveis de pagamento não são armazenados localmente

### Internacionalização
- O sistema está configurado para operar em Real Brasileiro (BRL)
- Linguagem padrão configurada como português brasileiro
- Fuso horário configurado como America/Sao_Paulo

## Conclusão

O sistema atualmente atende aos requisitos mínimos para processamento de pagamentos com cartão de crédito/débito via Stripe. A funcionalidade de PIX está implementada no código (mas desabilitada) e poderá ser ativada assim que os requisitos comerciais e legais forem cumpridos.

O código está preparado para suportar o PIX com mínimas alterações quando os critérios de elegibilidade forem atendidos.