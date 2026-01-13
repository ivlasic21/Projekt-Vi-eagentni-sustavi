#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
agent.py - SimAgent klasa za simulaciju širenja dezinformacija
"""

import random
from config import PROFILI_AGENATA, Stanje

class SimAgent:
    """Pojedinačni agent u mreži"""
    
    def __init__(self, id_agenta, tip_agenta, config):
        self.id = id_agenta
        self.tip = tip_agenta
        self.stanje = Stanje.OSJETLJIV
        
        # Preuzmi profil ponašanja
        profil = PROFILI_AGENATA[tip_agenta]
        self.vjerovatnost_dijeljenja = profil["vjerovatnost_dijeljenja"]
        self.povjerenje = profil["povjerenje"]
        self.otpor = profil["otpor"]
        
        # Parametri modela
        self.alfa = config.alfa
        self.beta = config.beta
        self.p_v = config.p_v
        self.p_z = config.p_z
        
        # Efektivna brzina širenja
        self.efektivni_beta = self.beta * self.vjerovatnost_dijeljenja
    
    def primi_poruku(self, tip_poruke, stanje_posiljatelja):
        """Obrada dolazne poruke i promjena stanja"""
        
        if self.stanje == Stanje.OSJETLJIV:
            if stanje_posiljatelja == Stanje.VJEROVATELJ and tip_poruke == "laz":
                # O → V: prihvati dezinformaciju
                prob = self.alfa * self.efektivni_beta * self.povjerenje
                if random.random() < prob:
                    self.stanje = Stanje.VJEROVATELJ
            
            elif stanje_posiljatelja == Stanje.PROVJERAVAC and tip_poruke == "provjera":
                # O → P: postani provjerač
                prob = self.p_v * self.efektivni_beta * (1 - self.otpor)
                if random.random() < prob:
                    self.stanje = Stanje.PROVJERAVAC
        
        elif self.stanje == Stanje.PROVJERAVAC:
            if stanje_posiljatelja == Stanje.VJEROVATELJ and tip_poruke == "laz":
                # P → V: rijetka konverzija provjerača
                prob = self.alfa * self.efektivni_beta * 0.1
                if random.random() < prob:
                    self.stanje = Stanje.VJEROVATELJ
    
    def spontani_prijelaz(self):
        """Spontani prijelazi stanja"""
        
        if self.stanje == Stanje.VJEROVATELJ:
            # Zaboravljanje: V → O
            if random.random() < self.p_z:
                self.stanje = Stanje.OSJETLJIV
            # Samo-provjera: V → P
            elif random.random() < self.p_v * (1 - self.otpor):
                self.stanje = Stanje.PROVJERAVAC
        
        elif self.stanje == Stanje.PROVJERAVAC:
            # Zaboravi provjeru: P → O
            if random.random() < self.p_z:
                self.stanje = Stanje.OSJETLJIV
    
    def treba_li_siriti(self):
        """Odluka o širenju poruke"""
        if self.stanje == Stanje.OSJETLJIV:
            return False
        return random.random() < self.efektivni_beta
    
    def vrsta_poruke(self):
        """Tip poruke koju agent šalje"""
        return "laz" if self.stanje == Stanje.VJEROVATELJ else "provjera"
