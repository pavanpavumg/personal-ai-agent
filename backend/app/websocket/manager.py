import json
class ConnectionManager:
    def __init__(self): self.connections=set()
    async def connect(self,ws):
        await ws.accept(); self.connections.add(ws)
    def disconnect(self,ws): self.connections.discard(ws)
    async def broadcast(self,data):
        dead=[]
        for ws in list(self.connections):
            try: await ws.send_text(json.dumps(data,default=str))
            except Exception: dead.append(ws)
        for ws in dead: self.disconnect(ws)
manager=ConnectionManager()
