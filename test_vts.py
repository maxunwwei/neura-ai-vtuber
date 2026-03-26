import asyncio
import json
import websockets

WS_URL = "ws://localhost:8001"

async def main():
    async with websockets.connect(WS_URL) as ws:
        # 看 API 状态
        state_req = {
            "apiName": "VTubeStudioPublicAPI",
            "apiVersion": "1.0",
            "requestID": "state-001",
            "messageType": "APIStateRequest",
            "data": {}
        }
        await ws.send(json.dumps(state_req))
        state_resp = await ws.recv()
        print("APIStateResponse:", state_resp)

        # 请求认证 token
        token_req = {
            "apiName": "VTubeStudioPublicAPI",
            "apiVersion": "1.0",
            "requestID": "token-001",
            "messageType": "AuthenticationTokenRequest",
            "data": {
                "pluginName": "NeuraBridge",
                "pluginDeveloper": "Talen",
                "pluginIcon": ""
            }
        }
        await ws.send(json.dumps(token_req))
        token_resp = await ws.recv()
        print("AuthenticationTokenResponse:", token_resp)

        token_data = json.loads(token_resp)
        token = token_data["data"]["authenticationToken"]

        # 用 token 做认证
        auth_req = {
            "apiName": "VTubeStudioPublicAPI",
            "apiVersion": "1.0",
            "requestID": "auth-001",
            "messageType": "AuthenticationRequest",
            "data": {
                "pluginName": "NeuraBridge",
                "pluginDeveloper": "Talen",
                "authenticationToken": token
            }
        }
        await ws.send(json.dumps(auth_req))
        auth_resp = await ws.recv()
        print("AuthenticationResponse:", auth_resp)

asyncio.run(main())