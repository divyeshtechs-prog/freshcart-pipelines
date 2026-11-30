import json
import random
import time
import uuid
from datetime import datetime, timezone

import pika

RABBITMQ_HOST = "localhost"
EXCHANGE = "freshcart-orders"
PUBLISH_INTERVAL = 2

CUSTOMERS = [
    ("priya.r@gmail.com", "Priya R", "600041"),
    ("arjun.k@yahoo.in", "Arjun K", "560034"),
    ("meera@outlook.com", "Meera S", "400050"),
]

def generate_order(count):
    email, name, pincode = random.choice(CUSTOMERS)

    order = {
        "order_id": f"STREAM-{uuid.uuid4().hex[:10].upper()}",
        "cust_email": email,
        "cust_name": name,
        "order_date": datetime.now(timezone.utc).date().isoformat(),
        "amount": f"{random.randint(200, 5000)}.00",
        "currency": "INR",
        "pincode": pincode,
        "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"),
    }

    return order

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

    count = 0
    print("FreshCart publisher started. Publishing every 2 seconds.")

    try:
        while True:
            count += 1
            order = generate_order(count)

            channel.basic_publish(
                exchange=EXCHANGE,
                routing_key="web",
                body=json.dumps(order),
                properties=pika.BasicProperties(
                    delivery_mode=2,
                    content_type="application/json",
                    message_id=order["order_id"],
                ),
            )

            print(f"Published: {order['order_id']} | ₹{order['amount']}")
            time.sleep(PUBLISH_INTERVAL)

    except KeyboardInterrupt:
        print("\nPublisher stopped.")

    finally:
        if connection.is_open:
            connection.close()

if __name__ == "__main__":
    main()
