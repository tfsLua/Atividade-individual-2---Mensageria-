import os

import boto3
from botocore.exceptions import ClientError

ENDPOINT_URL = os.getenv("SQS_ENDPOINT_URL", "http://localhost:9324")
QUEUE_NAME = os.getenv("QUEUE_NAME", "guias")
REGION = os.getenv("AWS_DEFAULT_REGION", "us-east-1")
VISIBILITY_TIMEOUT = "15"

sqs = boto3.client(
    "sqs",
    endpoint_url=ENDPOINT_URL,
    region_name=REGION,
    aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID", "x"),
    aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY", "x"),
)

try:
    response = sqs.create_queue(
        QueueName=QUEUE_NAME,
        Attributes={
            "VisibilityTimeout": VISIBILITY_TIMEOUT,
            "ReceiveMessageWaitTimeSeconds": "0",
        },
    )
except ClientError as error:
    print(f"Não foi possível criar a fila: {error}")
    raise

queue_url = response["QueueUrl"]
attributes = sqs.get_queue_attributes(
    QueueUrl=queue_url, AttributeNames=["All"]
)["Attributes"]

print(f"Fila pronta: {queue_url}")
print(f"Nome: {QUEUE_NAME}")
print(f"VisibilityTimeout: {attributes.get('VisibilityTimeout')} segundos")
print(
    "ApproximateNumberOfMessages: "
    f"{attributes.get('ApproximateNumberOfMessages', '0')}"
)
