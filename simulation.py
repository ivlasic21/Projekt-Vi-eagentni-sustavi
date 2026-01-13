#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
simulation.py - Glavna klasa za SBFC simulaciju
"""

import random
import asyncio
import networkx as nx
from agent import SimAgent
from config import TipAgenta, Stanje

class SBFCSimulacija:
    """Simulacija širenja dezinformacija u mreži"""
    
    def __init__(self, config, spade_monitor=None):
        self.config = config
        self.agenti = []
        self.mreza = None
        self.povijest = []
        self.korak = 0
        self.spade_monitor = spade_monitor
    
    def pripremi(self):
        """Inicijalizacija mreže i agenata"""
        
        # Kreiranje strukture mreže
        if self.config.tip_mreze == "barabasi":
            self.mreza = nx.barabasi_albert_graph(self.config.broj_agenata, 3)
        else: 
            self.mreza = nx.watts_strogatz_graph(self.config.broj_agenata, 6, 0.1)
        
        # Rasporedi tipove agenata
        tipovi = self._rasporedi_tipove_agenata()
        
        # Kreiraj agente
        for i in range(self.config.broj_agenata):
            ag = SimAgent(i, tipovi[i], self.config)
            self.agenti.append(ag)
        
        # Postavi početne vjerovatelje
        br_pocetnih = max(1, int(self.config.broj_agenata * self.config.pocetni_vjerovatelji))
        for i in random.sample(range(self.config.broj_agenata), br_pocetnih):
            self.agenti[i].stanje = Stanje.VJEROVATELJ
        
        self._zabiljezi_stanje()
    
    def _rasporedi_tipove_agenata(self):
        """Raspodijeli tipove agenata po postotcima"""
        
        n = self.config.broj_agenata
        tipovi = []
        
        br_botova = int(n * self.config.postotak_botova)
        br_influencera = int(n * self.config.postotak_influencera)
        br_provjeravaca = int(n * self.config.postotak_provjeravaca)
        br_ai = int(n * self.config.postotak_ai_sadrzaja)
        br_obicnih = n - br_botova - br_influencera - br_provjeravaca - br_ai
        
        tipovi.extend([TipAgenta.BOT] * br_botova)
        tipovi.extend([TipAgenta.INFLUENCER] * br_influencera)
        tipovi.extend([TipAgenta.PROVJERAVAC] * br_provjeravaca)
        tipovi.extend([TipAgenta.AI_SADRZAJ] * br_ai)
        tipovi.extend([TipAgenta.OBICAN] * br_obicnih)
        
        random.shuffle(tipovi)
        return tipovi
    
    async def izvedi_korak(self):
        """Izvedi jedan korak simulacije"""
        
        self.korak += 1
        
        # Spontani prijelazi
        for ag in self.agenti:
            ag.spontani_prijelaz()
        
        # Širenje poruka
        poruke = []
        for ag in self.agenti:
            if ag.treba_li_siriti():
                vrsta = ag.vrsta_poruke()
                for sused_id in self.mreza.neighbors(ag.id):
                    poruke.append((sused_id, vrsta, ag.stanje))
        
        # Procesiranje poruka
        for primatelj_id, vrsta, stanje_posiljatelja in poruke:
            self.agenti[primatelj_id].primi_poruku(vrsta, stanje_posiljatelja)
        
        # Zabilježi stanje
        self._zabiljezi_stanje()
        
        # Pošalji update SPADE monitoru
        if self.spade_monitor:
            await self.spade_monitor.posalji_update(self.povijest[-1])
    
    def _zabiljezi_stanje(self):
        """Zabilježi trenutno stanje simulacije"""
        
        brojaci = {Stanje.OSJETLJIV: 0, Stanje.VJEROVATELJ: 0, Stanje.PROVJERAVAC: 0}
        for ag in self.agenti:
            brojaci[ag.stanje] += 1
        
        self.povijest.append({
            "korak": self.korak,
            "O": brojaci[Stanje.OSJETLJIV],
            "V": brojaci[Stanje.VJEROVATELJ],
            "P": brojaci[Stanje.PROVJERAVAC]
        })
    
    async def pokreni_async(self):
        """Pokreni simulaciju asinhrono (za SPADE)"""
        
        for _ in range(self.config.broj_koraka):
            await self.izvedi_korak()
            await asyncio.sleep(0.001)
    
    def ispisi_sazetak(self):
        """Ispiši finalne statistike"""
        
        zavrsno = self.povijest[-1]
        vrh_v = max(h["V"] for h in self.povijest)
        
        print("\n" + "=" * 60)
        print(f"REZULTATI SIMULACIJE - {self.config.naziv_scenarija}")
        print("=" * 60)
        print(f"Završno stanje (korak {self.config.broj_koraka}):")
        print(f"  Osjetljivi:   {zavrsno['O']:4d} ({zavrsno['O']/self.config.broj_agenata*100:.1f}%)")
        print(f"  Vjerovatelji: {zavrsno['V']:4d} ({zavrsno['V']/self.config.broj_agenata*100:.1f}%)")
        print(f"  Provjerači:   {zavrsno['P']:4d} ({zavrsno['P']/self.config.broj_agenata*100:.1f}%)")
        print(f"\nVrh vjerovatelja: {vrh_v} ({vrh_v/self.config.broj_agenata*100:.1f}%)")
        print("=" * 60)
