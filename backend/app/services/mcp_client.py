from contextlib import AsyncExitStack
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from app.config import get_settings

class GmailMCPClient:
    def __init__(self): self.stack=None; self.session=None
    async def connect(self):
        s=get_settings()
        if not s.mcp_server_command: raise RuntimeError("Set MCP_SERVER_COMMAND in backend/.env")
        self.stack=AsyncExitStack()
        params=StdioServerParameters(command=s.mcp_server_command,args=s.mcp_args,env=s.mcp_env or None)
        read,write=await self.stack.enter_async_context(stdio_client(params))
        self.session=await self.stack.enter_async_context(ClientSession(read,write))
        await self.session.initialize()
    async def list_tools(self):
        if not self.session: await self.connect()
        result=await self.session.list_tools()
        return [{"name":t.name,"description":t.description or "","inputSchema":t.inputSchema} for t in result.tools]
    async def call_tool(self,name,args):
        if not self.session: await self.connect()
        result=await self.session.call_tool(name,args)
        if getattr(result,"isError",False): raise RuntimeError(f"MCP tool failed: {name}")
        return "\n".join(x.text for x in result.content if getattr(x,"text",None))
    async def close(self):
        if self.stack: await self.stack.aclose()
        self.stack=None; self.session=None
_client=GmailMCPClient()
def get_mcp_client(): return _client
