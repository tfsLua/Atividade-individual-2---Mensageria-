# Checklist de evidências da atividade

Substitua os itens por capturas de ecrã ou ficheiros de log reais após executar o projeto. A rubrica informa que item sem evidência não pontua.

- [ ] Docker mostra o ElasticMQ em execução.
- [ ] `criar_fila.py` mostra a fila `guias` criada com `VisibilityTimeout: 15 segundos`.
- [ ] O produtor mostra 20 mensagens válidas em JSON, com `requisicaoId` e `hospital`.
- [ ] O produtor mostra uma mensagem inválida sem `requisicaoId`.
- [ ] O consumidor 1 mostra uma guia processada e confirmada.
- [ ] O consumidor 2 mostra outras guias processadas e confirmadas.
- [ ] Os logs mostram a divisão do trabalho entre os dois consumidores.
- [ ] A mensagem inválida produz `FALHA: mensagem sem requisicaoId`.
- [ ] Um consumidor executado com `--sem-confirmar --uma` mostra a mensagem sem `DeleteMessage`.
- [ ] Após aguardar 15 segundos, a mesma mensagem reaparece com `receive_count=2`.
- [ ] A segunda entrega é confirmada e removida.
- [ ] O README contém as cinco respostas solicitadas no PDF.

## Sugestão de ficheiros

```text
01-elasticmq-subido.png
02-fila-criada.txt
03-produtor-20-validas-1-invalida.txt
04-consumidor-1.txt
05-consumidor-2.txt
06-mensagem-invalida.txt
07-reentrega.txt
08-confirmacao-final.txt
```

Não inclua credenciais reais. O projeto usa apenas credenciais fictícias locais.
