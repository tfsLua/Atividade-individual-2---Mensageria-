import argparse
import json
import os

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

parser = argparse.ArgumentParser(description="Produtor de guias do Rota Vital")
parser.add_argument(
    "--quantidade",
    type=int,
    default=20,
    help="quantidade de mensagens válidas (padrão: 20)",
)
parser.add_argument(
    "--sem-invalida",
    action="store_true",
    help="não envia a mensagem inválida",
)
args = parser.parse_args()

queue_url = sqs.get_queue_url(QueueName=QUEUE_NAME)["QueueUrl"]

for number in range(1, args.quantidade + 1):
    pedido = {
        "requisicaoId": f"R-{number:03d}",
        "hospital": "H-Recife" if number % 2 else "H-Olinda",
    }
    body = json.dumps(pedido, ensure_ascii=False)
    response = sqs.send_message(QueueUrl=queue_url, MessageBody=body)
    print(
        f"ENVIADA válida {number:02d}/20 "
        f"id={response['MessageId']} corpo={body}",
        flush=True,
    )

if not args.sem_invalida:
    invalid_body = json.dumps({"hospital": "H-Recife"}, ensure_ascii=False)
    response = sqs.send_message(QueueUrl=queue_url, MessageBody=invalid_body)
    print(
        f"ENVIADA inválida id={response['MessageId']} "
        f"corpo={invalid_body}",
        flush=True,
    )

print(
    f"Total publicado: {args.quantidade} válidas "
    f"+ {0 if args.sem_invalida else 1} inválida"
)
