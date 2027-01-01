import json, urllib.request

key = open(".env").read().split("=")[1].strip()

body = {
    "model": "deepseek-flash",
    "messages": [
        {"role": "user", "content": "用一句话介绍单体测试"}
    ],
}

req = urllib.request.Request(
    "https://api.deepseek.com/chat/completions",
    data=json.dumps(body).encode(),
    headers={
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
    },
)

resp = urllib.request.urlopen(req)
result = json.loads(resp.read())
print(result["choices"][0]["message"]["content"])