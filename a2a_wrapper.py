class BrowserUseA2AAgent:
    def __init__(self, adk_agent):
        self.agent = adk_agent
        self.capabilities = [
            "web_navigation",
            "form_automation",
            "data_extraction",
            "screenshot_capture"
        ]
      
    async def handle_request(self, request):
        """A2A-compatible request handler"""
        if request.capability in self.capabilities:
            return await self.agent.run(request.task)
        else:
            raise ValueError(f"Capability {request.capability} not supported")
