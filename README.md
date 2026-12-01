# Atividade individual 2 — Mensageria

Implementação do **Caminho A da atividade**: uma fila compatível com Amazon SQS usando ElasticMQ local em Docker, um produtor e dois consumidores. O exemplo representa a publicação de guias de transporte para requisições do Rota Vital.

O projeto demonstra:

- publicação de 20 mensagens válidas e uma mensagem inválida;
- processamento de guias pelos consumidores;
- confirmação com `DeleteMessage`;
- divisão das mensagens entre dois consumidores;
- entrega pelo menos uma vez;
- reentrega após o `VisibilityTimeout` quando a mensagem não é confirmada.

## Pré-requisitos

- Docker Desktop ou outro runtime compatível;
- Python 3.12 ou superior;
- `pip`.

Não são necessárias credenciais reais da AWS. O ElasticMQ aceita os valores fictícios usados no projeto.

## 1. Iniciar o ElasticMQ

Na raiz do projeto:

```bash
docker compose up -d
docker compose ps
```

A fila configurada chama-se `guias` e usa `VisibilityTimeout` de **15 segundos**.

## 2. Instalar as dependências e criar a fila

Linux/macOS/Git Bash:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python src/criar_fila.py
```

Windows PowerShell:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python src\criar_fila.py
```

A saída deverá mostrar `Nome: guias` e `VisibilityTimeout: 15 segundos`.

## 3. Publicar as mensagens

O produtor envia, por padrão, as 20 mensagens válidas exigidas no enunciado e mais uma inválida:

```bash
python src/produtor.py
```

As mensagens válidas têm este formato JSON:

```json
{"requisicaoId": "R-001", "hospital": "H-Recife"}
```

A mensagem inválida não possui `requisicaoId` e serve para demonstrar o tratamento de falha:

```json
{"hospital": "H-Recife"}
```

## 4. Executar dois consumidores

Para mostrar a divisão do trabalho sem a mensagem inválida voltar durante a gravação, publique primeiro apenas as 20 mensagens válidas:

```bash
python src/produtor.py --sem-invalida
```

Depois, abra dois terminais, ative o ambiente virtual em ambos e execute:

Terminal A:

```bash
python src/consumidor.py consumidor-1
```

Terminal B:

```bash
python src/consumidor.py consumidor-2
```

Os consumidores recebem mensagens diferentes e imprimem guias como `G-R-001`. Depois do processamento, chamam `DeleteMessage` e exibem `CONFIRMADA/REMOVIDA`. A mensagem inválida gera `FALHA: mensagem sem requisicaoId` e não é apagada. Para obter essa evidência sem atrapalhar a divisão das 20 mensagens, execute `python src/produtor.py` numa etapa separada.

A distribuição exata pode variar, mas uma mensagem disponível não deve ser processada simultaneamente pelos dois consumidores. O importante é mostrar nos logs que ambos retiram mensagens da mesma fila.

## 5. Demonstrar a reentrega

Para uma demonstração isolada, é melhor limpar e recriar a fila ou executar os passos antes dos consumidores consumirem todas as mensagens. Envie uma mensagem válida sem a inválida:

```bash
python src/produtor.py --quantidade 1 --sem-invalida
```

Receba uma mensagem sem confirmá-la:

```bash
python src/consumidor.py consumidor-falha --sem-confirmar --uma
```

Anote o corpo e o `receive_count=1`. Aguarde pelo menos **15 segundos**. Depois execute:

```bash
python src/consumidor.py consumidor-2 --uma
```

O mesmo corpo deverá reaparecer com `receive_count=2`. Desta vez, sem `--sem-confirmar`, ele será apagado com `DeleteMessage`.

## 6. Respostas às perguntas do enunciado

### 1. Por que o consumidor só apaga a mensagem depois de processá-la? O que aconteceria se apagasse antes?

O consumidor apaga a mensagem somente depois de concluir o processamento porque o `DeleteMessage` é a confirmação de que o trabalho terminou. Se apagasse antes e falhasse durante o processamento, a mensagem seria removida e o pedido poderia ficar sem a guia de transporte. Ao apagar depois, uma falha antes da confirmação permite que a mensagem volte após o `VisibilityTimeout`.

### 2. Com dois consumidores, como as mensagens se dividem? A ordem foi mantida?

Os dois consumidores fazem `ReceiveMessage` na mesma fila. O SQS torna temporariamente invisível uma mensagem entregue a um consumidor, então o outro recebe outra mensagem disponível. Assim, o trabalho é dividido entre eles. A ordem não deve ser tratada como garantia neste exemplo: filas padrão do SQS oferecem entrega pelo menos uma vez e não garantem ordenação estrita.

### 3. A fila padrão garante entrega pelo menos uma vez, e a mesma mensagem pode chegar duas vezes. O que isso exige do consumidor?

O consumidor deve aceitar a possibilidade de duplicação. Por isso, o processamento deve ser idempotente: repetir a mesma requisição não pode criar efeitos incorretos ou duplicados. Uma aplicação real pode guardar o `requisicaoId` já processado antes de gerar novamente a guia.

### 4. Explique o visibility timeout e para que serve uma DLQ.

O `VisibilityTimeout` é o período durante o qual uma mensagem recebida fica invisível para outros consumidores. Se o consumidor confirmar dentro desse período, ela é removida. Se falhar ou não confirmar, volta a ficar disponível, como demonstrado no projeto após 15 segundos. Uma DLQ, ou dead-letter queue, recebe mensagens que falharam várias vezes, evitando que uma mensagem inválida fique sendo repetida indefinidamente na fila principal.

### 5. No Rota Vital, qual a diferença entre o hospital emitir uma guia diretamente (síncrono) e passar por uma fila (assíncrono)?

Na comunicação síncrona, o hospital chama o serviço e fica aguardando a resposta. É simples para obter o resultado imediatamente, mas o hospital fica dependente da disponibilidade e do tempo de resposta do serviço. Na comunicação assíncrona, o hospital publica a requisição e pode continuar enquanto um consumidor gera a guia depois. Isso melhora o desacoplamento e a tolerância a indisponibilidades temporárias, mas exige acompanhar o estado do pedido, tratar reentregas e lidar com a resposta posteriormente.

## 7. Evidências e vídeo

A pasta `evidencias/` contém o checklist e o roteiro. Guarde os logs ou capturas reais, por exemplo:

```text
evidencias/01-elasticmq-subido.png
evidencias/02-fila-criada.txt
evidencias/03-produtor-20-validas-1-invalida.txt
evidencias/04-consumidor-1.txt
evidencias/05-consumidor-2.txt
evidencias/06-mensagem-invalida.txt
evidencias/07-reentrega.txt
```

O vídeo deve ter até 3 minutos e mostrar a fila no ar, os dois consumidores dividindo mensagens e a mensagem inválida voltando após o `VisibilityTimeout`.

## 8. Limpeza

```bash
docker compose down -v
```
