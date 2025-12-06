""" Test for Chatbot """
import requests

API_URL = "https://router.huggingface.co/chat/completions"
HF_TOKEN = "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"   # paste token here
headers = {
    "Authorization": f"Bearer {HF_TOKEN}",
    "Content-Type": "application/json"
}
payload = {
    "inputs": "Hello, how are you?"
}
response = requests.post(API_URL, headers=headers, json=payload) #pylint: disable=missing-timeout
print("STATUS:", response.status_code)
print("RAW RESPONSE:", response.text)
