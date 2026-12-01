# Roteiro do vídeo — máximo de 3 minutos

## 0:00–0:25 — Contexto e fila

Mostrar o repositório e dizer: “Este projeto usa o Caminho A do enunciado, com ElasticMQ em Docker. A fila chama-se `guias` e está configurada com VisibilityTimeout de 15 segundos.” Mostrar:

```bash
docker compose up -d
python src/criar_fila.py
```

## 0:25–0:55 — Produtor

Executar:

```bash
python src/produtor.py --sem-invalida
```

Mostrar rapidamente que foram publicadas 20 mensagens válidas em JSON. Depois da divisão do trabalho, publicar a mensagem inválida com `python src/produtor.py` ou usar uma execução separada para mostrar o seu tratamento.

## 0:55–1:35 — Dois consumidores e confirmação

Abrir dois terminais e executar:

```bash
python src/consumidor.py consumidor-1
python src/consumidor.py consumidor-2
```

Mostrar que os consumidores recebem guias diferentes, por exemplo `G-R-001` e `G-R-002`, e que aparece `CONFIRMADA/REMOVIDA` após o processamento. Explicar que `DeleteMessage` é a confirmação.

## 1:35–2:05 — Mensagem inválida

Mostrar no log `FALHA: mensagem sem requisicaoId`. Explicar que a mensagem não é apagada, podendo ser reentregue. Não é necessário esperar a mensagem inválida repetir nesta parte se o tempo for curto.

## 2:05–2:45 — Reentrega

Publicar uma mensagem isolada e executar:

```bash
python src/produtor.py --quantidade 1 --sem-invalida
python src/consumidor.py consumidor-falha --sem-confirmar --uma
```

Mostrar `receive_count=1` e `NÃO CONFIRMADA`. Aguardar 15 segundos. Executar um consumidor novamente e mostrar o mesmo corpo com `receive_count=2`.

## 2:45–3:00 — Conclusão

Mostrar `CONFIRMADA/REMOVIDA` na segunda entrega e dizer: “A demonstração comprovou publicação, processamento, confirmação, divisão entre consumidores, entrega pelo menos uma vez e reentrega após o visibility timeout.”
