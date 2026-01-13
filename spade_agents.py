import json
import asyncio
from spade.agent import Agent
from spade.behaviour import CyclicBehaviour
from spade.message import Message
from config import MONITOR_JID, ANALYZER_JID, CONTROLLER_JID

class MonitorAgent(Agent):
    def __init__(self, jid, password):
        super().__init__(jid, password)
        self.current_data = None
    class MonitorBehaviour(CyclicBehaviour):
        async def run(self):
            if self.agent.current_data is not None:
                msg = Message(to=ANALYZER_JID)
                msg.body = json.dumps(self.agent.current_data, ensure_ascii=False)
                await self.send(msg)
                self.agent.current_data = None
            msg = await self.receive(timeout=0.1)
            if msg and msg.body == "__STOP__":
                await self.agent.stop()
                return
            await asyncio.sleep(0.01)
    
    async def setup(self):
        self.add_behaviour(self.MonitorBehaviour())
    
    async def posalji_update(self, stanje):
        if not self.is_alive():
            return
        self.current_data = stanje
class AnalyzerAgent(Agent):    
    class AnalyzeBehaviour(CyclicBehaviour):
        async def run(self):
            msg = await self.receive(timeout=1)
            if not msg:
                return
            
            if msg.body == "__STOP__":
                await self.agent.stop()
                return
            
            try:
                stanje = json.loads(msg.body)
                korak = stanje["korak"]
                v_pct = stanje["V"] / 500 * 100
                
                if v_pct > 30 and korak % 50 == 0:
                    alert = {
                        "tip": "UPOZORENJE",
                        "korak": korak,
                        "poruka": f"Visoki postotak vjerovatelja: {v_pct:.1f}%"
                    }
                    msg_ctrl = Message(to=CONTROLLER_JID)
                    msg_ctrl.body = json.dumps(alert, ensure_ascii=False)
                    await self.send(msg_ctrl)
                    print(f"\n[ANALYZER] ALERT @ korak {korak}: {v_pct:.1f}% vjerovatelja!")
                
            except Exception as e:
                print(f"[ANALYZER] Greška: {e}")
    async def setup(self):
        self.add_behaviour(self.AnalyzeBehaviour())
class ControllerAgent(Agent):
    class ControlBehaviour(CyclicBehaviour):
        async def run(self):
            msg = await self.receive(timeout=1)
            if not msg:
                return
            if msg.body == "__STOP__":
                await self.agent.stop()
                return
            try:
                alert = json.loads(msg.body)
                print(f"\n[CONTROLLER] Primljen alarm:")
                print(f"  Tip: {alert['tip']}")
                print(f"  Korak: {alert['korak']}")
                print(f"  Poruka: {alert['poruka']}")
            except Exception as e:
                print(f"[CONTROLLER] Greška: {e}")
    async def setup(self):
        self.add_behaviour(self.ControlBehaviour())
