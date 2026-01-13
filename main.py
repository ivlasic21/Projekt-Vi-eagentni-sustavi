#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
main.py - Glavni program za pokretanje SBFC simulacije sa SPADE agentima

Pokretanje:
    python main.py
"""

import asyncio
import spade
from config import KonfiguracijaSimulacije, MONITOR_JID, ANALYZER_JID, CONTROLLER_JID, PASSWORD
from simulation import SBFCSimulacija
from spade_agents import MonitorAgent, AnalyzerAgent, ControllerAgent

async def pokreni_simulaciju_sa_spade(config):
    """Pokreni jednu simulaciju sa SPADE agentima"""
    
    print("\n" + "=" * 70)
    print("POKRETANJE SPADE AGENATA...")
    print("=" * 70)
    
    # Kreiraj i pokreni SPADE agente
    monitor = MonitorAgent(MONITOR_JID, PASSWORD)
    analyzer = AnalyzerAgent(ANALYZER_JID, PASSWORD)
    controller = ControllerAgent(CONTROLLER_JID, PASSWORD)
    
    await monitor.start()
    await analyzer.start()
    await controller.start()
    
    print("[✓] Monitor agent pokrenut")
    print("[✓] Analyzer agent pokrenut")
    print("[✓] Controller agent pokrenut")
    
    await asyncio.sleep(1)
    
    # Kreiraj i pokreni simulaciju
    print(f"POKRETANJE SIMULACIJE: {config.naziv_scenarija}")
    print("-" * 70)
    
    sim = SBFCSimulacija(config, spade_monitor=monitor)
    sim.pripremi()
    await sim.pokreni_async()
    sim.ispisi_sazetak()
    
    # Zaustavi SPADE agente
    print("\n" + "*" * 70)
    print("ZAUSTAVLJANJE SPADE AGENATA...")
    print("-" * 70)
    
    monitor.current_data = None
    await asyncio.sleep(0.5)
    
    await monitor.stop()
    await analyzer.stop()
    await controller.stop()
    
    await asyncio.sleep(1)


async def glavni_program():
    """Pokreni Dead Internet scenarije sa SPADE agentima"""
    
    scenariji = [
        {"ime": "Bazni", "ai": 0.0, "botovi": 0.05},
        {"ime": "Dead Internet (20% AI)", "ai": 0.20, "botovi": 0.05},
        {"ime": "Teški AI (40% AI + 15% botova)", "ai": 0.40, "botovi": 0.15},
        {"ime": "AI Dominacija (60% AI)", "ai": 0.60, "botovi": 0.05}
    ]
    
    print("\n" + "-" * 80)
    print("SBFC MODEL SA SPADE AGENTIMA - Dead Internet Theory")
    print("-" * 80)
    
    for sc in scenariji:
        cfg = KonfiguracijaSimulacije(
            broj_agenata=500,
            tip_mreze="barabasi",
            postotak_botova=sc["botovi"],
            postotak_ai_sadrzaja=sc["ai"],
            alfa=0.6,
            beta=0.4,
            p_v=0.05,
            p_z=0.02,
            broj_koraka=500,
            naziv_scenarija=sc["ime"]
        )
        
        await pokreni_simulaciju_sa_spade(cfg)
        await asyncio.sleep(2)


if __name__ == "__main__":
    spade.run(glavni_program())
