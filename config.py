#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
config.py - Konfiguracija simulacije i SPADE konstante
"""

from dataclasses import dataclass
from enum import Enum

# ==================== KONFIGURACIJA SIMULACIJE ====================

@dataclass
class KonfiguracijaSimulacije:
    broj_agenata: int = 500
    tip_mreze: str = "barabasi" 
    postotak_botova: float = 0.05
    postotak_influencera: float = 0.02
    postotak_provjeravaca: float = 0.01
    postotak_ai_sadrzaja: float = 0.10
    pocetni_vjerovatelji: float = 0.01
    alfa: float = 0.6
    beta: float = 0.4
    p_v: float = 0.05
    p_z: float = 0.02
    broj_koraka: int = 500
    naziv_scenarija: str = "Osnovno"

# ==================== ENUMERACIJE ====================

class TipAgenta(Enum):
    OBICAN = "obican"
    BOT = "bot"
    INFLUENCER = "influencer"
    PROVJERAVAC = "provjeravac"
    AI_SADRZAJ = "ai_sadrzaj"

class Stanje(Enum):
    OSJETLJIV = "O"
    VJEROVATELJ = "V"
    PROVJERAVAC = "P"

# ==================== PROFILI AGENATA ====================

PROFILI_AGENATA = {
    TipAgenta.OBICAN: {
        "vjerovatnost_dijeljenja": 0.3,
        "povjerenje": 0.5,
        "otpor": 0.8},
    TipAgenta.BOT: {
        "vjerovatnost_dijeljenja": 0.9,
        "povjerenje": 0.1,
        "otpor": 1.0},
    TipAgenta.INFLUENCER: {
        "vjerovatnost_dijeljenja": 0.7,
        "povjerenje": 0.3,
        "otpor": 0.9},
    TipAgenta.PROVJERAVAC: {
        "vjerovatnost_dijeljenja": 0.5,
        "povjerenje": 0.1,
        "otpor": 0.1},
    TipAgenta.AI_SADRZAJ: {
        "vjerovatnost_dijeljenja": 0.95,
        "povjerenje": 0.05,
        "otpor": 0.95}
}

# ==================== SPADE KONSTANTE ====================

MONITOR_JID = "monitor@localhost"
ANALYZER_JID = "analyzer@localhost"
CONTROLLER_JID = "controller@localhost"
PASSWORD = "1234"
