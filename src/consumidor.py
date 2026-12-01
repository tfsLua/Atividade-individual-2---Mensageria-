import argparse
import json
import os
import time

import boto3

ENDPOINT_URL = os.getenv("SQS_ENDPOINT_URL", "http://localhost:9324")
QUEUE_NAME = os.getenv("QUEUE_NAME", "guias")
REGION = os.getenv("AWS_DEFAULT_REGION", "us-east-1")

sqs = boto3.client(
    "sqs",
    endpoint_url=ENDPOINT_URL,
    region_name=REGION,
    aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID", "x"),
    aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY", "x"),
)

parser = argparse.ArgumentParser(description="Consumidor de guias do Rota Vital")
parser.add_argument("nome", help="nome exibido nos logs, por exemplo consumidor-1")
parser.add_argument(
    "--sem-confirmar",
    action="store_true",
    help="processa, mas não chama DeleteMessage",
)
parser.add_argument("--uma", action="store_true", help="processa apenas uma mensagem")
parser.add_argument(
    "--espera",
    type=int,
    default=2,
    help="segundos simulados de processamento",
)
args = parser.parse_args()

queue_url = sqs.get_queue_url(QueueName=QUEUE_NAME)["QueueUrl"]
print(f"[{args.nome}] iniciado; sem_confirmar={args.sem_confirmar}", flush=True)

while True:
    response = sqs.receive_message(
        QueueUrl=queue_url,
        MaxNumberOfMessages=1,
        WaitTimeSeconds=1,
        MessageSystemAttributeNames=["ApproximateReceiveCount"],
    )
    messages = response.get("Messages", [])
    if not messages:
        print(f"[{args.nome}] fila vazia; encerrando", flush=True)
        break

    message = messages[0]
    receive_count = message.get("Attributes", {}).get("ApproximateReceiveCount", "?")
    print(
        f"[{args.nome}] RECEBIDA message_id={message['MessageId']} "
        f"receive_count={receive_count} corpo={message['Body']}",
        flush=True,
    )

    try:
        pedido = json.loads(message["Body"])
        requisicao_id = pedido.get("requisicaoId")
        if not requisicao_id:
            raise ValueError("mensagem sem requisicaoId")

        print(
            f"[{args.nome}] PROCESSANDO guia G-{requisicao_id} "
            f"hospital={pedido.get('hospital')}",
            flush=True,
        )
        time.sleep(args.espera)

        if args.sem_confirmar:
            print(
                f"[{args.nome}] NÃO CONFIRMADA; "
                "DeleteMessage não executado",
                flush=True,
            )
        else:
            sqs.delete_message(
                QueueUrl=queue_url, ReceiptHandle=message["ReceiptHandle"]
            )
            print(
                f"[{args.nome}] CONFIRMADA/REMOVIDA "
                f"message_id={message['MessageId']}",
                flush=True,
            )
    except (json.JSONDecodeError, TypeError, ValueError) as error:
        print(
            f"[{args.nome}] FALHA: {error}; mensagem não apagada "
            "e poderá voltar após o VisibilityTimeout",
            flush=True,
        )

    if args.uma:
        print(f"[{args.nome}] modo --uma: encerrando", flush=True)
        break
