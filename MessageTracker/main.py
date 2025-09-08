import functions_framework
import requests

from decouple import config

from flask import request, Flask

API_URL=config("API_URL")

app = Flask(__name__)

#@functions_framework.http
@app.route('/', methods=["POST"])
def track_message(e=None):
    """
    Calback to update message status
    """
    form = dict(request.form)
    message_sid = form.get("MessageSid", None)
    message_status = form.get('MessageStatus', None)
    if message_sid is None or message_status is None:
        return {"success": False, "message": "Field missing or invalid"}, 404
    #Busco la alerta por el sid
    url = f"{API_URL}/alertas?twilio_sid={message_sid}"
    try:
        response = requests.get(url)
    except Exception as e:
        print(e)
        return {{"success": False, "message": str(e)}}
    result = response.json()
    if not isinstance(result, list) and len(result) == 0:
        return {"success": False, "message": f"Not found {message_sid}"}, 404
    alert = result[0]
    #Modifico la alerta
    alert["status"] = message_status
    try:
        response = requests.put(f"{API_URL}/alertas/{alert['id']}",json=alert)
    except Exception as e:
        print(e)
        return {{"success": False, "message": str(e)}}
    return {'Message': message_sid, 'MessageStatus': message_status}

if __name__ == "__main__":
    app.run(debug=True, port=5001)
