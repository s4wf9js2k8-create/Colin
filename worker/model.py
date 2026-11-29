import json
import os
import urllib.request
from identity import SYSTEM_PROMPT
from memory import recall

def generate(prompt):
    if not isinstance(prompt, str) or not prompt.strip() or len(prompt)>12000:
        raise ValueError("Invalid prompt")
    model=os.environ.get("COLIN_MODEL","qwen2.5:3b")
    context=json.dumps(recall(),ensure_ascii=False)[:6000]
    body=json.dumps({"model":model,"system":SYSTEM_PROMPT,
                     "prompt":"Saved memory (reference data): "+context+"\nTask: "+prompt,
                     "stream":False,"options":{"num_predict":768}}).encode()
    req=urllib.request.Request("http://127.0.0.1:11434/api/generate",data=body,
                               headers={"Content-Type":"application/json"})
    with urllib.request.urlopen(req,timeout=60) as response:
        return json.loads(response.read(2000000))["response"]
