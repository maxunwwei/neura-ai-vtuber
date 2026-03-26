import asyncio
import json
import os
import queue
import uuid
import websocket

from modules.module import Module
from constants import VTUBE_MODEL_POSITIONS, VTUBE_MIC_POSITION


class VtubeStudio(Module):
    def __init__(self, signals, enabled=True):
        super().__init__(signals, enabled)
        self.queue = queue.SimpleQueue()
        self.API = self.API(self)

        self.item_list = []
        self.prop_instance_ids = {}
        self.hotkey_map = {}

        self.ws = None
        self.token_file = "./vtubeStudio_token.txt"
        self.plugin_name = "Neura"
        self.plugin_developer = "Talen"

    def _request_id(self):
        return str(uuid.uuid4())

    def _build_payload(self, message_type, data=None):
        payload = {
            "apiName": "VTubeStudioPublicAPI",
            "apiVersion": "1.0",
            "requestID": self._request_id(),
            "messageType": message_type,
        }
        if data is not None:
            payload["data"] = data
        return payload

    async def _ws_send_recv(self, payload):
        def _inner():
            raw = json.dumps(payload, ensure_ascii=False)
            print("[VTS] >>", raw)
            self.ws.send(raw)
            resp = self.ws.recv()
            print("[VTS] <<", resp)
            return json.loads(resp)

        return await asyncio.to_thread(_inner)

    def _read_token(self):
        if os.path.exists(self.token_file):
            with open(self.token_file, "r", encoding="utf-8") as f:
                return f.read().strip()
        return ""

    def _write_token(self, token):
        with open(self.token_file, "w", encoding="utf-8") as f:
            f.write(token)

    async def connect(self):
        def _inner():
            print("[VTS] connecting...")
            self.ws = websocket.create_connection("ws://localhost:8001", timeout=30)
            self.ws.settimeout(30)
            print("[VTS] connect ok")
        await asyncio.to_thread(_inner)

    async def close(self):
        if self.ws is not None:
            await asyncio.to_thread(self.ws.close)
            self.ws = None

    async def authenticate(self):
        token = self._read_token()

        if token:
            print("[VTS] trying existing token...")
            auth_resp = await self._ws_send_recv(
                self._build_payload(
                    "AuthenticationRequest",
                    {
                        "pluginName": self.plugin_name,
                        "pluginDeveloper": self.plugin_developer,
                        "authenticationToken": token,
                    },
                )
            )
            authed = auth_resp.get("data", {}).get("authenticated", False)
            print("[VTS] authenticated with existing token =", authed)
            if authed:
                return

        print("[VTS] requesting new token... check VTube Studio for approval popup")
        token_resp = await self._ws_send_recv(
            self._build_payload(
                "AuthenticationTokenRequest",
                {
                    "pluginName": self.plugin_name,
                    "pluginDeveloper": self.plugin_developer,
                },
            )
        )

        token = token_resp.get("data", {}).get("authenticationToken", "")
        print("[VTS] token acquired =", bool(token))
        if not token:
            raise RuntimeError(f"AuthenticationTokenRequest failed: {token_resp}")

        self._write_token(token)

        auth_resp = await self._ws_send_recv(
            self._build_payload(
                "AuthenticationRequest",
                {
                    "pluginName": self.plugin_name,
                    "pluginDeveloper": self.plugin_developer,
                    "authenticationToken": token,
                },
            )
        )

        authed = auth_resp.get("data", {}).get("authenticated", False)
        print("[VTS] authenticated =", authed)
        if not authed:
            raise RuntimeError(f"AuthenticationRequest failed: {auth_resp}")

    async def startup(self):
        await self.connect()
        await self.authenticate()

        hotkeys = await self.get_hotkeys()
        print("[VTS] hotkeys =", hotkeys)

        self.item_list = await self.get_item_list()
        print(f"[VTS] item_list count = {len(self.item_list)}")

    async def send_request(self, message_type, data=None):
        response = await self._ws_send_recv(self._build_payload(message_type, data))
        if response.get("messageType") == "APIError":
            msg = response.get("data", {}).get("message", "Unknown API error")
            self.signals.sio_queue.put(("error", "Vtube Studio API Error: " + msg))
            raise RuntimeError(msg)
        return response

    async def get_hotkeys(self):
        response = await self.send_request("HotkeysInCurrentModelRequest", {})
        hotkey_list = []
        self.hotkey_map = {}

        for hotkey in response["data"]["availableHotkeys"]:
            name = hotkey["name"]
            hotkey_id = hotkey["hotkeyID"]
            hotkey_list.append(name)
            self.hotkey_map[name] = hotkey_id

        return hotkey_list

    async def send_hotkey(self, hotkey_name):
        hotkey_id = self.hotkey_map.get(hotkey_name)

        if not hotkey_id:
            raise RuntimeError(f"Hotkey not found: {hotkey_name}")

        await self.send_request("HotkeyTriggerRequest", {"hotkeyID": hotkey_id})

    async def send_hotkey_by_id(self, hotkey_id):
        if not hotkey_id:
            raise RuntimeError("Empty hotkey_id")
        await self.send_request("HotkeyTriggerRequest", {"hotkeyID": hotkey_id})

    async def get_item_list(self):
        response = await self.send_request(
            "ItemListRequest",
            {
                "includeAvailableSpots": False,
                "includeItemInstancesInScene": False,
                "includeAvailableItemFiles": True,
            },
        )
        items = []
        for item in response["data"]["availableItemFiles"]:
            items.append(item["fileName"])
        return items

    async def spawn_microphone(self):
        if "microphone_red (@7MDigital).png" not in self.item_list:
            self.signals.sio_queue.put(("error", "Microphone item not found in Vtube Studio"))
            return

        response = await self.send_request(
            "ItemLoadRequest",
            {
                "fileName": "microphone_red (@7MDigital).png",
                "positionX": VTUBE_MIC_POSITION["x"],
                "positionY": VTUBE_MIC_POSITION["y"] - 1,
                "size": VTUBE_MIC_POSITION["size"],
                "rotation": VTUBE_MIC_POSITION["rotation"],
                "fadeTime": 0,
                "order": 4,
                "failIfOrderTaken": False,
            },
        )
        self.prop_instance_ids["microphone"] = response["data"]["instanceID"]

        await self.send_request(
            "ItemMoveRequest",
            {
                "itemsToMove": [
                    {
                        "itemInstanceID": self.prop_instance_ids["microphone"],
                        "timeInSeconds": 0.6,
                        "fadeMode": "zip",
                        "positionX": VTUBE_MIC_POSITION["x"],
                        "positionY": VTUBE_MIC_POSITION["y"],
                    }
                ]
            },
        )

    async def despawn_microphone(self):
        if "microphone" in self.prop_instance_ids:
            await self.send_request(
                "ItemMoveRequest",
                {
                    "itemsToMove": [
                        {
                            "itemInstanceID": self.prop_instance_ids["microphone"],
                            "timeInSeconds": 0.6,
                            "fadeMode": "easeBoth",
                            "positionX": VTUBE_MIC_POSITION["x"],
                            "positionY": VTUBE_MIC_POSITION["y"] - 1,
                        }
                    ]
                },
            )

        await asyncio.sleep(0.6)

        await self.send_request(
            "ItemUnloadRequest",
            {"fileNames": ["microphone_red (@7MDigital).png"]},
        )

    async def move_model(self, mode):
        if mode not in VTUBE_MODEL_POSITIONS:
            self.signals.sio_queue.put(("error", "Invalid model location: " + mode))
            return

        await self.send_request(
            "MoveModelRequest",
            {
                "timeInSeconds": 0.8,
                "valuesAreRelativeToModel": False,
                "positionX": VTUBE_MODEL_POSITIONS[mode]["x"],
                "positionY": VTUBE_MODEL_POSITIONS[mode]["y"],
                "rotation": VTUBE_MODEL_POSITIONS[mode]["rotation"],
                "size": VTUBE_MODEL_POSITIONS[mode]["size"],
            },
        )

    async def run(self):
        if not self.enabled:
            return

        try:
            await self.startup()
        except Exception as e:
            print(f"[VTS] startup failed: {e!r}")
            self.enabled = False
            return

        while True:
            if self.signals.terminate:
                await self.close()
                return

            if not self.enabled:
                await asyncio.sleep(0.2)
                continue

            try:
                if self.queue.empty():
                    await asyncio.sleep(0.05)
                    continue

                crr_action = self.queue.get()

                if crr_action.action == "get_hotkeys":
                    self.signals.sio_queue.put(("get_hotkeys", await self.get_hotkeys()))
                elif crr_action.action == "send_hotkey":
                    await self.send_hotkey(crr_action.data)
                elif crr_action.action == "send_hotkey_by_id":
                    await self.send_hotkey_by_id(crr_action.data)
                elif crr_action.action == "move_model":
                    await self.move_model(crr_action.data)
                elif crr_action.action == "spawn_microphone":
                    await self.spawn_microphone()
                elif crr_action.action == "despawn_microphone":
                    await self.despawn_microphone()
                else:
                    print(f"[VTS] Unknown action: {crr_action.action}")

                await asyncio.sleep(0.03)

            except Exception as e:
                print(f"[VTS] action loop error: {e!r}")

                try:
                    await self.close()
                except Exception:
                    pass

                await asyncio.sleep(1.5)

                try:
                    print("[VTS] reconnecting...")
                    await self.startup()
                    print("[VTS] reconnect ok")
                except Exception as reconnect_error:
                    print(f"[VTS] reconnect failed: {reconnect_error!r}")
                    await asyncio.sleep(3.0)

    class Action:
        def __init__(self, action, data):
            self.action = action
            self.data = data

    class API:
        def __init__(self, outer):
            self.outer = outer

        def set_movement_status(self, status):
            self.outer.enabled = status
            self.outer.signals.sio_queue.put(("movement_status", status))
            if status:
                while not self.outer.queue.empty():
                    self.outer.queue.get()

        def get_movement_status(self):
            return self.outer.enabled

        def get_hotkeys(self):
            if not self.outer.enabled:
                self.outer.signals.sio_queue.put(("error", "Vtube Studio Module is disabled"))
                return
            self.outer.queue.put(self.outer.Action("get_hotkeys", None))

        def send_hotkey(self, hotkey):
            if not self.outer.enabled:
                self.outer.signals.sio_queue.put(("error", "Vtube Studio Module is disabled"))
                return
            self.outer.queue.put(self.outer.Action("send_hotkey", hotkey))

        def send_hotkey_by_id(self, hotkey_id):
            if not self.outer.enabled:
                self.outer.signals.sio_queue.put(("error", "Vtube Studio Module is disabled"))
                return
            self.outer.queue.put(self.outer.Action("send_hotkey_by_id", hotkey_id))

        def trigger_prop(self, prop_action):
            if not self.outer.enabled:
                self.outer.signals.sio_queue.put(("error", "Vtube Studio Module is disabled"))
                return
            self.outer.queue.put(self.outer.Action(prop_action, None))

        def move_model(self, mode):
            if not self.outer.enabled:
                self.outer.signals.sio_queue.put(("error", "Vtube Studio Module is disabled"))
                return
            self.outer.queue.put(self.outer.Action("move_model", mode))