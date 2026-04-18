import threading
import ngrok
from flask import Flask, request, Response
from agentmail import AgentMail

app = Flask(__name__)
client = AgentMail(api_key="am_us_e96a06e5cccb1a32d2e40b621aed234c62488b85e87a95d61e0dc4c7ff8d5c50")

print("Using existing inbox: test-agent@agentmail.to")
print("Webhook already registered")

@app.route("/webhooks", methods=["POST"])
def receive_webhook():
    payload = request.json
    print(f"Event received: {payload.get('event_type')}")

    if payload.get("event_type") == "message.received":
        msg = payload["message"]
        print(f"Message from: {msg.get('from_') or msg.get('from')}")
        print(f"Message text: {msg.get('text')}")

        threading.Thread(
            target=handle_message,
            args=(msg["inbox_id"], msg)
        ).start()

    return Response(status=200)

def handle_message(inbox_id, msg):
    client.inboxes.messages.reply(
        inbox_id=inbox_id,
        message_id=msg["message_id"],
        to=[msg.get("from_") or msg.get("from")],
        text="Got your message. Webhook is working."
    )
    print("Reply sent")

if __name__ == "__main__":
    listener = ngrok.forward(5000, authtoken_from_env=True, domain="clubbed-elixir-caddie.ngrok-free.dev")
    print(f"ngrok tunnel: {listener.url()}")
    app.run(port=5000)
