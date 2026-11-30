import json
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

import pika

RABBITMQ_HOST = "localhost"
EXCHANGE = "freshcart-orders"
QUEUE = "freshcart-stream-queue"
LANDING_DIR = Path("elt/data/bronze/stream")
COLLECTION_SECONDS = 60


def main():
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(host=RABBITMQ_HOST)
    )
    channel = connection.channel()

    channel.exchange_declare(
        exchange=EXCHANGE,
        exchange_type="direct",
        durable=True,
    )

    channel.queue_declare(queue=QUEUE, durable=True)
    channel.queue_bind(
        exchange=EXCHANGE,
        queue=QUEUE,
        routing_key="web",
    )

    messages = []
    start_time = time.monotonic()

    print(f"Collecting FreshCart orders for {COLLECTION_SECONDS} seconds...")

    try:
        while time.monotonic() - start_time < COLLECTION_SECONDS:
            method, properties, body = channel.basic_get(
                queue=QUEUE,
                auto_ack=False,
            )

            if method is None:
                time.sleep(0.5)
                continue

            try:
                order = json.loads(body.decode("utf-8"))
                messages.append(order)
                channel.basic_ack(delivery_tag=method.delivery_tag)
                print(f"Collected: {order.get('order_id')}")

            except (json.JSONDecodeError, UnicodeDecodeError) as error:
                print(f"Invalid message; rejecting it: {error}")
                channel.basic_nack(
                    delivery_tag=method.delivery_tag,
                    requeue=False,
                )

    finally:
        if connection.is_open:
            connection.close()

    if not messages:
        print("No messages collected. No landing file created.")
        return

    run_id = f"stream_{datetime.now(timezone.utc):%Y%m%dT%H%M%S}_{uuid.uuid4().hex[:6]}"

    extracted_at = datetime.now(timezone.utc).isoformat()

    LANDING_DIR.mkdir(parents=True, exist_ok=True)
    output_path = LANDING_DIR / f"orders__{run_id}.jsonl"

    with output_path.open("w", encoding="utf-8") as file:
        for order in messages:
            record = {
                "source": "web",
                "run_id": run_id,
                "extracted_at": extracted_at,
                "data": order,
            }
            file.write(json.dumps(record) + "\n")

    print("\nCollection complete.")
    print(f"Messages collected: {len(messages)}")
    print(f"Run ID: {run_id}")
    print(f"Landing file: {output_path}")


if __name__ == "__main__":
    main()
