import atexit
import json
import math
import os
import queue
import random
import socket
import sys
import threading
import traceback
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
import pyray as pr

try:
    import numpy as np
    HAS_NUMPY = True
except Exception:
    np = None
    HAS_NUMPY = False

# ==============================================================================
# CONFIGURATION & CONSTANTS
# ==============================================================================
W, H = 400, 400
MIN_WIN_W, MIN_WIN_H = 1240, 740
DEFAULT_WIN_W, DEFAULT_WIN_H = 1560, 880
NET_PORT = 9999
TEX_SIZE = 48
MINIMAP_RES = 128
SAVE_FILE = "savegame.json"
import time as _time
import sys
import threading
import traceback
AUTOSAVE_INTERVAL = 60.0

STATE_MENU = 0
STATE_CAMPAIGN = 1
STATE_MULTIPLAYER_LOBBY = 2
STATE_SETTINGS = 4
STATE_WIN = 5
STATE_GAMEOVER = 6
STATE_VICTORY_100 = 7
STATE_NEW_WORLD = 8

FRONT_TITLES = [
    "NATION BUILDER SUPREME",
    "RISE OF THE NATIONS",
    "EMPIRE ARCHITECT",
    "COMMAND THE WORLD",
    "FRONTIER OF POWER",
    "THE GRAND STRATEGY",
    "DOMINION: 400",
    "FOUND A NATION",
    "AGE OF ALLIANCES",
    "THE LAST FRONTIER",
    "STATECRAFT",
    "MAPMAKER'S WAR",
    "CAPITAL & CONQUEST",
    "NEW WORLD RISING",
    "THE GREAT EXPANSION",
    "TERRITORY ZERO",
    "LANDS OF LEGACY",
    "FRONTLINES",
    "NATIONS UNBOUND",
    "BUILD. TRADE. CONQUER.",
    "IRON CROWN",
    "SIEGE OF SKIES",
    "ATOMIC AGE",
    "THE LONG CAMPAIGN",
    "BORDERS OF FIRE",
    "WAR ROOM",
    "SUPREME COMMAND",
    "STEEL & SCIENCE",
    "PERIODIC POWER",
    "REACTOR RISING",
    "THE RED BUTTON",
    "OPERATION DOMINION",
    "GRAND OFFENSIVE",
    "CAPITOL HILL",
    "HIGH COMMAND",
    "ELEMENT WARS",
    "FORGE OF NATIONS",
    "SUNRISE EMPIRE",
    "COLD FRONT",
    "TOTAL MOBILIZATION",
    "THE IRON TREATY",
    "ATLAS OF WAR",
    "FALLOUT & FORTUNE",
    "THE FINAL BORDER",
    "PAX NUCLEARIS",
    "CHAIN OF COMMAND",
    "SKYBOUND DOMINION",
    "ORBITAL AUTHORITY",
    "SEVEN SEAS, ONE FLAG",
    "KINGS OF CONCRETE",
    "GEARS OF GOVERNMENT",
    "THE BIG MAP",
    "BLUEPRINT FOR EMPIRE",
    "RISE. BUILD. RULE.",
    "ONE NATION, NO LIMITS",
    "TANKS & TAX BREAKS",
    "HEAVY INDUSTRY",
    "THE SUPREME PLAN",
    "MANIFEST DESTINY",
    "ASHES TO ALLIANCES",
    "LAST CAPITAL STANDING",
    "CROWN OF STEEL",
    "WORLD IN THE BALANCE",
    "UNIFY OR PERISH",
    "ROAD TO SUPREMACY",
    "THE 118 CLUB",
    "NEW ORDER",
    "GLOBAL GAMBIT",
    "COMMAND & CONQUER LAND",
    "FORTRESS EARTH",
    "FIELDS OF STEEL",
    "REALM OF REACTORS",
    "EMPIRE OF ELEMENTS",
    "THE NATION ENGINE",
    "TERRA DOMINION",
    "WAR ECONOMY",
    "BORDER BREAKERS",
    "THE STRATEGIST",
    "LAND GRAB",
    "IMPERIUM 400",
]

# ==============================================================================
# LOCALIZATION (ENGLISH & GERMAN)
# ==============================================================================
TRANSLATIONS: Dict[str, Dict[str, str]] = {
    "en": {
        "create_new_world": "CREATE NEW WORLD",
        "start_campaign": "START CAMPAIGN (LEVEL {lvl})",
        "continue_game": "CONTINUE SAVED GAME",
        "multiplayer": "MULTIPLAYER (LAN / RADMIN)",
        "settings": "SETTINGS",
        "quit_game": "QUIT GAME",
        "back_to_menu": "BACK TO MENU",
        "save_return": "SAVE & RETURN",
        "select_world_mode": "CREATE NEW WORLD - SELECT MODE",
        "launch": "LAUNCH",
        "challenge": "CHALLENGE",
        "language": "Language:",
        "font_style": "Font Style:",
        "fps_cap": "FPS Cap Target:",
        "play_forever": "Play Forever (Endless):",
        "texture_mod": "Texture Quality:",
        "grid_overlay": "Grid Overlay:",
        "particles": "Particle FX:",
        "auto_fix": "Auto-Fix Meltdown:",
        "tile_transp": "Claimed Tile Transparency:",
        "tile_color": "Claimed Tile Color:",
        "border_lines": "Territory Border Outlines:",
        "menu_title": "Main Menu Title:",
        "screen_shake": "Screen Shake FX:",
        "day_night": "Atmospheric Lighting:",
        "sound_flash": "Visual Alert Flashes:",
        "tab_econ": "1:Econ",
        "tab_mil": "2:Mil",
        "tab_chem": "3:Chem/Craft",
        "tab_orders": "4:Orders",
        "tab_tech": "5:Tech",
        "tab_policy": "6:Policy",
        "pause": "Pause",
        "save_game": "SAVE GAME",
        "main_menu": "Main Menu",
        "white_house": "White House",
        "surrender": "SURRENDER",
        "command_log": "COMMAND LOG",
        "claim_size": "Claim Brush Size:",
        "claim_cost": "Claim {sz}x{sz} (${cost})",
        "periodic_table": "Periodic Table (118 Elements)",
        "chem_recipes": "Chemical & Reactor Crafting",
        "active_crafts": "Active Plant/Reactor Processes",
        "start_craft": "START PROCESS",
        "extract_elements": "Mine / Extract Raw Elements ($120)",
        "no_results": "No matches - clear the search to see all",
        "tip": "TIP",
        "theme": "GUI Theme:",
        "how_to_play": "HOW TO PLAY",
        "settings_sub": "Tune visuals, language, theme and performance - changes apply instantly",
        "world_sub": "Pick a map size and rules. Bigger worlds mean more nations and more war.",
        "theme_btn": "Theme:",
        "alert_incoming": "!! NUCLEAR LAUNCH DETECTED - IMPACT IN",
        "alert_flight": "ICBM IN FLIGHT - IMPACT IN",
    },
    "de": {
        "create_new_world": "NEUE WELT ERSTELLEN",
        "start_campaign": "KAMPAGNE STARTEN (LEVEL {lvl})",
        "continue_game": "GESPEICHERTES SPIEL LADEN",
        "multiplayer": "MEHRSPIELER (LAN / RADMIN)",
        "settings": "EINSTELLUNGEN",
        "quit_game": "SPIEL BEENDEN",
        "back_to_menu": "ZURUECK ZUM HAUPTMENUE",
        "save_return": "SPEICHERN & ZURUECK",
        "select_world_mode": "NEUE WELT ERSTELLEN - MODUS WAEHLEN",
        "launch": "STARTEN",
        "challenge": "HERAUSFORDERUNG",
        "language": "Sprache:",
        "font_style": "Schriftart / Stil:",
        "fps_cap": "FPS-Begrenzung:",
        "play_forever": "Endlosspiel (Play Forever):",
        "texture_mod": "Textur-Qualitaet:",
        "grid_overlay": "Gitter-Raster:",
        "particles": "Partikel-Effekte:",
        "auto_fix": "Auto-Reaktor-Stabilisierung:",
        "tile_transp": "Gebiets-Transparenz:",
        "tile_color": "Gebietsfarbe:",
        "border_lines": "Grenzlinien anzeigen:",
        "menu_title": "Hauptmenue-Titel:",
        "screen_shake": "Kamerawackeln (Explosionen):",
        "day_night": "Atmosphaeren-Beleuchtung:",
        "sound_flash": "Visuelle Warnblitze:",
        "tab_econ": "1:Wirt.",
        "tab_mil": "2:Mil.",
        "tab_chem": "3:Chemie",
        "tab_orders": "4:Befehle",
        "tab_tech": "5:Tech",
        "tab_policy": "6:Politik",
        "pause": "Pause",
        "save_game": "SPEICHERN",
        "main_menu": "Hauptmenue",
        "white_house": "Regierungssitz",
        "surrender": "KAPITULIEREN",
        "command_log": "BEFEHLSPROTOKOLL",
        "claim_size": "Gebiets-Groesse:",
        "claim_cost": "Beanspruchen {sz}x{sz} (${cost})",
        "periodic_table": "Periodensystem (118 Elemente)",
        "chem_recipes": "Chemie- & Reaktor-Herstellung",
        "active_crafts": "Laufende Anlagen-Prozesse",
        "start_craft": "PROZESS STARTEN",
        "extract_elements": "Elemente foerdern ($120)",
        "no_results": "Keine Treffer - Suche leeren, um alles zu sehen",
        "tip": "TIPP",
        "theme": "GUI-Design:",
        "how_to_play": "SO WIRD GESPIELT",
        "settings_sub": "Grafik, Sprache, Design und Leistung anpassen - gilt sofort",
        "world_sub": "Waehle Kartengroesse und Regeln. Groessere Welten bedeuten mehr Krieg.",
        "theme_btn": "Design:",
        "alert_incoming": "!! ATOMRAKETE ERKANNT - EINSCHLAG IN",
        "alert_flight": "ICBM IM FLUG - EINSCHLAG IN",
    },
}


def tr(key: str, **kwargs) -> str:
    lang = getattr(settings, "language", "en")
    table = TRANSLATIONS.get(lang, TRANSLATIONS["en"])
    raw = table.get(key, TRANSLATIONS["en"].get(key, key))
    if kwargs:
        try:
            return raw.format(**kwargs)
        except Exception:
            return raw
    return raw

# ==============================================================================
# EXTRA UI TEXT (TAB HEADERS, TIPS, MENU TAGLINES & HELP)
# ==============================================================================
TAB_HEADERS = {
    "en": [
        ("ECONOMY", "Grow money, food, power and science", "Search buildings or resources..."),
        ("MILITARY", "Bases, factories, silos and defenses", "Search military buildings..."),
        ("CHEM / CRAFT", "Reactor recipes & the periodic table", "Search recipes or elements..."),
        ("ORDERS", "Claim land, train units, launch strikes", "Search orders: claim, nuke, tank..."),
        ("TECH TREE", "Spend science on permanent upgrades", "Search technologies..."),
        ("POLICY", "Taxes, theme and game rules", "Search policies: tax, endless..."),
        ("STATS", "Live graphs of your nation over time", "Stats are shown below"),
        ("INTEL", "All nations at a glance", "Rivals are shown below"),
    ],
    "de": [
        ("WIRTSCHAFT", "Geld, Nahrung, Strom und Forschung", "Gebaeude oder Rohstoffe suchen..."),
        ("MILITAER", "Basen, Fabriken, Silos und Abwehr", "Militaergebaeude suchen..."),
        ("CHEMIE", "Reaktor-Rezepte & Periodensystem", "Rezepte oder Elemente suchen..."),
        ("BEFEHLE", "Land, Einheiten und Angriffe", "Befehle suchen: Nuke, Panzer..."),
        ("TECH-BAUM", "Forschung fuer dauerhafte Upgrades", "Technologien suchen..."),
        ("POLITIK", "Steuern, Design und Spielregeln", "Politik suchen: Steuer, endlos..."),
        ("STATISTIK", "Live-Graphen deiner Nation", "Statistik unten"),
        ("INFO", "Alle Nationen im Ueberblick", "Gegner unten"),
    ],
}

TIPS = {
    "en": [
        "Press Ctrl+F to jump into the search bar of the current tab.",
        "Keys 1-6 switch tabs. Space pauses. H centers on your capital.",
        "Right-drag the map to pan and use the mouse wheel to zoom.",
        "Houses raise your population cap - more people, more taxes.",
        "Farms feed your people. Without food your population stops growing.",
        "Keep power above demand or your factories slow down.",
        "Labs generate science. Spend it in the Tech tab for upgrades.",
        "Claim tiles next to your territory to grow your borders.",
        "Bigger claim brushes cost more per click - plan your expansion.",
        "Try searching an element symbol in the Chem tab, like Fe or U.",
        "Mines and refineries dig up periodic table elements for crafting.",
        "Orbital Cannons burn antimatter - build an Antimatter plant first.",
        "Save often. Auto-save runs every 60 seconds.",
        "Change the GUI theme in Settings, the Policy tab or the main menu.",
        "Enable Play Forever in Policy to keep playing past the level goal.",
        "Reactors can melt down - keep Auto-Fix on or stabilize them yourself.",
        "Higher taxes bring more money. Pick the tax level that fits your war.",
        "Army Bases train infantry, tanks and artillery automatically.",
    ],
    "de": [
        "Strg+F springt in die Suchleiste des aktuellen Tabs.",
        "Tasten 1-6 wechseln Tabs. Leertaste pausiert. H zentriert die Hauptstadt.",
        "Karte mit rechter Maustaste verschieben, Mausrad zum Zoomen.",
        "Haeuser erhoehen das Bevoelkerungslimit - mehr Menschen, mehr Steuern.",
        "Farmen ernaehren dein Volk. Ohne Nahrung waechst die Bevoelkerung nicht.",
        "Halte Strom ueber dem Bedarf, sonst werden Fabriken langsamer.",
        "Labore erzeugen Forschung. Gib sie im Tech-Tab aus.",
        "Beanspruche Felder neben deinem Gebiet, um Grenzen zu erweitern.",
        "Groessere Pinsel kosten mehr pro Klick - plane deine Expansion.",
        "Suche im Chemie-Tab nach einem Elementsymbol, z.B. Fe oder U.",
        "Minen und Raffinerien foerdern Elemente des Periodensystems.",
        "Orbitalkanonen brauchen Antimaterie - baue zuerst eine Antimaterie-Anlage.",
        "Speichere oft. Autosave laeuft alle 60 Sekunden.",
        "Das GUI-Design aenderst du in Einstellungen, Politik oder im Hauptmenue.",
        "Aktiviere Endlosspiel unter Politik, um nach dem Ziel weiterzuspielen.",
        "Reaktoren koennen schmelzen - Auto-Reparatur an oder selbst stabilisieren.",
        "Hoehere Steuern bringen mehr Geld. Waehle das passende Niveau.",
        "Armeebasen bilden automatisch Infanterie, Panzer und Artillerie aus.",
    ],
}

MENU_TAGLINES = {
    "en": [
        "Build an economy. Forge an army. Rule the map.",
        "118 elements, heavy machinery and one very big red button.",
        "Every border is temporary. Claim yours.",
        "Feed your people, fuel your factories, fear no one.",
        "From a single capital to a continental superpower.",
        "Science wins wars - so does a well-timed airstrike.",
        "Trade smart, expand fast, strike first.",
        "Your nation. Your rules. Your consequences.",
        "Stack steel, split atoms, outsmart rivals.",
        "The map is big enough for exactly one empire.",
        "Mine it. Refine it. Weaponize it.",
        "Peace through superior firepower.",
    ],
    "de": [
        "Baue eine Wirtschaft. Schmiede eine Armee. Beherrsche die Karte.",
        "118 Elemente, Schwermaschinen und ein sehr grosser roter Knopf.",
        "Jede Grenze ist voruebergehend. Beanspruche deine.",
        "Ernaehre dein Volk, befeuere deine Fabriken, fuerchte niemanden.",
        "Von einer Hauptstadt zur kontinentalen Supermacht.",
        "Wissenschaft gewinnt Kriege - ein gut getimter Luftschlag auch.",
        "Handle klug, expandiere schnell, schlage zuerst zu.",
        "Deine Nation. Deine Regeln. Deine Konsequenzen.",
        "Stahl stapeln, Atome spalten, Rivalen ausstechen.",
        "Die Karte ist gross genug fuer genau ein Imperium.",
        "Abbauen. Veredeln. Bewaffnen.",
        "Frieden durch ueberlegene Feuerkraft.",
    ],
}

MENU_HELP = {
    "en": [
        "Left-click the map to build, claim land and give orders.",
        "Right-drag to pan the map, mouse wheel to zoom in and out.",
        "Keys 1-6 open the six tabs. Space pauses. H jumps to your capital.",
        "Ctrl+F opens the search bar in any tab to filter buildings, recipes and orders.",
        "Grow your economy first, then research, then strike your rivals.",
    ],
    "de": [
        "Linksklick auf die Karte zum Bauen, Beanspruchen und Befehlen.",
        "Rechte Maustaste zieht die Karte, Mausrad zoomt.",
        "Tasten 1-6 oeffnen die sechs Tabs. Leertaste pausiert. H springt zur Hauptstadt.",
        "Strg+F oeffnet die Suchleiste in jedem Tab zum Filtern.",
        "Erst Wirtschaft, dann Forschung, dann der Schlag gegen Rivalen.",
    ],
}


# ==============================================================================
# ALL 118 PERIODIC TABLE ELEMENTS
# ==============================================================================
PERIODIC_TABLE: List[Tuple[int, str, str, str]] = [
    (1, "H", "Hydrogen", "Nonmetal"),
    (2, "He", "Helium", "Noble Gas"),
    (3, "Li", "Lithium", "Alkali Metal"),
    (4, "Be", "Beryllium", "Alkaline Earth"),
    (5, "B", "Boron", "Metalloid"),
    (6, "C", "Carbon", "Nonmetal"),
    (7, "N", "Nitrogen", "Nonmetal"),
    (8, "O", "Oxygen", "Nonmetal"),
    (9, "F", "Fluorine", "Halogen"),
    (10, "Ne", "Neon", "Noble Gas"),
    (11, "Na", "Sodium", "Alkali Metal"),
    (12, "Mg", "Magnesium", "Alkaline Earth"),
    (13, "Al", "Aluminium", "Post-Transition"),
    (14, "Si", "Silicon", "Metalloid"),
    (15, "P", "Phosphorus", "Nonmetal"),
    (16, "S", "Sulfur", "Nonmetal"),
    (17, "Cl", "Chlorine", "Halogen"),
    (18, "Ar", "Argon", "Noble Gas"),
    (19, "K", "Potassium", "Alkali Metal"),
    (20, "Ca", "Calcium", "Alkaline Earth"),
    (21, "Sc", "Scandium", "Transition Metal"),
    (22, "Ti", "Titanium", "Transition Metal"),
    (23, "V", "Vanadium", "Transition Metal"),
    (24, "Cr", "Chromium", "Transition Metal"),
    (25, "Mn", "Manganese", "Transition Metal"),
    (26, "Fe", "Iron", "Transition Metal"),
    (27, "Co", "Cobalt", "Transition Metal"),
    (28, "Ni", "Nickel", "Transition Metal"),
    (29, "Cu", "Copper", "Transition Metal"),
    (30, "Zn", "Zinc", "Transition Metal"),
    (31, "Ga", "Gallium", "Post-Transition"),
    (32, "Ge", "Germanium", "Metalloid"),
    (33, "As", "Arsenic", "Metalloid"),
    (34, "Se", "Selenium", "Nonmetal"),
    (35, "Br", "Bromine", "Halogen"),
    (36, "Kr", "Krypton", "Noble Gas"),
    (37, "Rb", "Rubidium", "Alkali Metal"),
    (38, "Sr", "Strontium", "Alkaline Earth"),
    (39, "Y", "Yttrium", "Transition Metal"),
    (40, "Zr", "Zirconium", "Transition Metal"),
    (41, "Nb", "Niobium", "Transition Metal"),
    (42, "Mo", "Molybdenum", "Transition Metal"),
    (43, "Tc", "Technetium", "Transition Metal"),
    (44, "Ru", "Ruthenium", "Transition Metal"),
    (45, "Rh", "Rhodium", "Transition Metal"),
    (46, "Pd", "Palladium", "Transition Metal"),
    (47, "Ag", "Silver", "Transition Metal"),
    (48, "Cd", "Cadmium", "Transition Metal"),
    (49, "In", "Indium", "Post-Transition"),
    (50, "Sn", "Tin", "Post-Transition"),
    (51, "Sb", "Antimony", "Metalloid"),
    (52, "Te", "Tellurium", "Metalloid"),
    (53, "I", "Iodine", "Halogen"),
    (54, "Xe", "Xenon", "Noble Gas"),
    (55, "Cs", "Caesium", "Alkali Metal"),
    (56, "Ba", "Barium", "Alkaline Earth"),
    (57, "La", "Lanthanum", "Lanthanide"),
    (58, "Ce", "Cerium", "Lanthanide"),
    (59, "Pr", "Praseodymium", "Lanthanide"),
    (60, "Nd", "Neodymium", "Lanthanide"),
    (61, "Pm", "Promethium", "Lanthanide"),
    (62, "Sm", "Samarium", "Lanthanide"),
    (63, "Eu", "Europium", "Lanthanide"),
    (64, "Gd", "Gadolinium", "Lanthanide"),
    (65, "Tb", "Terbium", "Lanthanide"),
    (66, "Dy", "Dysprosium", "Lanthanide"),
    (67, "Ho", "Holmium", "Lanthanide"),
    (68, "Er", "Erbium", "Lanthanide"),
    (69, "Tm", "Thulium", "Lanthanide"),
    (70, "Yb", "Ytterbium", "Lanthanide"),
    (71, "Lu", "Lutetium", "Lanthanide"),
    (72, "Hf", "Hafnium", "Transition Metal"),
    (73, "Ta", "Tantalum", "Transition Metal"),
    (74, "W", "Tungsten", "Transition Metal"),
    (75, "Re", "Rhenium", "Transition Metal"),
    (76, "Osm", "Osmium", "Transition Metal"),
    (77, "Ir", "Iridium", "Transition Metal"),
    (78, "Pt", "Platinum", "Transition Metal"),
    (79, "Au", "Gold", "Transition Metal"),
    (80, "Hg", "Mercury", "Transition Metal"),
    (81, "Tl", "Thallium", "Post-Transition"),
    (82, "Pb", "Lead", "Post-Transition"),
    (83, "Bi", "Bismuth", "Post-Transition"),
    (84, "Po", "Polonium", "Post-Transition"),
    (85, "At", "Astatine", "Halogen"),
    (86, "Rn", "Radon", "Noble Gas"),
    (87, "Fr", "Francium", "Alkali Metal"),
    (88, "Ra", "Radium", "Alkaline Earth"),
    (89, "Ac", "Actinium", "Actinide"),
    (90, "Th", "Thorium", "Actinide"),
    (91, "Pa", "Protactinium", "Actinide"),
    (92, "U", "Uranium", "Actinide"),
    (93, "Np", "Neptunium", "Actinide"),
    (94, "Pu", "Plutonium", "Actinide"),
    (95, "Am", "Americium", "Actinide"),
    (96, "Cm", "Curium", "Actinide"),
    (97, "Bk", "Berkelium", "Actinide"),
    (98, "Cf", "Californium", "Actinide"),
    (99, "Es", "Einsteinium", "Actinide"),
    (100, "Fm", "Fermium", "Actinide"),
    (101, "Md", "Mendelevium", "Actinide"),
    (102, "No", "Nobelium", "Actinide"),
    (103, "Lr", "Lawrencium", "Actinide"),
    (104, "Rf", "Rutherfordium", "Transition Metal"),
    (105, "Db", "Dubnium", "Transition Metal"),
    (106, "Sg", "Seaborgium", "Transition Metal"),
    (107, "Bh", "Bohrium", "Transition Metal"),
    (108, "Hs", "Hassium", "Transition Metal"),
    (109, "Mt", "Meitnerium", "Transition Metal"),
    (110, "Ds", "Darmstadtium", "Transition Metal"),
    (111, "Rg", "Roentgenium", "Transition Metal"),
    (112, "Cn", "Copernicium", "Transition Metal"),
    (113, "Nh", "Nihonium", "Post-Transition"),
    (114, "Fl", "Flerovium", "Post-Transition"),
    (115, "Mc", "Moscovium", "Post-Transition"),
    (116, "Lv", "Livermorium", "Post-Transition"),
    (117, "Ts", "Tennessine", "Halogen"),
    (118, "Og", "Oganesson", "Noble Gas"),
]

# Fix standard Osmium symbol (Os) while preserving unique keys
PERIODIC_TABLE[75] = (76, "Os", "Osmium", "Transition Metal")
ALL_SYMBOLS = [el[1] for el in PERIODIC_TABLE]
SYMBOL_TO_INFO = {el[1]: el for el in PERIODIC_TABLE}


# ==============================================================================
# BUILDINGS (INCLUDING MULTI-TILE HEAVY MACHINERY, ARMY BASE, CHEM PLANT, REACTOR)
# ==============================================================================
(
    B_NONE,
    B_CAPITOL,
    B_HOUSE,
    B_FARM,
    B_WINDMILL,
    B_PLANT,
    B_MINE,
    B_STEEL,
    B_OILRIG,
    B_LAB,
    B_BARRACKS,
    B_FACTORY_TANK,
    B_AIRBASE,
    B_FORT,
    B_OFFICE,
    B_AIRPORT,
    B_SILO,
    B_ACADEMY,
    B_PARK,
    B_ANTIMATTER,
    B_ORBITAL_CANNON,
    B_BOMBER_BASE,
    B_CHEM_PLANT,
    B_ARMY_BASE,
    B_HEAVY_REFINERY,
    B_PARTICLE_FORGE,
    B_HOSPITAL,
    B_MARKET,
    B_RADAR,
    B_COUNT,
) = range(30)

TOOL_CLAIM = 99
TOOL_ATTACK = 100
TOOL_AIRSTRIKE = 101
TOOL_LAUNCH_ICBM = 102
TOOL_LAUNCH_INTERCEPT = 103
TOOL_BOMBER = 104
TOOL_SEND_UNITS = 105
TOOL_ORBITAL_CANNON = 106
TOOL_STABILIZE = 200


@dataclass
class BInfo:
    name: str
    short: str
    category: int
    cost: int
    mats: int
    steel: int
    oil: int
    desc: str
    crew_req: int = 0
    mil_crew_req: int = 0
    nuke_crew_req: int = 0
    pilot_req: int = 0
    footprint_w: int = 1
    footprint_h: int = 1
    req_elements: Dict[str, int] = field(default_factory=dict)


BI: Dict[int, BInfo] = {
    B_NONE: BInfo("Empty Land", "Empty", 0, 0, 0, 0, 0, "Open terrain"),
    B_CAPITOL: BInfo("The White House", "White House", 0, 0, 0, 0, 0, "Command HQ (+150 Def)", crew_req=8, footprint_w=2, footprint_h=2),
    B_HOUSE: BInfo("Residential Zone", "Residential", 0, 50, 10, 0, 0, "+18 Pop Cap | Housing"),
    B_FARM: BInfo("Hydroponic Farm", "Hydro Farm", 0, 60, 5, 0, 0, "+10 Food / tick", crew_req=4),
    B_WINDMILL: BInfo("Wind Turbine", "Wind Turb.", 0, 100, 20, 5, 0, "+8 Clean Power / tick", crew_req=1),
    B_PLANT: BInfo("Nuclear Reactor", "Reactor (2x2)", 0, 320, 50, 25, 15, "2x2 Heavy Reactor | +55 Power & Isotope Synthesis", crew_req=6, nuke_crew_req=8, footprint_w=2, footprint_h=2, req_elements={"U": 2, "Zr": 1}),
    B_MINE: BInfo("Deep Element Mine", "Elem. Mine", 0, 130, 10, 0, 0, "+10 Mats & Extracts Periodic Elements / tick", crew_req=6),
    B_STEEL: BInfo("Heavy Steel Foundry", "Foundry (2x2)", 0, 240, 35, 0, 8, "2x2 Heavy Machinery | +9 Steel / tick", crew_req=8, footprint_w=2, footprint_h=2, req_elements={"Fe": 3, "C": 2}),
    B_OILRIG: BInfo("Oil Derrick", "Oil Derrick", 0, 260, 25, 10, 0, "+6 Oil & Hydrocarbons / tick", crew_req=5),
    B_LAB: BInfo("Research Lab", "Res. Lab", 0, 320, 40, 20, 0, "+4 Science / tick", crew_req=6, req_elements={"Si": 2, "Cu": 2}),
    B_CHEM_PLANT: BInfo("Chemical Plant", "Chem Plant (2x2)", 0, 360, 55, 30, 20, "2x2 Heavy Plant | Synthesizes Compounds & Alloys", crew_req=8, footprint_w=2, footprint_h=2, req_elements={"S": 2, "Cl": 2, "Pt": 1}),
    B_HEAVY_REFINERY: BInfo("Heavy Refinery", "Refinery (3x2)", 0, 520, 80, 55, 30, "3x2 Heavy Machinery | Cracks Rare Earth & Actinides", crew_req=10, footprint_w=3, footprint_h=2, req_elements={"Ti": 2, "Ni": 2}),
    B_PARTICLE_FORGE: BInfo("Particle Forge", "P-Forge (3x3)", 0, 1150, 180, 140, 90, "3x3 Mega-Machinery | Synthesizes Superheavy Elements (104-118)", crew_req=12, nuke_crew_req=8, footprint_w=3, footprint_h=3, req_elements={"Pb": 4, "Bi": 2, "Au": 2}),
    B_BARRACKS: BInfo("Army Barracks", "Barracks", 1, 130, 20, 5, 0, "Trains Infantry", crew_req=2, mil_crew_req=4),
    B_ARMY_BASE: BInfo("Grand Army Base", "Army Base (3x3)", 1, 640, 110, 75, 45, "3x3 Military Complex | Auto-trains Infantry, Tanks & Artillery", crew_req=8, mil_crew_req=12, footprint_w=3, footprint_h=3, req_elements={"Fe": 4, "Ti": 2, "W": 1}),
    B_FACTORY_TANK: BInfo("Heavy Armor Works", "Tank Works (2x2)", 1, 420, 65, 45, 25, "2x2 Heavy Machinery | Builds Heavy Tanks", crew_req=6, mil_crew_req=6, footprint_w=2, footprint_h=2, req_elements={"Fe": 3, "Cr": 1}),
    B_AIRBASE: BInfo("Tactical Air Base", "Air Base (2x2)", 1, 560, 85, 55, 45, "2x2 Runway | Jets & Pilots", crew_req=4, pilot_req=6, footprint_w=2, footprint_h=2, req_elements={"Al": 3, "Ti": 2}),
    B_FORT: BInfo("Concrete Fortress", "Fortress", 1, 220, 50, 30, 0, "+55 Defense & auto-turret", crew_req=3, mil_crew_req=3),
    B_OFFICE: BInfo("Corporate Offices", "Offices", 0, 180, 25, 10, 0, "+Money from white-collar jobs", crew_req=10),
    B_AIRPORT: BInfo("Intl. Airport", "Airport (2x2)", 0, 480, 75, 45, 25, "2x2 Hub | Travel & Tourism Income", crew_req=12, pilot_req=8, footprint_w=2, footprint_h=2),
    B_SILO: BInfo("ICBM Missile Silo", "Silo", 1, 600, 80, 60, 40, "Stores & launches Nukes / Interceptors", crew_req=4, mil_crew_req=8, req_elements={"U": 2, "Pu": 1}),
    B_ACADEMY: BInfo("Training Academy", "Academy", 1, 240, 35, 15, 5, "Trains Crew, Pilots, Nuke Specialists", crew_req=5),
    B_PARK: BInfo("Community Park", "Park", 0, 95, 12, 0, 0, "+3 public happiness", crew_req=2),
    B_ANTIMATTER: BInfo("Antimatter Collider", "Collider (3x3)", 0, 980, 160, 130, 85, "3x3 Mega-Collider | +3 Antimatter / tick", crew_req=8, nuke_crew_req=6, footprint_w=3, footprint_h=3, req_elements={"Nb": 3, "He": 4}),
    B_ORBITAL_CANNON: BInfo("Orbital Cannon Uplink", "Orbital (2x2)", 1, 1250, 190, 165, 95, "2x2 Uplink | Fires Orbital Beam (3 AM)", crew_req=5, mil_crew_req=6, footprint_w=2, footprint_h=2, req_elements={"W": 3, "Nd": 2}),
    B_BOMBER_BASE: BInfo("Heavy Bomber Base", "Bomber Base (3x2)", 1, 740, 115, 85, 65, "3x2 Hangar | Heavy Strategic Bombers", crew_req=6, pilot_req=8, footprint_w=3, footprint_h=2, req_elements={"Al": 4, "Ti": 2}),
    B_HOSPITAL: BInfo("Hospital", "Hospital", 0, 260, 40, 10, 0, "+20 Pop Cap | +2 Science / tick", crew_req=6),
    B_MARKET: BInfo("Night Market", "Market", 0, 140, 15, 0, 0, "+6 Money & +4 Food / tick", crew_req=2),
    B_RADAR: BInfo("Early-Warning Radar", "Radar", 1, 300, 40, 20, 10, "Spots nukes early | +25% intercept with ABM", crew_req=3, mil_crew_req=2),
}


# ==============================================================================
# CHEMICAL PLANT & REACTOR CRAFTING RECIPES (USING PERIODIC TABLE ELEMENTS)
# ==============================================================================
@dataclass
class CraftRecipe:
    id: str
    name: str
    facility: int  # B_CHEM_PLANT, B_PLANT, B_HEAVY_REFINERY, or B_PARTICLE_FORGE
    facility_label: str
    duration: float
    inputs: Dict[str, int]
    money_cost: int
    outputs_elem: Dict[str, int]
    outputs_res: Dict[str, float]  # e.g., {"steel": 25, "oil": 20, "antimatter": 2, "icbms": 1, "tanks": 2}
    color: Tuple[int, int, int]


CRAFT_RECIPES: List[CraftRecipe] = [
    CraftRecipe(
        id="titanium_armor_alloy",
        name="Ti-V Aerospace Alloy",
        facility=B_CHEM_PLANT,
        facility_label="Chem Plant",
        duration=6.0,
        inputs={"Ti": 3, "Al": 2, "V": 1},
        money_cost=90,
        outputs_elem={"Ti": 1},
        outputs_res={"steel": 35.0, "mats": 25.0},
        color=(95, 205, 255),
    ),
    CraftRecipe(
        id="synthetic_jet_fuel",
        name="Hydrazine Rocket Fuel",
        facility=B_CHEM_PLANT,
        facility_label="Chem Plant",
        duration=5.0,
        inputs={"H": 4, "N": 2, "C": 2},
        money_cost=75,
        outputs_elem={},
        outputs_res={"oil": 45.0},
        color=(255, 175, 65),
    ),
    CraftRecipe(
        id="lithium_battery_bank",
        name="Li-Co Solid-State Cells",
        facility=B_CHEM_PLANT,
        facility_label="Chem Plant",
        duration=6.5,
        inputs={"Li": 3, "Co": 2, "Ni": 2},
        money_cost=110,
        outputs_elem={},
        outputs_res={"science": 30.0, "money": 180.0},
        color=(110, 245, 155),
    ),
    CraftRecipe(
        id="uranium_enrichment",
        name="Weapons-Grade Pu-239",
        facility=B_PLANT,
        facility_label="Reactor",
        duration=8.0,
        inputs={"U": 4, "F": 3, "Be": 1},
        money_cost=160,
        outputs_elem={"Pu": 2, "Xe": 1},
        outputs_res={"icbms": 1.0, "science": 25.0},
        color=(125, 255, 85),
    ),
    CraftRecipe(
        id="tritium_fusion_core",
        name="Deuterium-Helium3 Core",
        facility=B_PLANT,
        facility_label="Reactor",
        duration=9.0,
        inputs={"H": 6, "Li": 2, "B": 1},
        money_cost=200,
        outputs_elem={"He": 3},
        outputs_res={"antimatter": 2.5, "science": 40.0},
        color=(185, 120, 255),
    ),
    CraftRecipe(
        id="rare_earth_magnets",
        name="Nd-Fe-B Supermagnets",
        facility=B_HEAVY_REFINERY,
        facility_label="Heavy Refinery",
        duration=7.0,
        inputs={"Nd": 2, "Fe": 3, "B": 2},
        money_cost=140,
        outputs_elem={"Dy": 1, "Gd": 1},
        outputs_res={"tanks": 2.0, "steel": 25.0},
        color=(245, 110, 180),
    ),
    CraftRecipe(
        id="superheavy_synthesis",
        name="Oganesson (Og-118) Synthesis",
        facility=B_PARTICLE_FORGE,
        facility_label="Particle Forge",
        duration=11.0,
        inputs={"Cf": 1, "Ca": 3, "Pb": 2},
        money_cost=320,
        outputs_elem={"Og": 1, "Fl": 1, "Ts": 1},
        outputs_res={"antimatter": 5.0, "science": 90.0},
        color=(255, 215, 75),
    ),
]


@dataclass
class ActiveCraftJob:
    recipe_id: str
    gx: float
    gy: float
    elapsed: float
    duration: float


# ==============================================================================
# SETTINGS, FONT STYLES, TEXTURE MODES & WORLD MODES
# ==============================================================================
TERRITORY_COLOR_PRESETS = [
    ("Nation Default", None),
    ("Emerald Green", (46, 224, 118, 255)),
    ("Electric Cyan", (42, 210, 255, 255)),
    ("Royal Gold", (255, 204, 48, 255)),
    ("Crimson Red", (245, 68, 78, 255)),
    ("Neon Violet", (190, 92, 255, 255)),
    ("Sunset Orange", (255, 136, 44, 255)),
    ("Pure White", (245, 248, 255, 255)),
]

# ==============================================================================
# GUI THEMES (default "War Room": dark steel + brass + teal, built for a strategy game)
# ==============================================================================
def _t(name, desc, desc_de, bg, bg2, panel, edge, card, card_edge, btn, btn_hot, btn_on,
       text, dim, accent, accent2, danger, danger_bg, input_, warn):
    return {
        "name": name, "desc": desc, "desc_de": desc_de,
        "bg": bg, "bg2": bg2, "panel": panel, "edge": edge, "card": card, "card_edge": card_edge,
        "btn": btn, "btn_hot": btn_hot, "btn_on": btn_on, "text": text, "dim": dim,
        "accent": accent, "accent2": accent2, "danger": danger, "danger_bg": danger_bg,
        "input": input_, "warn": warn,
    }


THEMES = [
    _t("War Room", "Dark steel, brass highlights and teal info text. Easy on the eyes for long sessions.",
       "Dunkler Stahl, Messing-Akzente und tuerkise Infotexte. Schonend fuer lange Sessions.",
       (12, 15, 20), (26, 32, 43), (19, 23, 31), (110, 92, 52), (27, 33, 44), (84, 72, 46),
       (36, 43, 56), (66, 78, 100), (168, 114, 28), (236, 238, 242), (150, 158, 172),
       (242, 186, 66), (98, 200, 214), (150, 38, 42), (52, 28, 30), (12, 15, 21), (255, 140, 60)),
    _t("Command Blue", "The classic blue command console with gold titles.",
       "Die klassische blaue Kommandokonsole mit goldenen Titeln.",
       (14, 17, 24), (22, 30, 46), (18, 21, 29), (62, 70, 90), (28, 36, 52), (75, 110, 175),
       (38, 44, 58), (74, 84, 110), (52, 118, 206), (240, 242, 248), (170, 178, 192),
       (255, 203, 0), (102, 191, 255), (132, 34, 40), (44, 28, 38), (12, 15, 22), (255, 161, 0)),
    _t("Emerald Ops", "Night-vision green for covert operations.",
       "Nachtsicht-Gruen fuer verdeckte Operationen.",
       (10, 18, 15), (17, 34, 27), (15, 25, 21), (52, 110, 84), (22, 38, 31), (60, 130, 96),
       (28, 48, 40), (46, 86, 68), (36, 142, 90), (232, 244, 238), (140, 170, 156),
       (150, 230, 110), (90, 220, 190), (150, 40, 44), (46, 28, 28), (9, 16, 13), (240, 170, 60)),
    _t("Crimson Front", "Dark red war-footing palette with ember orange.",
       "Dunkelrote Kriegspalette mit glutorangen Akzenten.",
       (20, 11, 13), (40, 17, 21), (28, 15, 18), (130, 52, 50), (44, 22, 26), (140, 58, 54),
       (58, 30, 34), (100, 50, 54), (196, 64, 48), (246, 236, 234), (178, 150, 148),
       (255, 170, 70), (255, 120, 110), (196, 40, 40), (60, 20, 22), (16, 8, 10), (255, 190, 80)),
    _t("Violet Nebula", "Deep space purple with golden accents.",
       "Tiefes Weltraum-Violett mit goldenen Akzenten.",
       (14, 11, 24), (31, 21, 54), (21, 16, 36), (96, 76, 160), (32, 24, 56), (110, 84, 184),
       (42, 32, 72), (78, 62, 130), (124, 76, 214), (240, 236, 250), (164, 154, 190),
       (255, 200, 90), (190, 150, 255), (160, 38, 70), (52, 22, 40), (12, 9, 22), (255, 150, 80)),
    _t("Desert Storm", "Warm sand and bronze tones.",
       "Warme Sand- und Bronzetoene.",
       (22, 18, 12), (46, 38, 25), (31, 26, 18), (140, 112, 64), (46, 38, 26), (150, 120, 70),
       (60, 50, 34), (104, 88, 58), (178, 128, 40), (248, 242, 228), (186, 172, 146),
       (255, 214, 120), (140, 214, 196), (166, 48, 36), (62, 30, 24), (17, 14, 9), (255, 150, 70)),
    _t("Arctic Ice", "Cold blue-white steel with icy cyan highlights.",
       "Kalter blau-weisser Stahl mit eisigen Cyan-Akzenten.",
       (10, 16, 24), (24, 40, 58), (16, 26, 38), (120, 170, 200), (26, 40, 56), (96, 150, 190),
       (40, 60, 82), (90, 130, 165), (60, 150, 200), (240, 248, 255), (150, 175, 195),
       (170, 230, 255), (120, 220, 255), (200, 60, 70), (50, 24, 30), (10, 16, 24), (255, 200, 90)),
    _t("Jungle Night", "Deep forest greens with lime and amber glow.",
       "Tiefe Waldgruen-Toene mit Limette und Bernsteinglanz.",
       (8, 20, 12), (18, 44, 28), (12, 30, 20), (70, 120, 70), (20, 44, 30), (90, 150, 80),
       (30, 60, 42), (70, 110, 70), (80, 160, 60), (236, 246, 230), (150, 180, 150),
       (200, 240, 110), (255, 190, 80), (170, 50, 40), (50, 24, 20), (8, 18, 12), (255, 170, 60)),
    _t("Rust & Copper", "Industrial rust, copper and warm iron.",
       "Industrielles Rost-, Kupfer- und Eisenbraun.",
       (24, 16, 12), (50, 30, 22), (34, 22, 16), (150, 90, 50), (50, 32, 24), (180, 110, 60),
       (66, 42, 32), (120, 76, 44), (180, 96, 44), (250, 238, 226), (190, 160, 140),
       (255, 170, 90), (230, 150, 110), (190, 50, 40), (60, 26, 22), (20, 13, 10), (255, 210, 110)),
    _t("Neon Grid", "Synthwave: black, hot magenta and electric cyan.",
       "Synthwave: Schwarz, heisses Magenta und elektrisches Cyan.",
       (6, 4, 14), (20, 10, 40), (14, 8, 28), (255, 0, 160), (24, 12, 44), (0, 230, 255),
       (40, 18, 66), (120, 40, 160), (200, 0, 140), (250, 240, 255), (170, 150, 200),
       (0, 240, 255), (255, 60, 200), (255, 40, 80), (50, 10, 24), (6, 4, 14), (255, 230, 60)),
    _t("Sepia Archive", "Old paper and ink for a classic chronicle look.",
       "Altes Papier und Tinte im Stil einer alten Chronik.",
       (30, 24, 16), (56, 44, 30), (40, 32, 22), (140, 110, 70), (58, 46, 32), (160, 128, 80),
       (80, 64, 44), (130, 104, 66), (140, 100, 50), (248, 236, 210), (180, 160, 130),
       (226, 190, 110), (150, 170, 130), (160, 60, 44), (66, 34, 26), (24, 18, 12), (240, 170, 80)),
    _t("Midnight Gold", "Black velvet with rich gold and deep violet.",
       "Schwarzer Samt mit reichem Gold und tiefem Violett.",
       (8, 8, 12), (22, 20, 30), (16, 14, 22), (180, 150, 70), (26, 22, 34), (200, 170, 80),
       (44, 36, 60), (120, 96, 150), (110, 70, 170), (250, 246, 236), (160, 150, 170),
       (255, 215, 110), (170, 140, 230), (180, 40, 60), (52, 20, 30), (8, 8, 12), (255, 180, 80)),
]


def TH(key: str, alpha: int = 255) -> pr.Color:
    idx = max(0, min(len(THEMES) - 1, int(getattr(settings, "theme_idx", 0))))
    r, g, b = THEMES[idx][key]
    return pr.Color(int(r), int(g), int(b), int(alpha))


def _lift(c: Tuple[int, int, int], d: int) -> pr.Color:
    return pr.Color(min(255, c[0] + d), min(255, c[1] + d), min(255, c[2] + d), 255)


TEXTURE_MODES = [
    ("High Quality", 48, True, True),
    ("Mid Quality", 24, True, True),
    ("Low Quality", 12, False, False),
    ("Potato Mode", 0, False, False),
]

FONT_STYLES = [
    # (id, label, scale_mult, spacing, shadow, bold_outline)
    ("clean_sans", "Clean UI", 1.00, 1.0, True, False),
    ("tactical_mono", "Tactical HUD", 0.96, 1.8, True, False),
    ("bold_command", "Bold Command", 1.08, 1.2, True, True),
    ("large_readable", "Large Text", 1.18, 1.3, True, False),
    ("compact_pro", "Compact Dense", 0.90, 0.8, False, False),
]

WORLD_MODES = [
    {
        "id": "survival",
        "name_en": "SURVIVAL (NORMAL 400x400)",
        "name_de": "UEBERLEBEN (NORMAL 400x400)",
        "w": 400,
        "h": 400,
        "enemies": 3,
        "ffa": False,
        "creative": False,
        "hardcore": False,
        "desc_en": "400x400 world | Standard resources, periodic elements & heavy machinery",
        "desc_de": "400x400 Welt | Standard-Ressourcen, Periodensystem & Schwermaschinen",
    },
    {
        "id": "creative",
        "name_en": "CREATIVE SANDBOX (INFINITE)",
        "name_de": "KREATIV-MODUS (UNENDLICH)",
        "w": 400,
        "h": 400,
        "enemies": 3,
        "ffa": False,
        "creative": True,
        "hardcore": False,
        "desc_en": "Infinite resources & all 118 elements | Build Mega-Bases & Reactors freely",
        "desc_de": "Unendliche Ressourcen & alle 118 Elemente | Freies Bauen ohne Limits",
    },
    {
        "id": "hardcore_ffa",
        "name_en": "HARDCORE FFA (2000x2000 - 150 NATIONS)",
        "name_de": "HARDCORE FFA (2000x2000 - 150 NATIONEN)",
        "w": 2000,
        "h": 2000,
        "enemies": 150,
        "ffa": True,
        "creative": False,
        "hardcore": True,
        "desc_en": "2000x2000 tiles (4M tiles) | 150 enemy nations ALL AGAINST ALL",
        "desc_de": "2000x2000 Felder (4 Mio.) | 150 feindliche Nationen ALLE GEGEN ALLE",
    },
    {
        "id": "challenge_10k",
        "name_en": "CHALLENGE 10000x10000 (6000 FFA)",
        "name_de": "HERAUSFORDERUNG 10000x10000 (6000 FFA)",
        "w": 10000,
        "h": 10000,
        "enemies": 6000,
        "ffa": True,
        "creative": False,
        "hardcore": True,
        "desc_en": "10000x10000 plates (100M tiles) | 6000 nations ALL AGAINST ALL | RAM-cached",
        "desc_de": "10000x10000 Felder (100 Mio.) | 6000 Nationen ALLE GEGEN ALLE | RAM-Cache",
    },
]


class Settings:
    def __init__(self):
        self.fps_cap = 60
        self.particles = True
        self.grid_overlay = False
        self.auto_fix_meltdown = True
        self.player_name = "Commander"
        self.front_title_idx = 0
        self.tile_opacity = 0.45
        self.tile_color_idx = 0
        self.territory_borders = True
        self.play_forever = False
        self.texture_quality_idx = 0
        self.language = "en"  # "en" or "de"
        self.font_style_idx = 0
        self.screen_shake_enabled = True
        self.atmospheric_lighting = True
        self.alert_flashes = True
        self.theme_idx = 0

    def save(self):
        if globals().get("cheat_mode", False):
            return False
        data = {
            "fps_cap": self.fps_cap,
            "particles": self.particles,
            "grid_overlay": self.grid_overlay,
            "auto_fix_meltdown": self.auto_fix_meltdown,
            "player_name": self.player_name,
            "front_title_idx": self.front_title_idx,
            "tile_opacity": self.tile_opacity,
            "tile_color_idx": self.tile_color_idx,
            "territory_borders": self.territory_borders,
            "play_forever": self.play_forever,
            "texture_quality_idx": self.texture_quality_idx,
            "language": self.language,
            "font_style_idx": self.font_style_idx,
            "screen_shake_enabled": self.screen_shake_enabled,
            "atmospheric_lighting": self.atmospheric_lighting,
            "alert_flashes": self.alert_flashes,
            "theme_idx": self.theme_idx,
        }
        try:
            with open("settings.json", "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
            return True
        except OSError:
            return False

    def load(self):
        try:
            with open("settings.json", "r", encoding="utf-8") as f:
                data = json.load(f)
            cap = int(data.get("fps_cap", 60))
            self.fps_cap = cap if cap in (60, 120, 144) else 60
            self.particles = bool(data.get("particles", True))
            self.grid_overlay = bool(data.get("grid_overlay", False))
            self.auto_fix_meltdown = bool(data.get("auto_fix_meltdown", True))
            name = str(data.get("player_name", "Commander")).strip()
            self.player_name = name[:18] if name else "Commander"
            self.front_title_idx = max(0, min(len(FRONT_TITLES) - 1, int(data.get("front_title_idx", 0))))
            self.tile_opacity = max(0.10, min(0.95, float(data.get("tile_opacity", 0.45))))
            self.tile_color_idx = max(0, min(len(TERRITORY_COLOR_PRESETS) - 1, int(data.get("tile_color_idx", 0))))
            self.territory_borders = bool(data.get("territory_borders", True))
            self.play_forever = bool(data.get("play_forever", False))
            self.texture_quality_idx = max(0, min(len(TEXTURE_MODES) - 1, int(data.get("texture_quality_idx", 0))))
            lang = str(data.get("language", "en")).lower()
            self.language = lang if lang in ("en", "de") else "en"
            self.font_style_idx = max(0, min(len(FONT_STYLES) - 1, int(data.get("font_style_idx", 0))))
            self.screen_shake_enabled = bool(data.get("screen_shake_enabled", True))
            self.atmospheric_lighting = bool(data.get("atmospheric_lighting", True))
            self.alert_flashes = bool(data.get("alert_flashes", True))
            self.theme_idx = max(0, min(len(THEMES) - 1, int(data.get("theme_idx", 0))))
        except Exception:
            pass


def _as_color(col) -> pr.Color:
    try:
        if isinstance(col, pr.Color):
            return col
        if isinstance(col, (tuple, list)):
            if len(col) >= 4:
                return pr.Color(int(col[0]), int(col[1]), int(col[2]), int(col[3]))
            if len(col) == 3:
                return pr.Color(int(col[0]), int(col[1]), int(col[2]), 255)
        if hasattr(col, "r") and hasattr(col, "g") and hasattr(col, "b"):
            return pr.Color(int(col.r), int(col.g), int(col.b), int(getattr(col, "a", 255)))
    except Exception:
        pass
    return pr.Color(255, 255, 255, 255)


def blend_tile_color(base: pr.Color, tint, alpha_ratio: float) -> pr.Color:
    t = _as_color(tint)
    inv = 1.0 - alpha_ratio
    return pr.Color(
        max(0, min(255, int(base.r * inv + t.r * alpha_ratio))),
        max(0, min(255, int(base.g * inv + t.g * alpha_ratio))),
        max(0, min(255, int(base.b * inv + t.b * alpha_ratio))),
        255,
    )


# ==============================================================================
# TILE, NATION & MULTI-TILE STRUCTURE DATA
# ==============================================================================
@dataclass
class Tile:
    owner: int = 0
    b: int = B_NONE
    elevation: int = 0
    variant: int = 0
    coastal: bool = False
    meltdown: float = 0.0
    fallout: float = 0.0
    anchor_dx: int = 0  # Offset to top-left anchor of multi-tile structure
    anchor_dy: int = 0


class Nation:
    def __init__(self, name: str = "", col: pr.Color = pr.WHITE):
        self.name = name
        self.col = _as_color(col)
        self.alive = True
        self.surrendered = False
        self.money = 850.0
        self.food = 260.0
        self.mats = 240.0
        self.steel = 75.0
        self.oil = 70.0
        self.science = 20.0
        self.antimatter = 4.0
        self.pop = 65.0
        self.happy = 85.0
        self.power = 0.0
        self.demand = 0.0
        self.pop_cap = 80.0
        self.eff = 1.0
        self.tax = 1
        self.tiles = 0
        self.infantry = 28
        self.tanks = 5
        self.artillery = 2
        self.jets = 3
        self.bombers = 2
        self.workers = 45.0
        self.mil_crew = 14.0
        self.nuke_crew = 8.0
        self.pilots = 6.0
        self.unemployed = 0.0
        self.icbms = 1
        self.interceptors = 2
        self.capitol_x = 0
        self.capitol_y = 0
        self.wh_under_attack = 0.0
        self.pres_gx = 0.0
        self.pres_gy = 0.0
        self.pres_angle = 0.0
        self.tech_armor = False
        self.tech_blitz = False
        self.tech_logistics = False
        self.tech_radar = False
        self.tech_precision = False
        self.tech_guard = False
        self.tech_abm = False
        self.tech_nuke = False
        # Full 118-element periodic inventory
        self.elements: Dict[str, int] = {sym: 0 for sym in ALL_SYMBOLS}
        # Starter elements so player can immediately build & test chemical/reactor plants
        for starter_sym, amt in (
            ("H", 12), ("C", 10), ("N", 8), ("O", 10), ("Fe", 14), ("Al", 10),
            ("Ti", 8), ("Cu", 8), ("Si", 8), ("S", 6), ("Cl", 6), ("Li", 6),
            ("Co", 4), ("Ni", 6), ("U", 6), ("Zr", 4), ("Pt", 3), ("W", 4),
            ("Nd", 4), ("B", 4), ("V", 3), ("Cr", 4), ("Pb", 4), ("Bi", 2),
            ("Au", 3), ("Ca", 6), ("Cf", 1), ("Be", 3), ("F", 5), ("Nb", 3), ("He", 6),
        ):
            self.elements[starter_sym] = amt


@dataclass
class Particle:
    gx: float
    gy: float
    vx: float
    vy: float
    life: float
    max_life: float
    color: pr.Color
    size: float
    ring: bool = False
    gravity: float = 0.0
    drag: float = 0.0
    grow: float = 0.0
    glow: bool = False


@dataclass
class FloatingText:
    gx: float
    gy: float
    text: str
    color: pr.Color
    life: float = 1.3


@dataclass
class MovingUnit:
    owner: int
    kind: str
    gx: float
    gy: float
    tx: float
    ty: float
    speed: float
    life: float
    payload: int = 0
    send_inf: int = 0
    send_tanks: int = 0
    send_art: int = 0
    sx: float = 0.0
    sy: float = 0.0
    total: float = 1.0
    age: float = 0.0
    arc: float = 0.0
    alt_end: float = 0.0
    intercept: bool = False
    intercept_spawned: bool = False
    dead: bool = False
    trail_t: float = 0.0
    trail: list = field(default_factory=list)


@dataclass
class NukeDetonation:
    gx: float
    gy: float
    timer: float
    duration: float = 3.2
    max_radius: float = 25.0
    is_nuke: bool = True


@dataclass
class Blast:
    gx: float
    gy: float
    delay: float
    age: float
    duration: float
    size: float
    kind: str
    alt: float = 0.0
    started: bool = False


@dataclass
class Layout:
    win_w: int
    win_h: int
    panel_w: int
    panel_x: int
    map_area_w: int
    map_rect: pr.Rectangle


def compute_layout() -> Layout:
    sw = max(MIN_WIN_W, int(pr.get_screen_width()))
    sh = max(MIN_WIN_H, int(pr.get_screen_height()))
    panel_w = max(510, min(650, int(sw * 0.33)))
    map_area_w = max(480, sw - panel_w)
    return Layout(
        win_w=sw,
        win_h=sh,
        panel_w=panel_w,
        panel_x=map_area_w,
        map_area_w=map_area_w,
        map_rect=pr.Rectangle(0.0, 0.0, float(map_area_w), float(sh)),
    )


# ==============================================================================
# HIGH-QUALITY PROCEDURAL TEXTURE ATLAS (WITH MULTI-TILE BUILDINGS)
# ==============================================================================
class TextureAtlas:
    def __init__(self):
        self.water_a: Optional[pr.Texture2D] = None
        self.water_b: Optional[pr.Texture2D] = None
        self.grass_a: Optional[pr.Texture2D] = None
        self.grass_b: Optional[pr.Texture2D] = None
        self.grass_high: Optional[pr.Texture2D] = None
        self.sand: Optional[pr.Texture2D] = None
        self.fallout_tex: Optional[pr.Texture2D] = None
        self.white_flag: Optional[pr.Texture2D] = None
        self.buildings: Dict[int, pr.Texture2D] = {}
        self.units: Dict[str, pr.Texture2D] = {}
        self.minimap_img: Optional[pr.Image] = None
        self.minimap_tex: Optional[pr.Texture2D] = None
        self.minimap_dirty: bool = True
        self.loaded = False

    def _new_img(self, base: pr.Color, w_px: int = TEX_SIZE, h_px: int = TEX_SIZE) -> pr.Image:
        return pr.gen_image_color(w_px, h_px, base)

    def _finish(self, img: pr.Image) -> pr.Texture2D:
        tex = pr.load_texture_from_image(img)
        pr.unload_image(img)
        pr.set_texture_filter(tex, pr.TEXTURE_FILTER_BILINEAR)
        return tex

    def build(self):
        if self.loaded:
            return
        rng = random.Random(77)

        for variant, attr in ((0, "water_a"), (1, "water_b")):
            img = self._new_img(pr.Color(16, 58, 126, 255))
            for y in range(0, TEX_SIZE, 2):
                shade = int(10 * math.sin((y / TEX_SIZE) * math.pi))
                pr.image_draw_line(img, 0, y, TEX_SIZE, y, pr.Color(18 + shade, 64 + shade, 138 + shade, 255))
            for y in range(4, TEX_SIZE, 8):
                shift = 7 if variant else 0
                for x in range(shift, TEX_SIZE - 8, 14):
                    pr.image_draw_line(img, x, y, x + 8, y, pr.Color(92, 178, 252, 255))
                    pr.image_draw_pixel(img, x + 4, y - 1, pr.Color(200, 236, 255, 240))
            setattr(self, attr, self._finish(img))

        for variant, attr, base_rgb in ((0, "grass_a", (50, 92, 48)), (1, "grass_b", (56, 98, 52))):
            img_g = self._new_img(pr.Color(base_rgb[0], base_rgb[1], base_rgb[2], 255))
            for _ in range(60):  # tufts: small clusters of grass blades
                cx_t = rng.randint(2, TEX_SIZE - 3)
                cy_t = rng.randint(2, TEX_SIZE - 3)
                for _b in range(rng.randint(3, 7)):
                    px = min(TEX_SIZE - 2, max(1, cx_t + rng.randint(-2, 2)))
                    py = min(TEX_SIZE - 2, max(1, cy_t + rng.randint(-3, 1)))
                    r_ch = rng.random()
                    col = pr.Color(74, 124, 66, 255) if r_ch < 0.5 else (pr.Color(36, 70, 36, 255) if r_ch < 0.85 else pr.Color(150, 196, 96, 255))
                    pr.image_draw_pixel(img_g, px, py, col)
                    if r_ch > 0.85:
                        pr.image_draw_pixel(img_g, px, max(1, py - 1), col)
            for _ in range(14):  # soil patches
                pr.image_draw_rectangle(img_g, rng.randint(1, TEX_SIZE - 6), rng.randint(1, TEX_SIZE - 6), 3, 2, pr.Color(88, 74, 46, 110))
            setattr(self, attr, self._finish(img_g))

        img_s = self._new_img(pr.Color(190, 172, 120, 255))
        for _ in range(120):
            px = rng.randint(1, TEX_SIZE - 2)
            py = rng.randint(1, TEX_SIZE - 2)
            pr.image_draw_pixel(img_s, px, py, pr.Color(214, 196, 142, 255) if rng.random() < 0.5 else pr.Color(164, 146, 96, 255))
        self.sand = self._finish(img_s)

        img_h = self._new_img(pr.Color(82, 114, 72, 255))
        for _ in range(16):
            rx = rng.randint(4, TEX_SIZE - 10)
            ry = rng.randint(4, TEX_SIZE - 10)
            pr.image_draw_rectangle(img_h, rx, ry, 6, 4, pr.Color(122, 128, 134, 255))
            pr.image_draw_line(img_h, rx, ry, rx + 5, ry, pr.Color(175, 182, 188, 255))
        self.grass_high = self._finish(img_h)

        img_f = self._new_img(pr.Color(34, 42, 26, 255))
        for _ in range(95):
            pr.image_draw_pixel(img_f, rng.randint(1, TEX_SIZE - 2), rng.randint(1, TEX_SIZE - 2), pr.Color(128, 235, 65, 220))
        self.fallout_tex = self._finish(img_f)

        img_wf = self._new_img(pr.BLANK)
        pr.image_draw_rectangle(img_wf, 10, 6, 3, 36, pr.Color(215, 220, 228, 255))
        pr.image_draw_rectangle(img_wf, 13, 8, 25, 16, pr.WHITE)
        self.white_flag = self._finish(img_wf)

        # Build crisp procedural textures for all buildings (1x1 up to 3x3)
        for b_id, b_info in BI.items():
            if b_id == B_NONE:
                continue
            bw = max(1, b_info.footprint_w) * TEX_SIZE
            bh = max(1, b_info.footprint_h) * TEX_SIZE
            self.buildings[b_id] = self._make_building_tex(b_id, bw, bh)

        self.units["inf"] = self._make_unit_infantry()
        self.units["tank"] = self._make_unit_tank()
        self.units["jet"] = self._make_unit_jet()
        self.units["bomber"] = self._make_unit_bomber()
        self.units["missile"] = self._make_unit_missile()
        self.units["interceptor"] = self._make_unit_interceptor()

        self.minimap_img = pr.gen_image_color(MINIMAP_RES, MINIMAP_RES, pr.Color(12, 16, 24, 255))
        self.minimap_tex = pr.load_texture_from_image(self.minimap_img)
        pr.set_texture_filter(self.minimap_tex, pr.TEXTURE_FILTER_BILINEAR)
        self.minimap_dirty = True
        self.loaded = True

    def _make_building_tex(self, b_id: int, w: int, h: int) -> pr.Texture2D:
        img = self._new_img(pr.BLANK, w, h)
        pad = max(4, w // 14)
        # Drop shadow
        pr.image_draw_rectangle(img, pad + 3, pad + 4, w - pad * 2, h - pad * 2, pr.Color(12, 16, 20, 140))

        if b_id == B_CAPITOL:
            pr.image_draw_rectangle(img, pad, pad, w - pad * 2, h - pad * 2, pr.Color(42, 114, 58, 255))
            pr.image_draw_rectangle_lines(img, pad, pad, w - pad * 2, h - pad * 2, pr.GOLD)
            pr.image_draw_rectangle(img, pad + 10, pad + 16, w - pad * 2 - 20, h - pad * 2 - 28, pr.WHITE)
            pr.image_draw_rectangle_lines(img, pad + 10, pad + 16, w - pad * 2 - 20, h - pad * 2 - 28, pr.Color(65, 75, 95, 255))
            pr.image_draw_circle(img, w // 2, h // 2, min(w, h) // 6, pr.Color(215, 225, 240, 255))
        elif b_id == B_ARMY_BASE:
            # 3x3 Grand Army Base: tarmac compound, helipad, radar, barracks blocks, tank bay
            pr.image_draw_rectangle(img, pad, pad, w - pad * 2, h - pad * 2, pr.Color(56, 68, 52, 255))
            pr.image_draw_rectangle_lines(img, pad, pad, w - pad * 2, h - pad * 2, pr.Color(155, 185, 120, 255))
            # Barracks blocks
            pr.image_draw_rectangle(img, pad + 8, pad + 8, w // 3, h // 4, pr.Color(78, 102, 68, 255))
            pr.image_draw_rectangle(img, pad + 8, pad + 12 + h // 4, w // 3, h // 4, pr.Color(78, 102, 68, 255))
            # Armored motor pool
            pr.image_draw_rectangle(img, w // 2 + 4, pad + 10, w // 3, h // 3, pr.Color(68, 76, 86, 255))
            pr.image_draw_rectangle_lines(img, w // 2 + 4, pad + 10, w // 3, h // 3, pr.GOLD)
            # Helipad H
            hx, hy = int(w * 0.68), int(h * 0.70)
            pr.image_draw_circle(img, hx, hy, min(w, h) // 7, pr.Color(42, 46, 54, 255))
            pr.image_draw_circle_lines(img, hx, hy, min(w, h) // 7, pr.YELLOW)
        elif b_id == B_CHEM_PLANT:
            # 2x2 Chemical Plant: storage spheres, distillation towers, pipe network
            pr.image_draw_rectangle(img, pad, pad, w - pad * 2, h - pad * 2, pr.Color(48, 58, 72, 255))
            pr.image_draw_rectangle_lines(img, pad, pad, w - pad * 2, h - pad * 2, pr.Color(95, 215, 255, 255))
            pr.image_draw_circle(img, int(w * 0.32), int(h * 0.36), w // 6, pr.Color(210, 224, 238, 255))
            pr.image_draw_circle(img, int(w * 0.32), int(h * 0.68), w // 6, pr.Color(180, 200, 220, 255))
            pr.image_draw_rectangle(img, int(w * 0.56), int(h * 0.22), w // 4, int(h * 0.56), pr.Color(78, 142, 185, 255))
            pr.image_draw_line(img, int(w * 0.32), int(h * 0.36), int(w * 0.68), int(h * 0.36), pr.Color(255, 205, 65, 255))
        elif b_id == B_PLANT:
            # 2x2 Nuclear Reactor
            pr.image_draw_rectangle(img, pad, pad, w - pad * 2, h - pad * 2, pr.Color(86, 94, 108, 255))
            pr.image_draw_rectangle_lines(img, pad, pad, w - pad * 2, h - pad * 2, pr.Color(95, 255, 145, 255))
            pr.image_draw_circle(img, int(w * 0.32), int(h * 0.35), w // 6, pr.Color(190, 200, 212, 255))
            pr.image_draw_circle(img, int(w * 0.68), int(h * 0.35), w // 6, pr.Color(190, 200, 212, 255))
            pr.image_draw_circle(img, w // 2, int(h * 0.68), w // 5, pr.Color(55, 245, 135, 255))
        elif b_id == B_HEAVY_REFINERY:
            # 3x2 Heavy Refinery
            pr.image_draw_rectangle(img, pad, pad, w - pad * 2, h - pad * 2, pr.Color(58, 52, 48, 255))
            pr.image_draw_rectangle_lines(img, pad, pad, w - pad * 2, h - pad * 2, pr.ORANGE)
            for idx_t in range(4):
                tx = pad + 10 + idx_t * (w - pad * 2) // 4
                pr.image_draw_rectangle(img, tx, pad + 8, 14, h - pad * 2 - 16, pr.Color(168, 174, 184, 255))
                pr.image_draw_line(img, tx, pad + 14, tx + 14, pad + 14, pr.ORANGE)
        elif b_id == B_PARTICLE_FORGE:
            # 3x3 Particle Forge
            pr.image_draw_rectangle(img, pad, pad, w - pad * 2, h - pad * 2, pr.Color(26, 28, 48, 255))
            pr.image_draw_rectangle_lines(img, pad, pad, w - pad * 2, h - pad * 2, pr.GOLD)
            pr.image_draw_circle_lines(img, w // 2, h // 2, min(w, h) // 3, pr.Color(120, 225, 255, 255))
            pr.image_draw_circle_lines(img, w // 2, h // 2, min(w, h) // 4, pr.Color(235, 120, 255, 255))
            pr.image_draw_circle(img, w // 2, h // 2, min(w, h) // 8, pr.GOLD)
        elif b_id == B_ANTIMATTER:
            pr.image_draw_rectangle(img, pad, pad, w - pad * 2, h - pad * 2, pr.Color(30, 24, 52, 255))
            pr.image_draw_circle_lines(img, w // 2, h // 2, min(w, h) // 3, pr.Color(210, 110, 255, 255))
            pr.image_draw_circle(img, w // 2, h // 2, min(w, h) // 6, pr.Color(115, 240, 255, 255))
        elif b_id in (B_AIRBASE, B_AIRPORT, B_BOMBER_BASE):
            pr.image_draw_rectangle(img, pad, pad, w - pad * 2, h - pad * 2, pr.Color(44, 50, 62, 255))
            pr.image_draw_rectangle_lines(img, pad, pad, w - pad * 2, h - pad * 2, pr.SKYBLUE)
            pr.image_draw_rectangle(img, pad + 6, h // 2 - 6, w - pad * 2 - 12, 12, pr.Color(85, 92, 106, 255))
            pr.image_draw_line(img, pad + 10, h // 2, w - pad - 10, h // 2, pr.YELLOW)
        elif b_id in (B_STEEL, B_FACTORY_TANK):
            pr.image_draw_rectangle(img, pad, pad, w - pad * 2, h - pad * 2, pr.Color(72, 80, 96, 255))
            pr.image_draw_rectangle_lines(img, pad, pad, w - pad * 2, h - pad * 2, pr.Color(255, 155, 55, 255))
            pr.image_draw_rectangle(img, pad + 8, pad + 8, w // 3, h // 3, pr.Color(255, 125, 35, 255))
        elif b_id == B_HOUSE:
            pr.image_draw_rectangle(img, 6, 14, 36, 26, pr.Color(238, 226, 202, 255))
            pr.image_draw_rectangle(img, 4, 8, 40, 8, pr.Color(186, 56, 48, 255))
            pr.image_draw_rectangle(img, 20, 26, 8, 14, pr.Color(112, 68, 38, 255))
        elif b_id == B_FARM:
            pr.image_draw_rectangle(img, 5, 7, 38, 34, pr.Color(68, 52, 36, 255))
            for y_r in range(11, 38, 6):
                pr.image_draw_rectangle(img, 8, y_r, 32, 3, pr.Color(84, 198, 72, 255))
        elif b_id == B_WINDMILL:
            pr.image_draw_rectangle(img, 21, 16, 6, 24, pr.WHITE)
            pr.image_draw_circle(img, 24, 16, 4, pr.SKYBLUE)
        elif b_id == B_MINE:
            pr.image_draw_circle(img, 24, 25, 16, pr.Color(115, 120, 132, 255))
            pr.image_draw_rectangle(img, 17, 25, 14, 14, pr.Color(28, 30, 38, 255))
        elif b_id == B_OILRIG:
            pr.image_draw_line(img, 12, 40, 24, 6, pr.Color(75, 84, 98, 255))
            pr.image_draw_line(img, 36, 40, 24, 6, pr.Color(75, 84, 98, 255))
            pr.image_draw_line(img, 10, 15, 38, 22, pr.GOLD)
        elif b_id == B_LAB:
            pr.image_draw_rectangle(img, 8, 14, 32, 26, pr.Color(220, 238, 252, 255))
            pr.image_draw_circle(img, 24, 26, 7, pr.Color(48, 172, 248, 255))
        elif b_id == B_BARRACKS:
            pr.image_draw_rectangle(img, 6, 16, 36, 24, pr.Color(76, 108, 68, 255))
            pr.image_draw_rectangle_lines(img, 6, 16, 36, 24, pr.Color(165, 195, 130, 255))
        elif b_id == B_FORT:
            pr.image_draw_rectangle(img, 6, 10, 36, 30, pr.Color(142, 150, 164, 255))
            pr.image_draw_rectangle_lines(img, 6, 10, 36, 30, pr.Color(52, 58, 68, 255))
        elif b_id == B_OFFICE:
            pr.image_draw_rectangle(img, 8, 8, 32, 32, pr.Color(66, 112, 175, 255))
        elif b_id == B_SILO:
            pr.image_draw_rectangle(img, 15, 14, 18, 26, pr.Color(82, 88, 98, 255))
            pr.image_draw_circle(img, 24, 14, 5, pr.RED)
        elif b_id == B_ACADEMY:
            pr.image_draw_rectangle(img, 7, 14, 34, 26, pr.Color(150, 120, 82, 255))
        elif b_id == B_PARK:
            pr.image_draw_rectangle(img, 6, 8, 36, 32, pr.Color(55, 124, 64, 255))
            pr.image_draw_circle(img, 18, 20, 6, pr.Color(34, 88, 46, 255))
            pr.image_draw_circle(img, 30, 26, 6, pr.Color(34, 88, 46, 255))
        elif b_id == B_ORBITAL_CANNON:
            pr.image_draw_rectangle(img, pad, pad, w - pad * 2, h - pad * 2, pr.Color(48, 56, 74, 255))
            pr.image_draw_circle(img, w // 2, h // 2, min(w, h) // 4, pr.Color(95, 225, 255, 255))
        elif b_id == B_HOSPITAL:
            pr.image_draw_rectangle(img, pad, pad, w - pad * 2, h - pad * 2, pr.Color(236, 240, 244, 255))
            pr.image_draw_rectangle(img, w // 2 - 4, pad + 6, 8, h - pad * 2 - 12, pr.Color(220, 50, 60, 255))
            pr.image_draw_rectangle(img, pad + 6, h // 2 - 4, w - pad * 2 - 12, 8, pr.Color(220, 50, 60, 255))
        elif b_id == B_MARKET:
            pr.image_draw_rectangle(img, pad, pad + 8, w - pad * 2, h - pad * 2 - 8, pr.Color(150, 96, 60, 255))
            seg_w = max(2, (w - pad * 2) // 4)
            for k in range(4):
                pr.image_draw_rectangle(img, pad + k * seg_w, pad, seg_w, 10, pr.Color(255, 180, 40, 255) if k % 2 == 0 else pr.Color(220, 70, 70, 255))
        elif b_id == B_RADAR:
            pr.image_draw_rectangle(img, pad + 4, h - pad - 8, w - pad * 2 - 8, 8, pr.Color(70, 78, 92, 255))
            pr.image_draw_circle(img, w // 2, h // 2, min(w, h) // 4, pr.Color(120, 230, 150, 255))
            pr.image_draw_circle(img, w // 2, h // 2, min(w, h) // 9, pr.Color(20, 40, 30, 255))

        return self._finish(img)

    def _make_unit_infantry(self) -> pr.Texture2D:
        img = self._new_img(pr.BLANK)
        pr.image_draw_circle(img, 24, 14, 7, pr.Color(235, 225, 205, 255))
        pr.image_draw_rectangle(img, 18, 21, 12, 15, pr.Color(85, 135, 85, 255))
        return self._finish(img)

    def _make_unit_tank(self) -> pr.Texture2D:
        img = self._new_img(pr.BLANK)
        pr.image_draw_rectangle(img, 8, 24, 32, 12, pr.Color(68, 92, 62, 255))
        pr.image_draw_rectangle(img, 15, 16, 18, 9, pr.Color(92, 122, 82, 255))
        return self._finish(img)

    def _make_unit_jet(self) -> pr.Texture2D:
        img = self._new_img(pr.BLANK)
        pr.image_draw_rectangle(img, 21, 8, 6, 30, pr.Color(185, 215, 245, 255))
        return self._finish(img)

    def _make_unit_bomber(self) -> pr.Texture2D:
        img = self._new_img(pr.BLANK)
        pr.image_draw_rectangle(img, 20, 7, 8, 34, pr.Color(95, 102, 118, 255))
        pr.image_draw_rectangle(img, 4, 18, 40, 9, pr.Color(118, 126, 144, 255))
        return self._finish(img)

    def _make_unit_missile(self) -> pr.Texture2D:
        img = self._new_img(pr.BLANK)
        pr.image_draw_rectangle(img, 20, 8, 8, 26, pr.Color(235, 238, 245, 255))
        pr.image_draw_rectangle(img, 20, 8, 8, 7, pr.RED)
        return self._finish(img)

    def _make_unit_interceptor(self) -> pr.Texture2D:
        img = self._new_img(pr.BLANK)
        pr.image_draw_rectangle(img, 21, 9, 6, 24, pr.SKYBLUE)
        return self._finish(img)

    def rebuild_minimap(self, map_ref: List[List[Tile]], nations_ref: List[Nation]):
        if not self.loaded or self.minimap_img is None or self.minimap_tex is None or not map_ref:
            return
        ratio = W / float(MINIMAP_RES)
        for my in range(MINIMAP_RES):
            gy = min(H - 1, int(my * ratio))
            row = map_ref[gy]
            for mx in range(MINIMAP_RES):
                gx = min(W - 1, int(mx * ratio))
                tile = row[gx]
                o = tile.owner
                if o == -1:
                    c = pr.Color(24, 68, 138, 255)
                elif tile.fallout > 0:
                    c = pr.Color(125, 220, 60, 255)
                elif o == 0:
                    c = pr.Color(52, 82, 48, 255)
                else:
                    if o < len(nations_ref) and nations_ref[o].surrendered:
                        c = pr.WHITE
                    elif o == my_nation_id and TERRITORY_COLOR_PRESETS[settings.tile_color_idx][1] is not None:
                        c = _as_color(TERRITORY_COLOR_PRESETS[settings.tile_color_idx][1])
                    elif o < len(nations_ref):
                        c = _as_color(nations_ref[o].col)
                    else:
                        c = pr.RED
                pr.image_draw_pixel(self.minimap_img, mx, my, c)
        try:
            pr.update_texture(self.minimap_tex, self.minimap_img.data)
        except Exception:
            pass
        self.minimap_dirty = False

    def unload(self):
        if not self.loaded:
            return
        for tex in (
            self.water_a, self.water_b, self.grass_a, self.grass_b,
            self.grass_high, self.sand, self.fallout_tex, self.white_flag, self.minimap_tex,
        ):
            if tex is not None:
                try:
                    pr.unload_texture(tex)
                except Exception:
                    pass
        if self.minimap_img is not None:
            try:
                pr.unload_image(self.minimap_img)
            except Exception:
                pass
            self.minimap_img = None
        for tex in self.buildings.values():
            try:
                pr.unload_texture(tex)
            except Exception:
                pass
        for tex in self.units.values():
            try:
                pr.unload_texture(tex)
            except Exception:
                pass
        self.buildings.clear()
        self.units.clear()
        self.loaded = False


# ==============================================================================
# RAM-BACKED WORLD STORE FOR 2000x2000 & 10000x10000 WORLDS
# ==============================================================================
class RamWorldStore:
    def __init__(self, width: int, height: int, num_nations: int, seed: int = 1337):
        self.w = int(width)
        self.h = int(height)
        self.num_nations = int(num_nations)
        self.rng = np.random.default_rng(seed) if HAS_NUMPY else random.Random(seed)
        self.ram_chunk_cache: Dict[Tuple[int, int], object] = {}
        self.max_cached_chunks = 64

        if HAS_NUMPY:
            self.owner = np.zeros((self.h, self.w), dtype=np.int16)
            self.bldg = np.zeros((self.h, self.w), dtype=np.uint8)
            self.flags = np.zeros((self.h, self.w), dtype=np.uint8)
            self.fallout = np.zeros((self.h, self.w), dtype=np.uint8)
            self._generate_terrain_fast()
        else:
            self.owner = None

    def _generate_terrain_fast(self):
        ch = max(32, self.h // 16)
        cw = max(32, self.w // 16)
        coarse = self.rng.random((ch, cw), dtype=np.float32)
        rep_y = max(1, (self.h + ch - 1) // ch)
        rep_x = max(1, (self.w + cw - 1) // cw)
        elev_field = np.repeat(np.repeat(coarse, rep_y, axis=0), rep_x, axis=1)[:self.h, :self.w]
        fine = self.rng.random((self.h, self.w), dtype=np.float32) * 0.25
        hmap = elev_field * 0.75 + fine

        water_mask = hmap < 0.23
        high_mask = hmap > 0.72
        self.owner[water_mask] = -1
        self.flags[high_mask] |= 1

    def invalidate_chunk_for_tile(self, gx: int, gy: int, chunk_size: int = 128):
        self.ram_chunk_cache.pop((gx // chunk_size, gy // chunk_size), None)

    def place_nations_ffa(self, total_nations: int) -> List[Tuple[int, int]]:
        if not HAS_NUMPY:
            return []
        self.ram_chunk_cache.clear()
        land_ys, land_xs = np.where(self.owner >= 0)
        if len(land_xs) == 0:
            self.owner[self.h // 2, self.w // 2] = 1
            return [(self.w // 2, self.h // 2)]

        count = min(total_nations, len(land_xs))
        idxs = self.rng.choice(len(land_xs), size=count, replace=False)
        coords: List[Tuple[int, int]] = []
        for n_id, idx in enumerate(idxs, start=1):
            x = int(land_xs[idx])
            y = int(land_ys[idx])
            self.owner[y, x] = n_id
            self.bldg[y, x] = B_CAPITOL
            y0, y1 = max(0, y - 2), min(self.h, y + 3)
            x0, x1 = max(0, x - 2), min(self.w, x + 3)
            patch = self.owner[y0:y1, x0:x1]
            patch[patch == 0] = n_id
            coords.append((x, y))
        return coords

    def recompute_nation_tile_counts(self, nations_list: List[Nation]):
        if not HAS_NUMPY:
            return
        valid = self.owner[self.owner > 0].ravel()
        counts = np.bincount(valid.astype(np.int64), minlength=len(nations_list))
        for i in range(1, len(nations_list)):
            n = nations_list[i]
            n.tiles = int(counts[i]) if i < len(counts) else 0
            if n.tiles <= 0 and i != my_nation_id:
                n.alive = False


# ==============================================================================
# GLOBAL RUNTIME STATE
# ==============================================================================
settings = Settings()
settings.load()
atlas = TextureAtlas()

current_state = STATE_MENU
campaign_level = 1
highest_unlocked_level = 1
is_multiplayer_match = False
cheat_mode = False
game_map: List[List[Tile]] = [[Tile() for _ in range(W)] for _ in range(H)]
nations: List[Nation] = [Nation() for _ in range(5)]
my_nation_id = 1
map_stats_dirty = True
cached_building_counts: List[List[int]] = [[0] * B_COUNT for _ in range(5)]
cached_tile_counts: List[int] = [0] * 5
cached_building_positions: List[List[List[Tuple[int, int]]]] = [[[] for _ in range(B_COUNT)] for _ in range(5)]
runtime_errors_reported = set()
minimap_refresh_elapsed = 0.0
autosave_timer = 0.0
screen_shake = 0.0

level_target_tiles = 650
level_start_tiles = 25
level_elapsed_time = 0.0
last_level_reward_money = 0
last_level_reward_sci = 0
last_level_reward_am = 0

cam_x = 18.0
cam_y = 198.0
tile_zoom = 26.0
is_panning = False
pan_last_mouse = pr.Vector2(0.0, 0.0)

current_tab = 0
selected_tool = B_HOUSE
claim_brush_size = 1  # 1x1 up to 10x10!
selected_recipe_idx = 0
periodic_scroll_row = 0
active_craft_jobs: List[ActiveCraftJob] = []

speed_idx = 1
paused = False
tick_acc = 0.0
anim_time = 0.0
activity_timer = 0.0
SPEEDS = [0.0, 1.0, 2.0, 4.0]

log_messages: List[str] = []
particles: List[Particle] = []
floating_texts: List[FloatingText] = []
moving_units: List[MovingUnit] = []
detonations: List[NukeDetonation] = []
blasts: List[Blast] = []
build_pop: Dict[Tuple[int, int], float] = {}
screen_flash = 0.0
flash_rgb = (255, 244, 220)
view_shake_x = 0.0
view_shake_y = 0.0
zoom_target = 26.0
zoom_last = 26.0
zoom_anchor = None
cam_goal = None
ui_dt = 0.016
btn_hover: Dict[Tuple[int, int, int], float] = {}

# Custom / Huge World Runtime Flags
active_world_mode_id = "survival"
active_creative_mode = False
active_hardcore_mode = False
active_ffa_mode = False
huge_world_active = False
ai_batch_cursor = 2
ram_world: Optional[RamWorldStore] = None

# Networking
net_is_host = False
net_socket: Optional[socket.socket] = None
net_conn: Optional[socket.socket] = None
net_ip_input = "26."
net_status = "Disconnected"
net_incoming: "queue.Queue[str]" = queue.Queue()
net_lock = threading.Lock()


def note(fmt: str, *args):
    text = fmt % args if args else fmt
    log_messages.append(text)
    if len(log_messages) > 60:
        log_messages.pop(0)


def invalidate_map_stats():
    global map_stats_dirty
    map_stats_dirty = True


def get_map_stats():
    global map_stats_dirty, cached_building_counts, cached_tile_counts, cached_building_positions
    n_len = len(nations)
    if map_stats_dirty or len(cached_tile_counts) != n_len:
        cached_building_counts = [[0] * B_COUNT for _ in range(n_len)]
        cached_tile_counts = [0] * n_len
        cached_building_positions = [[[] for _ in range(B_COUNT)] for _ in range(n_len)]
        if not huge_world_active and game_map:
            for y, row in enumerate(game_map):
                for x, tile in enumerate(row):
                    owner = tile.owner
                    if not 1 <= owner < n_len:
                        continue
                    cached_tile_counts[owner] += 1
                    b = tile.b
                    if 0 <= b < B_COUNT and tile.anchor_dx == 0 and tile.anchor_dy == 0:
                        cached_building_counts[owner][b] += 1
                        cached_building_positions[owner][b].append((x, y))
        map_stats_dirty = False
    return cached_building_counts, cached_tile_counts


def get_building_positions(owner: int, building: int) -> List[Tuple[int, int]]:
    if not (1 <= owner < len(nations) and 0 <= building < B_COUNT):
        return []
    get_map_stats()
    return cached_building_positions[owner][building]


def report_runtime_error(scope: str, exc: Exception):
    key = (scope, type(exc).__name__, str(exc)[:160])
    if key in runtime_errors_reported:
        return
    runtime_errors_reported.add(key)
    print(f"[{scope}] {type(exc).__name__}: {exc}")
    note("%s error (logged once)", scope)


def refill_creative_or_cheat():
    if current_state != STATE_CAMPAIGN:
        return
    if not (cheat_mode or active_creative_mode):
        return
    if is_multiplayer_match:
        return
    p = nations[my_nation_id]
    p.money = 999999.0
    p.food = 999999.0
    p.mats = 999999.0
    p.steel = 999999.0
    p.oil = 999999.0
    p.science = 999999.0
    p.antimatter = 999.0
    p.infantry = 9999
    p.tanks = 9999
    p.artillery = 9999
    p.jets = 999
    p.bombers = 999
    p.icbms = 99
    p.interceptors = 99
    for sym in ALL_SYMBOLS:
        p.elements[sym] = 99


# ==============================================================================
# CUSTOM FONT-STYLED RENDERING HELPERS
# ==============================================================================
def _get_font_cfg():
    idx = max(0, min(len(FONT_STYLES) - 1, int(settings.font_style_idx)))
    return FONT_STYLES[idx]


def draw_text_safe(text: str, x: float, y: float, font_size: int, color: pr.Color):
    _, _, scale_mult, spacing, shadow, bold_outline = _get_font_cfg()
    s = str(text)
    sz = max(9, int(round(font_size * scale_mult)))
    c = _as_color(color)
    ix, iy = int(x), int(y)
    if shadow:
        pr.draw_text_ex(pr.get_font_default(), s, pr.Vector2(float(ix + 1), float(iy + 1)), float(sz), spacing, pr.Color(8, 10, 16, 200))
    if bold_outline:
        pr.draw_text_ex(pr.get_font_default(), s, pr.Vector2(float(ix + 1), float(iy)), float(sz), spacing, c)
    pr.draw_text_ex(pr.get_font_default(), s, pr.Vector2(float(ix), float(iy)), float(sz), spacing, c)


def draw_text_fit(text: str, x: float, y: float, max_w: float, font_size: int, color: pr.Color, min_size: int = 10):
    _, _, scale_mult, spacing, shadow, bold_outline = _get_font_cfg()
    s = str(text)
    sz = max(min_size, int(round(font_size * scale_mult)))
    font = pr.get_font_default()
    while sz > min_size and pr.measure_text_ex(font, s, float(sz), spacing).x > max_w:
        sz -= 1
    c = _as_color(color)
    ix, iy = int(x), int(y)
    if shadow:
        pr.draw_text_ex(font, s, pr.Vector2(float(ix + 1), float(iy + 1)), float(sz), spacing, pr.Color(8, 10, 16, 200))
    if bold_outline:
        pr.draw_text_ex(font, s, pr.Vector2(float(ix + 1), float(iy)), float(sz), spacing, c)
    pr.draw_text_ex(font, s, pr.Vector2(float(ix), float(iy)), float(sz), spacing, c)


def draw_button(
    rect: pr.Rectangle,
    text: str,
    active: bool = False,
    disabled: bool = False,
    font_size: int = 14,
    danger: bool = False,
) -> bool:
    global menu_anim_n
    if menu_anim_on:
        idx = menu_anim_n
        menu_anim_n += 1
        kk = max(0.0, min(1.0, (menu_anim_t - idx * 0.05) / 0.45))
        rect = pr.Rectangle(rect.x + (1.0 - fx_ease_out(kk)) * -160.0, rect.y, rect.width, rect.height)
    mouse = pr.get_mouse_position()
    hot = (not disabled) and pr.check_collision_point_rec(mouse, rect)
    theme = THEMES[max(0, min(len(THEMES) - 1, int(settings.theme_idx)))]
    key = (int(rect.x), int(rect.y), int(rect.width))
    hv = btn_hover.get(key, 0.0)
    hv += ((1.0 if hot else 0.0) - hv) * min(1.0, ui_dt * 14.0)
    if len(btn_hover) > 700:
        btn_hover.clear()
    btn_hover[key] = hv
    pressed = hot and pr.is_mouse_button_down(pr.MOUSE_BUTTON_LEFT)

    def _mix(c1, c2):
        return pr.Color(int(c1[0] + (c2[0] - c1[0]) * hv), int(c1[1] + (c2[1] - c1[1]) * hv), int(c1[2] + (c2[2] - c1[2]) * hv), 255)

    if disabled:
        bg = TH("card")
        fg = TH("dim")
    elif danger:
        bg = _mix(theme["danger"], [min(255, v + 36) for v in theme["danger"]])
        fg = pr.WHITE
    elif active:
        bg = _mix(theme["btn_on"], [min(255, v + 14) for v in theme["btn_on"]])
        fg = pr.WHITE
    elif hot or hv > 0.4:
        bg = _mix(theme["btn"], theme["btn_hot"])
        fg = pr.WHITE
    else:
        bg = _mix(theme["btn"], theme["btn_hot"])
        fg = TH("text")
    if pressed:
        bg = pr.Color(max(0, bg.r - 22), max(0, bg.g - 22), max(0, bg.b - 22), 255)
        rect = pr.Rectangle(rect.x, rect.y + 1.0, rect.width, rect.height)

    pr.draw_rectangle_rounded(rect, 0.16, 6, bg)
    if hv > 0.02 and not disabled:
        pr.draw_rectangle(int(rect.x + 2), int(rect.y + 4), 3, max(2, int(rect.height - 8)), TH("accent", int(255 * hv)))
    border = pr.RED if danger else (TH("accent") if active else (TH("accent2") if hot else TH("card_edge")))
    pr.draw_rectangle_rounded_lines_ex(rect, 0.16, 6, 1.5, border)
    pad_x = 8.0
    text_y = rect.y + (rect.height - font_size) / 2.0
    draw_text_fit(text, rect.x + pad_x, text_y, max(20.0, rect.width - pad_x * 2.0), font_size, fg, min_size=10)
    return hot and (not ui_locked) and pr.is_mouse_button_pressed(pr.MOUSE_BUTTON_LEFT)


# ==============================================================================
# PER-TAB SEARCH BARS
# ==============================================================================
SEARCH_MAX_LEN = 24
tab_search: List[str] = [""] * 8
search_focus_tab = -1


def search_query(tab_idx: int) -> str:
    return tab_search[max(0, min(len(tab_search) - 1, tab_idx))].strip().lower()


def text_matches(query: str, *fields) -> bool:
    """True when every word of the query appears somewhere in the given fields."""
    if not query:
        return True
    hay = " ".join(str(f) for f in fields).lower()
    return all(tok in hay for tok in query.split())


def draw_search_bar(rect: pr.Rectangle, tab_idx: int, hint: str, shown: int = 0, total: int = 0):
    global search_focus_tab
    mouse = pr.get_mouse_position()
    hot = pr.check_collision_point_rec(mouse, rect)
    clear_rect = pr.Rectangle(rect.x + rect.width - 24.0, rect.y + 3.0, 21.0, rect.height - 6.0)
    has_text = bool(tab_search[tab_idx])

    if (not ui_locked) and pr.is_mouse_button_pressed(pr.MOUSE_BUTTON_LEFT):
        if has_text and pr.check_collision_point_rec(mouse, clear_rect):
            tab_search[tab_idx] = ""
            search_focus_tab = tab_idx
        elif hot:
            search_focus_tab = tab_idx
        elif search_focus_tab == tab_idx:
            search_focus_tab = -1

    focused = search_focus_tab == tab_idx
    if focused:
        ctrl = pr.is_key_down(pr.KEY_LEFT_CONTROL) or pr.is_key_down(pr.KEY_RIGHT_CONTROL)
        while True:
            ch = pr.get_char_pressed()
            if ch == 0:
                break
            cur = tab_search[tab_idx]
            if ctrl or not (32 <= ch <= 126) or len(cur) >= SEARCH_MAX_LEN:
                continue
            if ch == 32 and not cur:
                continue
            tab_search[tab_idx] = cur + chr(ch)
        repeat_fn = getattr(pr, "is_key_pressed_repeat", None)
        if pr.is_key_pressed(pr.KEY_BACKSPACE) or (repeat_fn is not None and repeat_fn(pr.KEY_BACKSPACE)):
            tab_search[tab_idx] = "" if ctrl else tab_search[tab_idx][:-1]
        if pr.is_key_pressed(pr.KEY_ENTER) or pr.is_key_pressed(pr.KEY_KP_ENTER) or pr.is_key_pressed(pr.KEY_ESCAPE):
            search_focus_tab = -1
            focused = False
        has_text = bool(tab_search[tab_idx])

    border = TH("accent") if focused else (TH("accent2") if hot else TH("card_edge"))
    pr.draw_rectangle_rounded(rect, 0.25, 6, TH("input"))
    pr.draw_rectangle_rounded_lines_ex(rect, 0.25, 6, 1.5, border)

    # magnifier icon
    mx = rect.x + 14.0
    my = rect.y + rect.height / 2.0 - 1.0
    pr.draw_circle_lines(int(mx), int(my), 5.0, border)
    pr.draw_line_ex(pr.Vector2(mx + 3.5, my + 3.5), pr.Vector2(mx + 8.0, my + 8.0), 2.0, border)

    # right side: clear button + result counter
    right_edge = rect.x + rect.width - 6.0
    if has_text:
        chot = pr.check_collision_point_rec(mouse, clear_rect)
        pr.draw_rectangle_rounded(clear_rect, 0.3, 4, TH("btn_hot") if chot else TH("btn"))
        draw_text_fit("x", clear_rect.x + 7, clear_rect.y + 3, clear_rect.width - 8, 12, TH("text"), min_size=10)
        right_edge = clear_rect.x - 4.0
    if total > 0:
        cnt = f"{shown}/{total}"
        cw = float(pr.measure_text(cnt, 11))
        cnt_col = TH("warn") if (has_text and shown == 0) else TH("dim")
        draw_text_fit(cnt, right_edge - cw, rect.y + (rect.height - 11) / 2.0, cw + 4, 11, cnt_col, min_size=9)
        right_edge -= cw + 8.0

    tx = rect.x + 28.0
    tw = max(30.0, right_edge - tx)
    ty = rect.y + (rect.height - 12) / 2.0
    blink = focused and int(anim_time * 2.0) % 2 == 0
    if tab_search[tab_idx]:
        draw_text_fit(tab_search[tab_idx] + ("|" if blink else ""), tx, ty, tw, 12, TH("text"), min_size=10)
    else:
        draw_text_fit(hint, tx + (4 if focused else 0), ty, tw, 12, TH("dim"), min_size=9)
        if blink:
            draw_text_fit("|", tx, ty, 8, 12, TH("accent"), min_size=10)


def draw_item_grid(items, x0: float, y: float, inner_w: float, col_gap: float = 8.0, h: float = 27.0, step: float = 31.0):
    """items = [(label, active, danger, wide)]. Returns the clicked index or None."""
    col_w = (inner_w - col_gap) / 2.0
    col = 0
    row_y = y
    clicked = None
    for idx, (label, active, danger, wide) in enumerate(items):
        if wide:
            if col == 1:
                col = 0
                row_y += step
            rect = pr.Rectangle(x0, row_y, inner_w, h)
            row_y += step
        else:
            rect = pr.Rectangle(x0 + col * (col_w + col_gap), row_y, col_w, h)
            col += 1
            if col == 2:
                col = 0
                row_y += step
        if draw_button(rect, label, active, font_size=11, danger=danger):
            clicked = idx
    return clicked

# ==============================================================================
# CLAIM AREA PRICING (1x1 UP TO 10x10 LIMIT WITH PROGRESSIVE SCALING)
# ==============================================================================
def single_tile_claim_cost(owner_id: int) -> float:
    mult = 1.0 + (campaign_level - 1) * 0.04
    if 1 <= owner_id < len(nations) and nations[owner_id].tech_logistics:
        mult *= 0.85
    return (20.0 + nations[owner_id].tiles * 1.15) * mult


def claim_brush_cost(owner_id: int, brush_size: int) -> float:
    sz = max(1, min(10, int(brush_size)))
    tile_count = sz * sz
    # Progressive area multiplier: larger claims cost noticeably more per tile!
    bulk_surcharge = 1.0 + (sz - 1) * 0.22
    return single_tile_claim_cost(owner_id) * tile_count * bulk_surcharge


def get_building_cost(b_type: int, owner_id: Optional[int] = None) -> Tuple[int, int, int, int]:
    info = BI.get(b_type, BI[B_NONE])
    mult = 1.0 + (campaign_level - 1) * 0.04
    if owner_id and 1 <= owner_id < len(nations) and nations[owner_id].tech_logistics:
        mult *= 0.85
    return (
        int(info.cost * mult),
        int(info.mats * mult),
        int(info.steel * mult),
        int(info.oil * mult),
    )


def inb(x: int, y: int) -> bool:
    return 0 <= x < W and 0 <= y < H


def adj(x: int, y: int, owner: int) -> bool:
    if huge_world_active and ram_world is not None and HAS_NUMPY:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if inb(nx, ny) and int(ram_world.owner[ny, nx]) == owner:
                return True
        return False
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        nx, ny = x + dx, y + dy
        if inb(nx, ny) and game_map[ny][nx].owner == owner:
            return True
    return False


def center_camera_on(gx: float, gy: float, layout: Layout, smooth: bool = False):
    global cam_x, cam_y, cam_goal
    vis_w = layout.map_area_w / tile_zoom
    vis_h = layout.win_h / tile_zoom
    nx = max(0.0, min(max(0.0, float(W) - vis_w), gx - vis_w * 0.5))
    ny = max(0.0, min(max(0.0, float(H) - vis_h), gy - vis_h * 0.5))
    if smooth:
        cam_goal = (nx, ny)
    else:
        cam_goal = None
        cam_x, cam_y = nx, ny


# ==============================================================================
# CHEMICAL PLANT & REACTOR CRAFTING LOGIC + ANIMATIONS
# ==============================================================================
def start_craft_job(owner_id: int, recipe: CraftRecipe) -> bool:
    p = nations[owner_id]
    positions = get_building_positions(owner_id, recipe.facility)
    if not positions and not huge_world_active:
        note("Build a %s first!", BI[recipe.facility].name)
        return False

    if not (cheat_mode or active_creative_mode):
        if p.money < recipe.money_cost:
            note("Need $%d for %s.", recipe.money_cost, recipe.name)
            return False
        for sym, req_amt in recipe.inputs.items():
            if p.elements.get(sym, 0) < req_amt:
                note("Need %d %s (%s) for %s!", req_amt, sym, SYMBOL_TO_INFO[sym][2], recipe.name)
                return False
        p.money -= recipe.money_cost
        for sym, req_amt in recipe.inputs.items():
            p.elements[sym] = max(0, p.elements.get(sym, 0) - req_amt)

    fx, fy = positions[0] if positions else (p.capitol_x, p.capitol_y)
    info = BI[recipe.facility]
    gx = fx + info.footprint_w * 0.5
    gy = fy + info.footprint_h * 0.5
    active_craft_jobs.append(ActiveCraftJob(recipe_id=recipe.id, gx=gx, gy=gy, elapsed=0.0, duration=recipe.duration))
    spawn_particles(gx, gy, pr.Color(*recipe.color, 255), 14, ring=True)
    add_popup(gx, gy - 0.4, f"SYNTHESIZING: {recipe.name}", pr.Color(*recipe.color, 255))
    note("Started %s in %s!", recipe.name, recipe.facility_label)
    return True


def update_craft_jobs(dt: float):
    if not active_craft_jobs:
        return
    p = nations[my_nation_id]
    recipe_map = {r.id: r for r in CRAFT_RECIPES}
    remaining: List[ActiveCraftJob] = []
    for job in active_craft_jobs:
        job.elapsed += dt
        rec = recipe_map.get(job.recipe_id)
        if rec is None:
            continue
        # Emit lively process particles while running
        if random.random() < dt * 8.0:
            spawn_particles(
                job.gx + random.uniform(-0.6, 0.6),
                job.gy + random.uniform(-0.6, 0.6),
                pr.Color(*rec.color, 220),
                count=1,
                ring=(random.random() < 0.4),
            )
        if job.elapsed >= job.duration:
            for out_sym, amt in rec.outputs_elem.items():
                p.elements[out_sym] = p.elements.get(out_sym, 0) + amt
            for res_attr, val in rec.outputs_res.items():
                if res_attr in ("icbms", "tanks"):
                    setattr(p, res_attr, int(getattr(p, res_attr) + val))
                else:
                    setattr(p, res_attr, float(getattr(p, res_attr) + val))
            spawn_particles(job.gx, job.gy, pr.GOLD, 18, ring=True)
            add_popup(job.gx, job.gy - 0.5, f"COMPLETED: {rec.name}!", pr.GOLD)
            note("Craft completed: %s!", rec.name)
        else:
            remaining.append(job)
    active_craft_jobs[:] = remaining


# ==============================================================================
# PARTICLES, UNITS, DETONATIONS & VISUAL SIMULATION
# ==============================================================================
def add_popup(gx: float, gy: float, text: str, col):
    if len(floating_texts) < 45:
        floating_texts.append(FloatingText(gx=gx, gy=gy, text=text, color=_as_color(col), life=1.35))


def spawn_particles(gx: float, gy: float, col, count: int = 6, ring: bool = False):
    if not settings.particles or len(particles) > 300:
        return
    safe_col = _as_color(col)
    for _ in range(min(count, 300 - len(particles))):
        particles.append(
            Particle(
                gx=gx,
                gy=gy,
                vx=random.uniform(-3.0, 3.0),
                vy=random.uniform(-3.8, -0.5),
                life=1.0,
                max_life=random.uniform(0.5, 1.15),
                color=safe_col,
                size=random.uniform(2.5, 5.5),
                ring=ring,
            )
        )


# ==============================================================================
# FX ENGINE: missiles, nuclear explosions, aircraft, clouds, day/night, UI motion
# ==============================================================================
def fxc(r, g, b, a=255) -> pr.Color:
    return pr.Color(max(0, min(255, int(r))), max(0, min(255, int(g))), max(0, min(255, int(b))), max(0, min(255, int(a))))


def fx_lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def fx_lerp3(c1, c2, t: float):
    t = max(0.0, min(1.0, t))
    return (fx_lerp(c1[0], c2[0], t), fx_lerp(c1[1], c2[1], t), fx_lerp(c1[2], c2[2], t))


def fx_ease_out(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3


def fx_back(t: float) -> float:
    t = max(0.0, min(1.0, t))
    c1 = 1.70158
    c3 = c1 + 1.0
    return 1.0 + c3 * (t - 1.0) ** 3 + c1 * (t - 1.0) ** 2


def fx_level() -> int:
    """3 = ultra (everything), 2 = high, 1 = medium, 0 = potato (minimal effects)."""
    return 3 - max(0, min(3, int(settings.texture_quality_idx)))


WAVE_TINT = [fxc(205 + 50 * math.sin(2.0 * math.pi * i / 64.0), 215 + 40 * math.sin(2.0 * math.pi * i / 64.0), 255) for i in range(64)]
WAVE_PLAIN = [fxc(22 + 8 * math.sin(2.0 * math.pi * i / 64.0), 70 + 14 * math.sin(2.0 * math.pi * i / 64.0), 142 + 22 * math.sin(2.0 * math.pi * i / 64.0)) for i in range(64)]
FOAM_A = [int(18 + 30 * (0.5 + 0.5 * math.sin(2.0 * math.pi * i / 32.0))) for i in range(32)]
FALLOUT_PULSE = [fxc(150 + 60 * math.sin(2.0 * math.pi * i / 32.0), 235 + 20 * math.sin(2.0 * math.pi * i / 32.0), 120) for i in range(32)]
TRAIL_KINDS = ("missile", "interceptor", "jet", "bomber")


def w2s(gx: float, gy: float):
    return (gx - cam_x) * tile_zoom + view_shake_x, (gy - cam_y) * tile_zoom + view_shake_y


def owner_at(x: int, y: int) -> int:
    if not inb(x, y):
        return -1
    if huge_world_active and ram_world is not None and HAS_NUMPY:
        return int(ram_world.owner[y, x])
    return game_map[y][x].owner


def add_shake(amount: float, gx: float, gy: float):
    global screen_shake
    if not settings.screen_shake_enabled:
        return
    lay = compute_layout()
    vis_w = lay.map_area_w / tile_zoom
    vis_h = lay.win_h / tile_zoom
    d = math.hypot(gx - (cam_x + vis_w * 0.5), gy - (cam_y + vis_h * 0.5))
    f = max(0.25, 1.0 - d / (max(vis_w, vis_h) * 1.5))
    screen_shake = max(screen_shake, amount * f)


def add_flash(amount: float, gx: float, gy: float, rgb=(255, 244, 220)):
    global screen_flash, flash_rgb
    lay = compute_layout()
    vis_w = lay.map_area_w / tile_zoom
    vis_h = lay.win_h / tile_zoom
    d = math.hypot(gx - (cam_x + vis_w * 0.5), gy - (cam_y + vis_h * 0.5))
    f = max(0.3, 1.0 - d / (max(vis_w, vis_h) * 1.8))
    if amount * f > screen_flash:
        screen_flash = amount * f
        flash_rgb = rgb


def spawn_debris(gx: float, gy: float, count: int, speed: float = 9.0, palette=None):
    if not settings.particles:
        return
    palette = palette or [(255, 230, 140), (255, 170, 60), (255, 110, 40), (220, 70, 30)]
    count = max(2, int(count * (0.25 + 0.25 * fx_level())))
    for _ in range(count):
        if len(particles) > 900:
            break
        a = random.uniform(0.0, 2.0 * math.pi)
        sp = random.uniform(0.25, 1.0) * speed
        col = random.choice(palette)
        life = random.uniform(0.6, 1.8)
        particles.append(Particle(
            gx, gy, math.cos(a) * sp, math.sin(a) * sp - random.uniform(0.0, 2.5), life, life,
            fxc(col[0], col[1], col[2], 255), random.uniform(1.8, 4.6), False,
            gravity=random.uniform(2.0, 6.0), drag=1.2, glow=True,
        ))


def _glow(sx: float, sy: float, radius: float, rgb, alpha: float, steps: int = 5):
    """Soft glow from stacked circles (call inside additive blend mode)."""
    if radius < 1.0 or alpha <= 1.0:
        return
    for k in range(steps):
        f = 1.0 - k * (0.8 / steps)
        pr.draw_circle(int(sx), int(sy), radius * f, fxc(rgb[0], rgb[1], rgb[2], alpha * 1.5 / steps))


def _tri(a, b, c, col):
    va, vb, vc = pr.Vector2(a[0], a[1]), pr.Vector2(b[0], b[1]), pr.Vector2(c[0], c[1])
    pr.draw_triangle(va, vb, vc, col)
    pr.draw_triangle(va, vc, vb, col)


# ------------------------------------------------------------------ unit motion
def unit_pos(u: MovingUnit, prog: float):
    """Returns (gx, gy, altitude in tiles) for a moving unit at progress 0..1."""
    prog = max(0.0, min(1.0, prog))
    if u.kind == "orbital_beam":
        return u.tx, u.ty, 0.0
    p = prog ** 1.25 if u.kind in ("missile", "interceptor") else prog
    gx = u.sx + (u.tx - u.sx) * p
    gy = u.sy + (u.ty - u.sy) * p
    alt = 0.0
    if u.arc > 0.0 or u.alt_end != 0.0:
        alt = u.alt_end * p + (math.sin(math.pi * p) ** 0.85) * u.arc
    return gx, gy, alt


def spawn_unit_action(
    owner: int, kind: str, sx: float, sy: float, tx: float, ty: float,
    speed: float = 12.0, payload: int = 0, send_inf: int = 0, send_tanks: int = 0, send_art: int = 0,
):
    if len(moving_units) > 160:
        moving_units.pop(0)
    dist = math.hypot(tx - sx, ty - sy)
    life = max(0.35, min(6.0, dist / max(1.0, speed)))
    arc = 0.0
    if kind == "missile":
        life = max(3.2, min(7.5, dist / 14.0))
        arc = max(5.0, min(28.0, dist * 0.22))
    elif kind == "orbital_beam":
        life = 1.8
    elif kind == "bomber":
        life = max(1.8, min(6.5, dist / max(1.0, speed)))
    elif kind == "jet":
        life = max(1.0, min(5.0, dist / max(1.0, speed)))
    mu = MovingUnit(owner, kind, sx, sy, tx, ty, speed, life, payload, send_inf, send_tanks, send_art)
    mu.sx, mu.sy, mu.total, mu.arc, mu.gx, mu.gy = sx, sy, life, arc, sx, sy
    if kind == "missile":
        town = owner_at(int(tx), int(ty))
        if 1 <= town < len(nations) and town != owner and getattr(nations[town], "tech_abm", False) and random.random() < (0.80 if getattr(nations[town], "has_radar", False) else 0.55):
            mu.intercept = True
        blasts.append(Blast(sx, sy, 0.0, 0.0, 1.5, 2.2, "launch"))
        add_shake(0.5, sx, sy)
        add_popup(int(sx), int(sy), "LAUNCH!", pr.Color(255, 120, 60, 255))
    moving_units.append(mu)


def _destroy_building_at(x: int, y: int) -> bool:
    t = game_map[y][x]
    if t.b == B_NONE or t.b == B_CAPITOL:
        return False
    btype = t.b
    ax, ay = x + t.anchor_dx, y + t.anchor_dy
    if not inb(ax, ay):
        ax, ay = x, y
    info = BI.get(btype)
    fw, fh = (max(1, info.footprint_w), max(1, info.footprint_h)) if info else (1, 1)
    for dy in range(fh):
        for dx in range(fw):
            nx, ny = ax + dx, ay + dy
            if inb(nx, ny):
                tt = game_map[ny][nx]
                if tt.b == btype:
                    tt.b = B_NONE
                    tt.anchor_dx = 0
                    tt.anchor_dy = 0
                    tt.meltdown = 0.0
    return True


def strike_area(attacker_id: int, cx: int, cy: int, radius: int, kind: str) -> int:
    """Conventional strike: wipes enemy buildings in a circle and thins their armies."""
    hit_owners = set()
    if huge_world_active and ram_world is not None and HAS_NUMPY:
        y0, y1 = max(0, cy - radius), min(H, cy + radius + 1)
        x0, x1 = max(0, cx - radius), min(W, cx + radius + 1)
        patch = ram_world.owner[y0:y1, x0:x1]
        mask = (patch > 0) & (patch != attacker_id) & (ram_world.bldg[y0:y1, x0:x1] != B_CAPITOL)
        for o in np.unique(patch[(patch > 0) & (patch != attacker_id)]).tolist():
            hit_owners.add(int(o))
        ram_world.bldg[y0:y1, x0:x1][mask] = B_NONE
        ram_world.ram_chunk_cache.clear()
    else:
        for dy in range(-radius, radius + 1):
            for dx in range(-radius, radius + 1):
                if dx * dx + dy * dy > radius * radius + 1:
                    continue
                x, y = cx + dx, cy + dy
                if not inb(x, y):
                    continue
                t = game_map[y][x]
                if t.owner <= 0 or t.owner == attacker_id:
                    continue
                hit_owners.add(t.owner)
                if t.b != B_NONE:
                    _destroy_building_at(x, y)
        invalidate_map_stats()
        atlas.minimap_dirty = True
    f = 0.78 if kind == "orbital" else (0.90 if kind == "bomber" else 0.95)
    for o in hit_owners:
        if 0 < o < len(nations):
            nations[o].infantry = int(nations[o].infantry * f)
            nations[o].tanks = int(nations[o].tanks * f)
    add_popup(cx, cy, "DIRECT HIT!" if hit_owners else "MISSED", pr.ORANGE if hit_owners else pr.LIGHTGRAY)
    return len(hit_owners)


def resolve_impact(u: MovingUnit):
    tx, ty = int(u.tx), int(u.ty)
    k = u.kind
    if k == "missile":
        if u.payload >= 100:
            detonate_large_nuke(u.owner, tx, ty, True)
    elif k == "orbital_beam":
        strike_area(u.owner, tx, ty, 6, "orbital")
        blasts.append(Blast(u.tx, u.ty, 0.0, 0.0, 1.8, 3.8, "orbital"))
        add_shake(1.2, u.tx, u.ty)
        add_flash(0.45, u.tx, u.ty, (225, 190, 255))
    elif k == "jet":
        strike_area(u.owner, tx, ty, 1, "jet")
        blasts.append(Blast(u.tx, u.ty, 0.0, 0.0, 1.2, 2.0, "medium"))
    elif k == "bomber":
        strike_area(u.owner, tx, ty, 3, "bomber")
        for i in range(8):
            blasts.append(Blast(u.tx + random.uniform(-3.0, 3.0), u.ty + random.uniform(-3.0, 3.0), i * 0.11, 0.0, 1.4, random.uniform(1.4, 2.2), "medium"))
    elif k in ("tank", "inf"):
        blasts.append(Blast(u.tx, u.ty, 0.0, 0.0, 0.8, 0.8, "small"))


def _spawn_interceptor(u: MovingUnit, prog: float):
    town = owner_at(int(u.tx), int(u.ty))
    if not (1 <= town < len(nations)):
        return
    u.intercept_spawned = True
    d = nations[town]
    gx, gy, alt = unit_pos(u, 0.58)
    life = max(0.4, (0.58 - prog) * u.total)
    iu = MovingUnit(town, "interceptor", d.capitol_x + 0.5, d.capitol_y + 0.5, gx, gy, 30.0, life)
    iu.sx, iu.sy, iu.total, iu.gx, iu.gy = d.capitol_x + 0.5, d.capitol_y + 0.5, life, d.capitol_x + 0.5, d.capitol_y + 0.5
    iu.arc = max(2.0, math.hypot(gx - iu.sx, gy - iu.sy) * 0.12)
    iu.alt_end = alt
    moving_units.append(iu)


def _intercept_missile(u: MovingUnit, alt: float):
    blasts.append(Blast(u.gx, u.gy, 0.0, 0.0, 1.3, 2.8, "air", alt))
    add_popup(int(u.gx), int(u.gy), "INTERCEPTED!", pr.SKYBLUE)
    add_shake(0.35, u.gx, u.gy)
    add_flash(0.25, u.gx, u.gy, (210, 235, 255))


def _blast_start(b: Blast):
    gx, gy = b.gx, b.gy - b.alt
    k = b.kind
    if k == "launch":
        if settings.particles:
            for _ in range(max(3, 4 * fx_level())):
                if len(particles) > 900:
                    break
                life = random.uniform(0.9, 1.7)
                particles.append(Particle(gx + random.uniform(-0.5, 0.5), gy + random.uniform(-0.3, 0.3),
                                          random.uniform(-1.2, 1.2), random.uniform(-1.2, -0.2), life, life,
                                          fxc(175, 175, 180, 255), random.uniform(5.0, 9.0), False, drag=1.5, grow=5.0))
        return
    pal = {
        "orbital": [(190, 120, 255), (235, 200, 255), (255, 255, 255)],
        "air": [(150, 200, 255), (220, 240, 255), (255, 255, 255)],
    }.get(k)
    count = {"small": 8, "medium": 22, "orbital": 44, "air": 18}.get(k, 10)
    spawn_debris(gx, gy, count, 4.0 + b.size * 2.5, pal)
    add_shake({"small": 0.15, "medium": 0.38, "orbital": 0.0, "air": 0.0}.get(k, 0.2), gx, gy)


def update_fx(dt: float, sim_active: bool = True):
    global screen_flash
    lvl = fx_level()
    if sim_active:
        for u in list(moving_units):
            if u.dead:
                continue
            u.age += dt
            prog = min(1.0, u.age / max(0.01, u.total))
            gx, gy, alt = unit_pos(u, prog)
            u.gx, u.gy = gx, gy
            if u.kind in TRAIL_KINDS:
                u.trail_t += dt
                if u.trail_t >= (0.03 if u.kind in ("missile", "interceptor") else 0.045):
                    u.trail_t = 0.0
                    u.trail.append((gx, gy, alt, anim_time))
                    if len(u.trail) > 54:
                        u.trail.pop(0)
            elif u.kind in ("tank", "inf"):
                u.trail_t += dt
                if u.trail_t >= 0.09:
                    u.trail_t = 0.0
                    if settings.particles and lvl >= 1 and len(particles) < 700:
                        life = random.uniform(0.5, 0.9)
                        particles.append(Particle(gx + random.uniform(-0.2, 0.2), gy + random.uniform(-0.1, 0.2), random.uniform(-0.3, 0.3), -0.3,
                                                  life, life, fxc(150, 138, 112, 255), 3.0, False, drag=1.0, grow=3.5))
            elif u.kind == "orbital_beam" and prog > 0.55 and settings.particles and lvl >= 1 and random.random() < 0.7 and len(particles) < 800:
                life = random.uniform(0.4, 0.9)
                particles.append(Particle(u.tx + random.uniform(-0.8, 0.8), u.ty + random.uniform(-0.4, 0.4), random.uniform(-2.5, 2.5), random.uniform(-5.0, -1.0),
                                          life, life, fxc(200, 150, 255, 255), random.uniform(2.0, 3.6), False, gravity=3.0, glow=True))
            if u.kind == "missile" and u.intercept:
                if not u.intercept_spawned and prog >= 0.40:
                    _spawn_interceptor(u, prog)
                if prog >= 0.58:
                    _intercept_missile(u, alt)
                    u.dead = True
                    continue
            if prog >= 1.0:
                u.dead = True
                if u.kind != "interceptor":
                    resolve_impact(u)
        moving_units[:] = [u for u in moving_units if not u.dead]

    for b in blasts:
        if b.delay > 0.0:
            b.delay -= dt
            continue
        if not b.started:
            b.started = True
            _blast_start(b)
        b.age += dt
    blasts[:] = [b for b in blasts if b.age < b.duration]

    for d in detonations:
        d.timer -= dt
        age = d.duration - d.timer
        if age < 4.0 and settings.particles and lvl >= 1 and random.random() < 0.25 * lvl and len(particles) < 800:
            ang = random.uniform(0.0, 2.0 * math.pi)
            rr = random.uniform(0.5, 9.0)
            col = random.choice([(255, 200, 90), (255, 140, 50), (255, 90, 40)])
            life = random.uniform(0.8, 1.8)
            particles.append(Particle(d.gx + math.cos(ang) * rr, d.gy + math.sin(ang) * rr, random.uniform(-0.6, 0.6), random.uniform(-3.5, -1.2),
                                      life, life, fxc(col[0], col[1], col[2], 255), random.uniform(2.0, 4.5), False, drag=0.4, glow=True))
    detonations[:] = [d for d in detonations if d.timer > 0.0]
    if screen_flash > 0.0:
        screen_flash = max(0.0, screen_flash - dt * 1.4)


# ------------------------------------------------------------------ rendering helpers
def _missile_state(u: MovingUnit):
    z = tile_zoom
    prog = min(1.0, u.age / max(0.01, u.total))
    gx, gy, alt = unit_pos(u, prog)
    g1 = unit_pos(u, max(0.0, prog - 0.015))
    g2 = unit_pos(u, min(1.0, prog + 0.015))
    s1 = w2s(g1[0], g1[1])
    s2 = w2s(g2[0], g2[1])
    ang = math.atan2((s2[1] - g2[2] * z) - (s1[1] - g1[2] * z), s2[0] - s1[0])
    hx, hy = w2s(gx, gy)
    L = max(16.0, z * 0.95) * (1.0 if u.kind == "missile" else 0.7)
    return hx, hy - alt * z, hx, hy, ang, L, alt, prog


def _air_state(u: MovingUnit):
    z = tile_zoom
    prog = min(1.0, u.age / max(0.01, u.total))
    gx, gy, _ = unit_pos(u, prog)
    sx, sy = w2s(gx, gy)
    ang = math.atan2(u.ty - u.sy, u.tx - u.sx)
    L = max(14.0, z * (1.0 if u.kind == "jet" else 1.7))
    return sx, sy - z * 1.1, sx, sy, ang, L


def _draw_trail(u: MovingUnit):
    z = tile_zoom
    life = 1.7 if u.kind in ("missile", "interceptor") else 1.2
    scale = 1.0 if u.kind == "missile" else 0.55
    for (gx, gy, alt, t0) in u.trail:
        age = anim_time - t0
        if age > life:
            continue
        k = age / life
        sx, sy = w2s(gx, gy)
        col = fx_lerp3((255, 170, 60), (125, 122, 130), k * 2.5) if u.kind in ("missile", "interceptor") else (240, 244, 250)
        pr.draw_circle(int(sx), int(sy - alt * z), z * (0.10 + 0.40 * k) * scale + 1.0, fxc(col[0], col[1], col[2], 190 * (1.0 - k) ** 1.2))


def _draw_target_marker(u: MovingUnit):
    z = tile_zoom
    tx, ty = w2s(u.tx, u.ty)
    pulse = 0.5 + 0.5 * math.sin(anim_time * 8.0)
    sx0, sy0 = w2s(u.sx, u.sy)
    dist = math.hypot(tx - sx0, ty - sy0)
    if fx_level() >= 1 and dist > 10:
        n = int(min(70, dist / 16.0))
        off = (anim_time * 1.4) % 1.0
        for i in range(n):
            f = (i + off) / max(1, n)
            pr.draw_circle(int(sx0 + (tx - sx0) * f), int(sy0 + (ty - sy0) * f), 2.0, fxc(255, 90, 70, 110))
    if u.payload >= 100:
        R = 25.0 * z
        pr.draw_circle_lines(int(tx), int(ty), R, fxc(255, 60, 50, 70 + 60 * pulse))
        pr.draw_circle_lines(int(tx), int(ty), R * 0.5, fxc(255, 120, 60, 40 + 40 * pulse))
    r = max(10.0, z * 1.3)
    rot = anim_time * 120.0
    for k in range(4):
        a0 = rot + k * 90.0
        pr.draw_ring(pr.Vector2(tx, ty), r - 2.0, r + 1.5, a0, a0 + 55.0, 12, fxc(255, 70, 60, 230))
    pr.draw_line(int(tx - r * 1.5), int(ty), int(tx + r * 1.5), int(ty), fxc(255, 90, 80, 200))
    pr.draw_line(int(tx), int(ty - r * 1.5), int(tx), int(ty + r * 1.5), fxc(255, 90, 80, 200))
    rem = max(0.0, u.total - u.age)
    draw_text_safe(f"T-{rem:.1f}s", tx + r + 4, ty - r - 6, 13, fxc(255, 220, 200, 255))


def _draw_missile_body(u: MovingUnit):
    z = tile_zoom
    hx, hy, shx, shy, ang, L, alt, prog = _missile_state(u)
    wd = L * 0.26
    dx, dy = math.cos(ang), math.sin(ang)
    nx, ny = -dy, dx
    sh_a = 90.0 * (1.0 - min(1.0, alt / (u.arc + 0.001)) * 0.55)
    pr.draw_ellipse(int(shx), int(shy), L * 0.42, L * 0.16, fxc(0, 0, 0, sh_a))
    nuke = u.kind == "missile"
    body = fxc(232, 236, 244) if nuke else fxc(150, 225, 255)
    deg = math.degrees(ang)
    pr.draw_rectangle_pro(pr.Rectangle(hx, hy, L, wd), pr.Vector2(L * 0.5, wd * 0.5), deg, body)
    pr.draw_rectangle_pro(pr.Rectangle(hx + dx * L * 0.12, hy + dy * L * 0.12, L * 0.14, wd * 1.02), pr.Vector2(L * 0.07, wd * 0.51), deg, fxc(40, 44, 52) if nuke else fxc(40, 110, 160))
    nose = fxc(225, 40, 40) if nuke else fxc(255, 255, 255)
    tip = (hx + dx * (L * 0.5 + L * 0.30), hy + dy * (L * 0.5 + L * 0.30))
    b1 = (hx + dx * L * 0.5 + nx * wd * 0.5, hy + dy * L * 0.5 + ny * wd * 0.5)
    b2 = (hx + dx * L * 0.5 - nx * wd * 0.5, hy + dy * L * 0.5 - ny * wd * 0.5)
    _tri(tip, b1, b2, nose)
    tail = (hx - dx * L * 0.5, hy - dy * L * 0.5)
    for sg in (1.0, -1.0):
        p1 = (tail[0] + dx * L * 0.28 + nx * sg * wd * 0.5, tail[1] + dy * L * 0.28 + ny * sg * wd * 0.5)
        p2 = (tail[0] + nx * sg * wd * 0.5, tail[1] + ny * sg * wd * 0.5)
        p3 = (tail[0] - dx * L * 0.12 + nx * sg * wd * 1.15, tail[1] - dy * L * 0.12 + ny * sg * wd * 1.15)
        _tri(p1, p2, p3, fxc(170, 175, 188))
    fl = L * (0.8 + 0.5 * random.random())
    ftip = (tail[0] - dx * fl, tail[1] - dy * fl)
    _tri(ftip, (tail[0] + nx * wd * 0.4, tail[1] + ny * wd * 0.4), (tail[0] - nx * wd * 0.4, tail[1] - ny * wd * 0.4), fxc(255, 170, 50, 230))
    ftip2 = (tail[0] - dx * fl * 0.55, tail[1] - dy * fl * 0.55)
    _tri(ftip2, (tail[0] + nx * wd * 0.22, tail[1] + ny * wd * 0.22), (tail[0] - nx * wd * 0.22, tail[1] - ny * wd * 0.22), fxc(255, 245, 190, 240))


def _draw_aircraft_body(u: MovingUnit):
    z = tile_zoom
    hx, hy, shx, shy, ang, L = _air_state(u)
    dx, dy = math.cos(ang), math.sin(ang)
    nx, ny = -dy, dx
    bomber = u.kind == "bomber"
    pr.draw_ellipse(int(shx + L * 0.15), int(shy + L * 0.15), L * 0.5, L * 0.2, fxc(0, 0, 0, 70))
    hull = fxc(105, 114, 132) if bomber else fxc(196, 214, 238)
    wing = fxc(82, 90, 108) if bomber else fxc(150, 172, 205)
    span = L * (0.95 if bomber else 0.7)
    for sg in (1.0, -1.0):
        root_f = (hx + dx * L * 0.12, hy + dy * L * 0.12)
        root_b = (hx - dx * L * 0.22, hy - dy * L * 0.22)
        tip = (hx - dx * L * 0.30 + nx * sg * span, hy - dy * L * 0.30 + ny * sg * span)
        _tri(root_f, root_b, tip, wing)
        t_root = (hx - dx * L * 0.42, hy - dy * L * 0.42)
        t_tip = (hx - dx * L * 0.62 + nx * sg * span * 0.38, hy - dy * L * 0.62 + ny * sg * span * 0.38)
        _tri(t_root, (hx - dx * L * 0.5, hy - dy * L * 0.5), t_tip, wing)
    pr.draw_line_ex(pr.Vector2(hx - dx * L * 0.5, hy - dy * L * 0.5), pr.Vector2(hx + dx * L * 0.6, hy + dy * L * 0.6), max(3.0, L * 0.16), hull)
    pr.draw_circle(int(hx + dx * L * 0.28), int(hy + dy * L * 0.28), max(1.5, L * 0.07), fxc(60, 150, 220))


def _draw_ground_unit(u: MovingUnit):
    z = tile_zoom
    sx, sy = w2s(u.gx, u.gy)
    col = nations[u.owner].col if 0 <= u.owner < len(nations) else pr.WHITE
    if z < 6:
        pr.draw_rectangle(int(sx - 2), int(sy - 2), 4, 4, col)
        return
    ang = math.atan2(u.ty - u.sy, u.tx - u.sx)
    size = max(10.0, z * 1.15)
    tex = atlas.units.get(u.kind)
    n = 3 if u.kind == "inf" else 1
    perp = ang + math.pi / 2.0
    for i in range(n):
        off = (i - 1) * size * 0.45 if n > 1 else 0.0
        x = sx + math.cos(perp) * off
        y = sy + math.sin(perp) * off + (math.sin(anim_time * 14.0 + i * 2.0) * 1.2 if u.kind == "inf" else 0.0)
        pr.draw_circle(int(x), int(y), size * 0.42, fxc(col.r, col.g, col.b, 95))
        if tex is not None:
            src = pr.Rectangle(0.0, 0.0, float(tex.width), float(tex.height))
            pr.draw_texture_pro(tex, src, pr.Rectangle(x, y, size, size), pr.Vector2(size * 0.5, size * 0.5), math.degrees(ang) + 90.0, pr.WHITE)
        else:
            pr.draw_rectangle(int(x - 3), int(y - 3), 6, 6, col)


def _draw_orbital(u: MovingUnit):
    z = tile_zoom
    prog = min(1.0, u.age / max(0.01, u.total))
    tx, ty = w2s(u.tx, u.ty)
    if prog < 0.55:
        k = prog / 0.55
        r = z * (7.0 * (1.0 - k) + 1.2)
        for j in range(3):
            pr.draw_circle_lines(int(tx), int(ty), r * (1.0 + j * 0.35), fxc(200, 140, 255, 160 * (0.4 + k)))
        pr.draw_rectangle(int(tx - 1), 0, 2, int(ty), fxc(210, 160, 255, 40 + 120 * k))
    else:
        pr.draw_circle(int(tx), int(ty), z * 2.2, fxc(60, 20, 90, 120))


def _draw_unit_under(u: MovingUnit):
    if u.kind in TRAIL_KINDS:
        _draw_trail(u)
    if u.kind == "missile":
        _draw_target_marker(u)


def _draw_unit_add(u: MovingUnit):
    z = tile_zoom
    if u.kind in ("missile", "interceptor"):
        hx, hy, _, _, ang, L, _, _ = _missile_state(u)
        tx_, ty_ = hx - math.cos(ang) * L * 0.5, hy - math.sin(ang) * L * 0.5
        fl = 0.8 + 0.4 * math.sin(anim_time * 40.0 + u.age * 9.0)
        _glow(tx_, ty_, L * 1.1 * fl, (255, 170, 70) if u.kind == "missile" else (150, 210, 255), 150)
        for (gx, gy, alt, t0) in u.trail[-8:]:
            age = anim_time - t0
            if age < 0.3:
                sx, sy = w2s(gx, gy)
                _glow(sx, sy - alt * z, L * 0.45, (255, 150, 60), 90 * (1.0 - age / 0.3), 2)
    elif u.kind in ("jet", "bomber"):
        hx, hy, _, _, ang, L = _air_state(u)
        _glow(hx - math.cos(ang) * L * 0.55, hy - math.sin(ang) * L * 0.55, L * 0.5, (255, 190, 110), 120, 3)
    elif u.kind == "orbital_beam":
        prog = min(1.0, u.age / max(0.01, u.total))
        tx, ty = w2s(u.tx, u.ty)
        if prog >= 0.55:
            wob = 0.85 + 0.25 * math.sin(anim_time * 38.0)
            k = min(1.0, (prog - 0.55) / 0.12)
            w = z * 1.5 * wob * k
            top = int(ty - 3000)
            for ww, col, a in ((w * 1.0, (160, 90, 255), 70), (w * 0.62, (205, 155, 255), 120), (w * 0.28, (255, 255, 255), 230)):
                pr.draw_rectangle(int(tx - ww * 0.5), top, max(1, int(ww)), int(ty - top), fxc(col[0], col[1], col[2], a))
            _glow(tx, ty, z * 5.0 * wob, (190, 120, 255), 190)
            _glow(tx, ty, z * 2.2, (255, 255, 255), 200, 3)


def _draw_blast_add(b: Blast):
    if b.delay > 0.0:
        return
    z = tile_zoom
    t = b.age / max(0.01, b.duration)
    sx, sy = w2s(b.gx, b.gy)
    sy -= b.alt * z
    base = b.size * z
    if b.kind == "launch":
        _glow(sx, sy, base * (2.4 - t), (255, 170, 80), 170 * (1.0 - t))
        return
    pal = {
        "orbital": ((190, 120, 255), (235, 200, 255), (255, 255, 255)),
        "air": ((150, 200, 255), (220, 240, 255), (255, 255, 255)),
    }.get(b.kind, ((255, 110, 40), (255, 190, 80), (255, 245, 210)))
    grow = fx_ease_out(t / 0.45)
    fade = 1.0 - max(0.0, (t - 0.35) / 0.65)
    r = base * (0.35 + 0.9 * grow)
    _glow(sx, sy, r * 2.3, pal[0], 90 * fade)
    for col, sc in zip(pal, (1.0, 0.66, 0.34)):
        pr.draw_circle(int(sx), int(sy), r * sc, fxc(col[0], col[1], col[2], 150 * fade))


def _draw_blast_norm(b: Blast):
    if b.delay > 0.0:
        return
    z = tile_zoom
    t = b.age / max(0.01, b.duration)
    sx, sy = w2s(b.gx, b.gy)
    sy -= b.alt * z
    base = b.size * z
    if b.kind == "launch":
        for k in range(6):
            a = k * 1.05 + b.gx
            r = base * (0.5 + 1.2 * t)
            pr.draw_circle(int(sx + math.cos(a) * r * 0.9), int(sy + math.sin(a) * r * 0.5), base * (0.45 + 0.5 * t), fxc(170, 168, 172, 120 * (1.0 - t)))
        return
    rp = fx_ease_out(t)
    ring_r = base * (0.5 + 2.0 * rp)
    col = (210, 160, 255) if b.kind == "orbital" else ((200, 225, 255) if b.kind == "air" else (255, 225, 180))
    w = max(1.5, z * 0.15) * (1.0 - t) + 1.0
    pr.draw_ring(pr.Vector2(sx, sy), max(0.0, ring_r - w), ring_r, 0.0, 360.0, 36, fxc(col[0], col[1], col[2], 200 * (1.0 - t) ** 1.3))
    if b.kind in ("small", "medium", "orbital") and t > 0.25 and fx_level() >= 1:
        for k in range(3):
            f = (t - 0.25) / 0.75
            pr.draw_circle(int(sx + math.sin(k * 2.1 + b.gx) * base * 0.5), int(sy - f * base * (1.0 + k * 0.4)), base * (0.35 + 0.35 * f),
                           fxc(70, 66, 64, 110 * (1.0 - f)))


def _nuke_geom(d: NukeDetonation):
    z = tile_zoom
    age = d.duration - d.timer
    sx, sy = w2s(d.gx, d.gy)
    rise = fx_ease_out((age - 0.25) / 3.2)
    h = z * 15.0 * rise
    cap_r = z * (1.8 + 5.6 * fx_ease_out((age - 0.25) / 2.8))
    heat = max(0.0, 1.0 - age / 4.4)
    return age, sx, sy, h, cap_r, heat


def _draw_nuke_add(d: NukeDetonation):
    z = tile_zoom
    age, sx, sy, h, cap_r, heat = _nuke_geom(d)
    R = d.max_radius * z
    if age < 0.5:
        k = 1.0 - age / 0.5
        _glow(sx, sy, R * 0.9 * k + z * 3.0, (255, 250, 235), 210 * k)
    fr = z * 9.5 * fx_ease_out(age / 1.5)
    fa = 1.0 if age < 1.0 else max(0.0, 1.0 - (age - 1.0) / 3.4)
    if fa > 0.0 and fr > 1.0:
        _glow(sx, sy, fr * 1.5, (255, 120, 40), 80 * fa)
        for sc, col in ((1.0, (200, 60, 20)), (0.82, (255, 120, 30)), (0.62, (255, 190, 70)), (0.40, (255, 235, 170)), (0.20, (255, 255, 240))):
            pr.draw_circle(int(sx), int(sy), fr * sc, fxc(col[0], col[1], col[2], 95 * fa))
    if age > 0.25 and heat > 0.0 and fx_level() >= 1:
        _glow(sx, sy - h, cap_r * 1.15, (255, 150, 60), 85 * heat)
    if age > 1.0:
        _glow(sx, sy, R * 0.5, (255, 90, 30), 34 * max(0.0, 1.0 - age / d.duration))


def _draw_nuke_norm(d: NukeDetonation):
    z = tile_zoom
    lvl = fx_level()
    age, sx, sy, h, cap_r, heat = _nuke_geom(d)
    t = age / max(0.01, d.duration)
    R = d.max_radius * z
    sc_in = fx_ease_out(age / 0.9)
    sa = sc_in * (1.0 - max(0.0, (t - 0.5) / 0.5))
    r_sc = R * 0.62 * sc_in
    pr.draw_circle(int(sx), int(sy), r_sc, fxc(18, 10, 6, 140 * sa))
    pr.draw_circle(int(sx), int(sy), r_sc * 0.66, fxc(34, 14, 6, 120 * sa))
    for delay, scale, col in ((0.0, 1.0, (255, 236, 205)), (0.35, 0.8, (255, 160, 70))):
        p = min(1.0, max(0.0, age - delay) / 2.6)
        if 0.0 < p < 1.0:
            rr = R * scale * fx_ease_out(p)
            thick = max(2.0, z * 0.9 * (1.0 - 0.7 * p))
            pr.draw_ring(pr.Vector2(sx, sy), max(0.0, rr - thick), rr, 0.0, 360.0, 64, fxc(col[0], col[1], col[2], 210 * (1.0 - p) ** 1.3))
    if lvl == 0 or age <= 0.25:
        return
    fade = 1.0 - max(0.0, (t - 0.72) / 0.28)
    smoke, fire = (78, 66, 60), (255, 138, 48)
    n = 14 if lvl >= 2 else 7
    for i in range(n):
        f = i / float(n - 1)
        rad = z * (0.9 + 0.35 * math.sin(f * 3.1 + anim_time * 0.6) + 2.0 * (1.0 - f) ** 3)
        c = fx_lerp3(smoke, fire, heat * (0.35 + 0.65 * f))
        pr.draw_circle(int(sx + math.sin(f * 5.0 + age) * z * 0.25), int(sy - h * f), rad, fxc(c[0], c[1], c[2], 205 * fade))
    cx, cy = sx, sy - h
    puffs = 10 if lvl >= 2 else 6
    order = sorted(range(puffs), key=lambda k: math.sin(k / puffs * 2.0 * math.pi + anim_time * 0.35))
    for k in order:
        ang = k / puffs * 2.0 * math.pi + anim_time * 0.35
        front = math.sin(ang) > 0.0
        c = fx_lerp3(smoke, fire, heat * (0.3 if front else 0.7))
        pr.draw_circle(int(cx + math.cos(ang) * cap_r * 0.78), int(cy + math.sin(ang) * cap_r * 0.30), cap_r * 0.42, fxc(c[0], c[1], c[2], 200 * fade))
    c = fx_lerp3(smoke, fire, heat * 0.9)
    pr.draw_circle(int(cx), int(cy - cap_r * 0.18), cap_r * 0.68, fxc(c[0], c[1], c[2], 215 * fade))
    c2 = fx_lerp3((120, 108, 100), (255, 205, 110), heat)
    pr.draw_circle(int(cx), int(cy - cap_r * 0.3), cap_r * 0.32, fxc(c2[0], c2[1], c2[2], 170 * fade))


def _draw_clouds(mw: float, mh: float):
    z = tile_zoom
    PX, PY = 70.0, 55.0
    vis_w, vis_h = mw / z, mh / z
    drift = anim_time * 1.4
    for cx in range(int(math.floor((cam_x - 20.0 - drift) / PX)), int(math.floor((cam_x + vis_w + 20.0 - drift) / PX)) + 1):
        for cy in range(int(math.floor((cam_y - 20.0) / PY)), int(math.floor((cam_y + vis_h + 20.0) / PY)) + 1):
            h = ((cx * 73856093) ^ (cy * 19349663)) & 0xFFFF
            if h % 3 != 0:
                continue
            sx, sy = w2s(cx * PX + (h % 41) + drift, cy * PY + ((h >> 5) % 31))
            size = 0.8 + (h % 7) * 0.12
            for j in range(4):
                pr.draw_ellipse(int(sx + (j - 1.5) * z * 3.0 * size), int(sy + math.sin(j * 1.7 + h) * z * 0.9),
                                z * (3.6 + (j % 2) * 1.2) * size, z * (2.2 + (j % 3) * 0.5) * size, fxc(0, 0, 0, 15))


def _draw_alerts(layout):
    mw = float(layout.map_area_w)
    inc = None
    mine = None
    for u in moving_units:
        if u.kind != "missile" or u.dead:
            continue
        rem = max(0.0, u.total - u.age)
        if u.owner != my_nation_id and owner_at(int(u.tx), int(u.ty)) == my_nation_id:
            inc = rem if inc is None else min(inc, rem)
        elif u.owner == my_nation_id:
            mine = rem if mine is None else min(mine, rem)
    y = 12.0
    pulse = 0.5 + 0.5 * math.sin(anim_time * 9.0)
    if inc is not None:
        rect = pr.Rectangle(mw / 2.0 - 250.0, y, 500.0, 40.0)
        pr.draw_rectangle_rec(rect, fxc(90, 10, 14, 190 + 40 * pulse))
        pr.draw_rectangle_lines_ex(rect, 2.0, fxc(255, 70, 60, 160 + 95 * pulse))
        draw_text_fit(f"{tr('alert_incoming')} {inc:.1f}s", rect.x + 14, rect.y + 11, rect.width - 28, 16, pr.WHITE, min_size=11)
        pr.draw_rectangle_lines_ex(pr.Rectangle(0, 0, mw, float(layout.win_h)), 6.0, fxc(255, 40, 40, 40 + 80 * pulse))
        y += 48.0
    if mine is not None:
        rect = pr.Rectangle(mw / 2.0 - 220.0, y, 440.0, 32.0)
        pr.draw_rectangle_rec(rect, fxc(14, 40, 70, 200))
        pr.draw_rectangle_lines_ex(rect, 2.0, fxc(90, 190, 255, 220))
        draw_text_fit(f"{tr('alert_flight')} {mine:.1f}s", rect.x + 12, rect.y + 8, rect.width - 24, 14, pr.WHITE, min_size=10)


def _draw_fx_layers(layout, anchors):
    lvl = fx_level()
    mw, mh = float(layout.map_area_w), float(layout.win_h)
    z = tile_zoom
    night = 0.0
    if settings.atmospheric_lighting and lvl >= 1:
        phase = (anim_time / 420.0 + 0.08) % 1.0
        night = max(0.0, min(1.0, 0.5 - 0.9 * math.cos(2.0 * math.pi * phase)))
        if night > 0.03:
            rgb = fx_lerp3((255, 150, 70), (10, 18, 58), night * 1.15)
            pr.draw_rectangle(0, 0, int(mw), int(mh), fxc(rgb[0], rgb[1], rgb[2], 112 * night ** 0.9))
        if lvl >= 2:
            _draw_clouds(mw, mh)

    for u in moving_units:
        if not u.dead:
            _draw_unit_under(u)

    pr.begin_blend_mode(pr.BLEND_ADDITIVE)
    if night > 0.25 and lvl >= 2 and z >= 14 and anchors:
        steps = 2 if len(anchors) > 80 else 3
        for (ax, ay, b_type) in anchors:
            info = BI.get(b_type)
            if info is None or b_type in (B_FARM,):
                continue
            fx_, fy_ = w2s(ax + max(1, info.footprint_w) * 0.5, ay + max(1, info.footprint_h) * 0.5)
            if -60 < fx_ < mw + 60 and -60 < fy_ < mh + 60:
                _glow(fx_, fy_, z * 0.85, (255, 205, 120), 70 * night * (0.8 + 0.2 * math.sin(anim_time * 3.0 + ax)), steps)
    for u in moving_units:
        if not u.dead:
            _draw_unit_add(u)
    for b in blasts:
        _draw_blast_add(b)
    for d in detonations:
        _draw_nuke_add(d)
    for p_item in particles:
        if p_item.glow:
            sx, sy = w2s(p_item.gx, p_item.gy)
            if -40 < sx < mw + 40 and -40 < sy < mh + 40:
                k = max(0.0, min(1.0, p_item.life / max(0.01, p_item.max_life)))
                rad = max(1.5, p_item.size * (z / 24.0))
                _glow(sx, sy, rad * 2.4, (p_item.color.r, p_item.color.g, p_item.color.b), 130 * k, 2)
                pr.draw_circle(int(sx), int(sy), rad, fxc(p_item.color.r, p_item.color.g, p_item.color.b, 255 * k))
    pr.end_blend_mode()

    for d in detonations:
        _draw_nuke_norm(d)
    for b in blasts:
        _draw_blast_norm(b)
    for u in moving_units:
        if u.dead:
            continue
        if u.kind in ("missile", "interceptor"):
            _draw_missile_body(u)
        elif u.kind in ("jet", "bomber"):
            _draw_aircraft_body(u)
        elif u.kind in ("tank", "inf"):
            _draw_ground_unit(u)
        elif u.kind == "orbital_beam":
            _draw_orbital(u)

    for p_item in particles:
        if p_item.glow:
            continue
        sx, sy = w2s(p_item.gx, p_item.gy)
        if not (-40 < sx < mw + 40 and -40 < sy < mh + 40):
            continue
        a = max(0.0, min(1.0, p_item.life / max(0.01, p_item.max_life)))
        c = fxc(p_item.color.r, p_item.color.g, p_item.color.b, (p_item.color.a if p_item.grow > 0 else 255) * a * (0.55 if p_item.grow > 0 else 1.0))
        rad = max(1.5, p_item.size * (z / 24.0))
        if p_item.ring:
            pr.draw_circle_lines(int(sx), int(sy), max(2.0, rad), c)
        else:
            pr.draw_circle(int(sx), int(sy), rad, c)

    for ft in floating_texts:
        age = 1.35 - ft.life
        a = max(0.0, min(1.0, ft.life / 1.35))
        sx, sy = w2s(ft.gx, ft.gy)
        size = int(14 + 8 * max(0.0, 1.0 - age * 5.0))
        draw_text_safe(ft.text, sx - pr.measure_text(ft.text, size) * 0.5, sy, size, fxc(ft.color.r, ft.color.g, ft.color.b, 255 * a))

    if settings.atmospheric_lighting:
        edge = fxc(0, 0, 0, 80)
        clear = fxc(0, 0, 0, 0)
        pr.draw_rectangle_gradient_v(0, 0, int(mw), 70, edge, clear)
        pr.draw_rectangle_gradient_v(0, int(mh) - 70, int(mw), 70, clear, edge)
        pr.draw_rectangle_gradient_h(0, 0, 70, int(mh), edge, clear)
        pr.draw_rectangle_gradient_h(int(mw) - 70, 0, 70, int(mh), clear, edge)
        pr.draw_rectangle_lines_ex(pr.Rectangle(0, 0, mw, mh), 3.0, fxc(25, 45, 75, 110))

    for d in detonations:
        age = d.duration - d.timer
        if age < 3.0:
            pr.draw_rectangle(0, 0, int(mw), int(mh), fxc(255, 120, 40, 38 * (1.0 - age / 3.0)))
    if screen_flash > 0.01:
        pr.draw_rectangle(0, 0, int(mw), int(mh), fxc(flash_rgb[0], flash_rgb[1], flash_rgb[2], 235 * screen_flash ** 1.6))
    _draw_alerts(layout)


# ------------------------------------------------------------------ animated menu backdrop
def draw_menu_backdrop(layout):
    w, h = layout.win_w, layout.win_h
    lvl = fx_level()
    pr.draw_rectangle_gradient_v(0, 0, w, h, TH("bg2"), TH("bg"))
    spacing = 64
    off = int((anim_time * 10.0) % spacing)
    gc = TH("accent2", 14)
    for x in range(-spacing, w + spacing, spacing):
        pr.draw_line(x + off, 0, x + off, h, gc)
    for y in range(-spacing, h + spacing, spacing):
        pr.draw_line(0, y + off, w, y + off, gc)
    if lvl < 1:
        return
    cx, cy = w * 0.84, h * 0.80
    R = min(w, h) * 0.40
    for k in (1.0, 0.66, 0.33):
        pr.draw_circle_lines(int(cx), int(cy), R * k, TH("accent2", 22))
    ang = (anim_time * 40.0) % 360.0
    pr.draw_circle_sector(pr.Vector2(cx, cy), R, ang - 40.0, ang, 24, TH("accent2", 26))
    pr.draw_line_ex(pr.Vector2(cx, cy), pr.Vector2(cx + math.cos(math.radians(ang)) * R, cy + math.sin(math.radians(ang)) * R), 2.0, TH("accent2", 120))
    for i in range(36):
        x = (i * 97.0 + anim_time * (8 + i % 7 * 3)) % w
        y = h - ((i * 53.0 + anim_time * (14 + i % 5 * 6)) % h)
        pr.draw_circle(int(x), int(y), 1.5 + (i % 3) * 0.6, TH("accent", 40 + (i * 13) % 70))
    cyc = (anim_time % 11.0) / 4.5
    sx0, sy0, sx1, sy1 = w * 0.08, h * 0.92, w * 0.74, h * 0.40
    if cyc < 1.0:
        for k in range(16):
            tt = cyc - k * 0.012
            if tt < 0:
                break
            px = fx_lerp(sx0, sx1, tt)
            py = fx_lerp(sy0, sy1, tt) - math.sin(math.pi * tt) * h * 0.35
            pr.draw_circle(int(px), int(py), 3.0 * (1.0 - k / 18.0) + 0.5, TH("warn", int(190 * (1.0 - k / 16.0))))
        pr.draw_circle(int(fx_lerp(sx0, sx1, cyc)), int(fx_lerp(sy0, sy1, cyc) - math.sin(math.pi * cyc) * h * 0.35), 4.0, TH("accent"))
    elif cyc < 1.25:
        k = (cyc - 1.0) / 0.25
        pr.draw_ring(pr.Vector2(sx1, sy1), 10.0 + k * 60.0, 14.0 + k * 60.0, 0.0, 360.0, 40, TH("warn", int(200 * (1.0 - k))))
        pr.draw_circle(int(sx1), int(sy1), 16.0 * (1.0 - k), TH("accent", int(220 * (1.0 - k))))


def detonate_large_nuke(attacker_id: int, cx: int, cy: int, is_nuke: bool = True):
    add_shake(2.6 if is_nuke else 1.4, cx + 0.5, cy + 0.5)
    add_flash(1.0 if is_nuke else 0.5, cx + 0.5, cy + 0.5)
    detonations.append(NukeDetonation(cx + 0.5, cy + 0.5, 6.5, 6.5, 25.0, is_nuke))
    spawn_debris(cx + 0.5, cy + 0.5, 110, 11.0)
    half = 25
    if huge_world_active and ram_world is not None and HAS_NUMPY:
        y0, y1 = max(0, cy - half), min(H, cy + half)
        x0, x1 = max(0, cx - half), min(W, cx + half)
        patch = ram_world.owner[y0:y1, x0:x1]
        mask = (patch > 0) & (patch != attacker_id)
        patch[mask] = 0
        ram_world.bldg[y0:y1, x0:x1][mask] = B_NONE
        ram_world.ram_chunk_cache.clear()
    else:
        for dy in range(-half, half):
            ny = cy + dy
            if not (0 <= ny < H):
                continue
            row = game_map[ny]
            for dx in range(-half, half):
                nx = cx + dx
                if not (0 <= nx < W):
                    continue
                if abs(dx) > 20 and abs(dy) > 20 and (abs(dx) - 20) ** 2 + (abs(dy) - 20) ** 2 > 32:
                    continue
                t = row[nx]
                if t.owner != -1:
                    t.b = B_NONE
                    t.anchor_dx = 0
                    t.anchor_dy = 0
                    t.meltdown = 0.0
                    if is_nuke:
                        t.fallout = random.uniform(25.0, 50.0)
                        if t.owner > 0 and t.owner != attacker_id:
                            t.owner = 0
        invalidate_map_stats()
        atlas.minimap_dirty = True
    spawn_particles(cx + 0.5, cy + 0.5, pr.ORANGE, 24, ring=True)
    add_popup(cx, cy, "50x50 NUCLEAR DETONATION!", pr.RED)


# ==============================================================================
# COMBAT, MISSILES, BOMBERS & ORBITAL CANNON
# ==============================================================================
def attack_tile(attacker_id: int, target_x: int, target_y: int, inf: int, tanks: int, art: int) -> bool:
    if not inb(target_x, target_y):
        return False
    att = nations[attacker_id]
    if huge_world_active and ram_world is not None and HAS_NUMPY:
        def_id = int(ram_world.owner[target_y, target_x])
        if def_id <= 0 or def_id == attacker_id:
            return False
        ram_world.owner[target_y, target_x] = attacker_id
        ram_world.bldg[target_y, target_x] = B_NONE
        ram_world.invalidate_chunk_for_tile(target_x, target_y)
        add_popup(target_x, target_y, "CAPTURED!", pr.GREEN)
        return True

    t = game_map[target_y][target_x]
    if t.owner <= 0 or t.owner == attacker_id or t.owner == -1:
        return False
    dfn = nations[t.owner]
    inf = max(0, min(int(inf), att.infantry))
    tanks = max(0, min(int(tanks), att.tanks))
    art = max(0, min(int(art), att.artillery))
    if inf + tanks + art <= 0:
        return False

    def_power = 12.0 + (150.0 if t.b == B_CAPITOL else 0.0) + (55.0 if t.b == B_FORT else 0.0) + dfn.infantry * 0.8 + dfn.tanks * 3.2
    att_power = (inf * 1.35 + tanks * 4.8 + art * 3.6) * (1.25 if att.tech_blitz else 1.0)
    att.infantry -= inf
    att.tanks -= tanks
    att.artillery -= art
    spawn_unit_action(attacker_id, "tank" if tanks > 0 else "inf", target_x - 2, target_y - 2, target_x + 0.5, target_y + 0.5, speed=9.0)
    if att_power > def_power:
        att.infantry += int(inf * 0.75)
        att.tanks += int(tanks * 0.85)
        att.artillery += int(art * 0.85)
        was_cap = t.b == B_CAPITOL
        t.owner = attacker_id
        t.b = B_NONE
        t.anchor_dx = 0
        t.anchor_dy = 0
        if was_cap:
            dfn.alive = False
            note("%s's Capitol fell!", dfn.name)
        invalidate_map_stats()
        atlas.minimap_dirty = True
        add_popup(target_x, target_y, "CAPTURED!", pr.GREEN)
        return True
    att.infantry += int(inf * 0.25)
    att.tanks += int(tanks * 0.40)
    add_popup(target_x, target_y, "REPELLED", pr.ORANGE)
    return False


def airstrike_tile(attacker_id: int, target_x: int, target_y: int) -> bool:
    att = nations[attacker_id]
    if att.jets < 1 or att.oil < 25.0:
        if attacker_id == my_nation_id:
            note("Need 1 Jet and 25 Oil.")
        return False
    att.oil -= 25.0
    spawn_unit_action(attacker_id, "jet", att.capitol_x + 0.5, att.capitol_y + 0.5, target_x + 0.5, target_y + 0.5, speed=26.0)
    spawn_particles(target_x + 0.5, target_y + 0.5, pr.ORANGE, 14)
    add_popup(target_x, target_y, "JET STRIKE!", pr.GOLD)
    return True


def launch_bomber(attacker_id: int, target_x: int, target_y: int, network: bool = True) -> bool:
    att = nations[attacker_id]
    if att.bombers < 1 or att.oil < 40.0:
        if attacker_id == my_nation_id:
            note("Need 1 Bomber and 40 Oil.")
        return False
    att.bombers -= 1
    att.oil -= 40.0
    spawn_unit_action(attacker_id, "bomber", att.capitol_x + 0.5, att.capitol_y + 0.5, target_x + 0.5, target_y + 0.5, speed=18.0)
    add_popup(att.capitol_x, att.capitol_y, "BOMBER DISPATCHED", pr.GOLD)
    return True


def launch_icbm(attacker_id: int, target_x: int, target_y: int, network: bool = True) -> bool:
    att = nations[attacker_id]
    if att.icbms < 1:
        if attacker_id == my_nation_id:
            note("No Nukes/ICBMs ready.")
        return False
    att.icbms -= 1
    spawn_unit_action(attacker_id, "missile", att.capitol_x + 0.5, att.capitol_y + 0.5, target_x + 0.5, target_y + 0.5, speed=16.0, payload=100)
    note("ICBM launched toward (%d,%d)!", target_x, target_y)
    return True


def fire_orbital_cannon(attacker_id: int, target_x: int, target_y: int, network: bool = True) -> bool:
    att = nations[attacker_id]
    if att.antimatter < 3.0:
        if attacker_id == my_nation_id:
            note("Need 3 Antimatter for Orbital Cannon.")
        return False
    att.antimatter -= 3.0
    spawn_unit_action(attacker_id, "orbital_beam", target_x + 0.5, target_y - 12.0, target_x + 0.5, target_y + 0.5, speed=60.0)
    spawn_particles(target_x + 0.5, target_y + 0.5, pr.Color(185, 110, 255, 255), 26, ring=True)
    add_popup(target_x, target_y, "ORBITAL BEAM!", pr.Color(200, 120, 255, 255))
    return True


def send_units_to_tile(attacker_id: int, target_x: int, target_y: int, network: bool = True) -> bool:
    att = nations[attacker_id]
    s_inf = int(att.infantry * 0.5)
    s_tks = int(att.tanks * 0.5)
    if s_inf + s_tks <= 0:
        return False
    att.infantry -= s_inf
    att.tanks -= s_tks
    spawn_unit_action(attacker_id, "tank" if s_tks > 0 else "inf", att.capitol_x + 0.5, att.capitol_y + 0.5, target_x + 0.5, target_y + 0.5, speed=11.0)
    attack_tile(attacker_id, target_x, target_y, s_inf, s_tks, 0)
    return True


def stabilize_plant(owner: int, x: int, y: int, auto: bool = False) -> bool:
    if huge_world_active or not inb(x, y):
        return False
    t = game_map[y][x]
    ax, ay = x + t.anchor_dx, y + t.anchor_dy
    if not inb(ax, ay):
        return False
    anchor = game_map[ay][ax]
    if anchor.owner != owner or anchor.b != B_PLANT or anchor.meltdown <= 0:
        return False
    n = nations[owner]
    cost_m, cost_s = (80, 10) if auto else (120, 25)
    if n.money < cost_m or n.science < cost_s:
        return False
    n.money -= cost_m
    n.science -= cost_s
    anchor.meltdown = 0.0
    add_popup(ax, ay, "REACTOR STABILIZED", pr.GREEN)
    return True


def trigger_surrender(nation_id: int):
    global current_state
    if 1 <= nation_id < len(nations):
        nations[nation_id].surrendered = True
        nations[nation_id].alive = False
        if nation_id == my_nation_id:
            current_state = STATE_GAMEOVER


# ==============================================================================
# ECONOMY, PERIODIC ELEMENT EXTRACTION & GRAND ARMY BASE AUTOMATION
# ==============================================================================
def economy_tick(i: int, counts: List[int], tile_count: int):
    n = nations[i]
    n.pop_cap = 45.0 + counts[B_HOUSE] * 18.0 + tile_count * 0.35 + counts[B_OFFICE] * 5.0 + counts[B_HOSPITAL] * 20.0
    n.power = 16.0 + counts[B_WINDMILL] * 8.0 + counts[B_PLANT] * 55.0
    n.demand = (
        counts[B_MINE] * 3.0 + counts[B_STEEL] * 7.0 + counts[B_LAB] * 4.0
        + counts[B_FACTORY_TANK] * 8.0 + counts[B_AIRPORT] * 6.0 + counts[B_SILO] * 5.0
        + counts[B_CHEM_PLANT] * 8.0 + counts[B_HEAVY_REFINERY] * 12.0
        + counts[B_PARTICLE_FORGE] * 22.0 + counts[B_ANTIMATTER] * 20.0
        + counts[B_ORBITAL_CANNON] * 12.0 + counts[B_BOMBER_BASE] * 8.0
    )
    power_eff = min(1.0, n.power / n.demand) if n.demand > 0 else 1.0
    n.eff = 0.65 + 0.35 * power_eff

    tax_mult = (0.55, 1.0, 1.45, 1.9)[max(0, min(3, n.tax))]
    n.food += (8.0 + counts[B_FARM] * 10.0 + counts[B_MARKET] * 4.0) - n.pop * 0.10
    n.money += 8.0 + n.pop * 0.24 * tax_mult + counts[B_HOUSE] * 2.0 + counts[B_OFFICE] * 10.0 + counts[B_AIRPORT] * 16.0 + counts[B_MARKET] * 6.0
    n.mats += 4.0 + counts[B_MINE] * 11.0 * n.eff
    n.steel += counts[B_STEEL] * 9.0 * n.eff
    n.oil += counts[B_OILRIG] * 7.0
    n.science += counts[B_LAB] * 4.5 * n.eff + counts[B_ACADEMY] * 2.0 + counts[B_CHEM_PLANT] * 2.5 + counts[B_HOSPITAL] * 2.0
    n.antimatter += counts[B_ANTIMATTER] * 3.0 * n.eff
    n.has_radar = counts[B_RADAR] > 0

    # Grand Army Base (3x3) automatically trains Infantry, Tanks & Artillery!
    if counts[B_ARMY_BASE] > 0:
        n.infantry += 2 * counts[B_ARMY_BASE]
        if random.random() < 0.45 * counts[B_ARMY_BASE]:
            n.tanks += 1
        if random.random() < 0.35 * counts[B_ARMY_BASE]:
            n.artillery += 1

    # Deep Element Mines & Heavy Refineries extract elements from the 118-element Periodic Table
    extract_rolls = counts[B_MINE] + counts[B_HEAVY_REFINERY] * 3 + counts[B_OILRIG]
    for _ in range(min(12, extract_rolls)):
        # Common elements (1..30) appear more often; heavy/rare elements appear with Refineries
        max_z = 103 if counts[B_HEAVY_REFINERY] > 0 else 54
        z_idx = random.randint(0, max_z - 1)
        sym = PERIODIC_TABLE[z_idx][1]
        n.elements[sym] = n.elements.get(sym, 0) + 1

    if n.food < 0.0:
        n.food = 0.0
    elif n.pop < n.pop_cap:
        n.pop = min(n.pop_cap, n.pop + max(0.5, (n.pop_cap - n.pop) * 0.05))


def ai_turn(id_: int):
    n = nations[id_]
    if huge_world_active:
        return
    exp_c = single_tile_claim_cost(id_)
    if n.money >= exp_c and random.random() < 0.55:
        for _ in range(14):
            px = max(1, min(W - 2, n.capitol_x + random.randint(-28, 28)))
            py = max(1, min(H - 2, n.capitol_y + random.randint(-28, 28)))
            if game_map[py][px].owner == 0 and adj(px, py, id_):
                n.money -= exp_c
                game_map[py][px].owner = id_
                invalidate_map_stats()
                atlas.minimap_dirty = True
                break
    n.infantry += 1


def tick():
    global current_state, ai_batch_cursor
    if huge_world_active and ram_world is not None and HAS_NUMPY:
        total_n = len(nations) - 1
        batch_size = min(total_n, 180)
        for _ in range(batch_size):
            aid = ai_batch_cursor
            ai_batch_cursor += 1
            if ai_batch_cursor >= len(nations):
                ai_batch_cursor = 2
            if aid >= len(nations) or not nations[aid].alive:
                continue
            n = nations[aid]
            cx = max(1, min(W - 2, n.capitol_x + random.randint(-26, 26)))
            cy = max(1, min(H - 2, n.capitol_y + random.randint(-26, 26)))
            cur_owner = int(ram_world.owner[cy, cx])
            if cur_owner == 0:
                ram_world.owner[cy, cx] = aid
                ram_world.invalidate_chunk_for_tile(cx, cy)
            elif cur_owner > 0 and cur_owner != aid and active_ffa_mode and random.random() < 0.35:
                ram_world.owner[cy, cx] = aid
                ram_world.invalidate_chunk_for_tile(cx, cy)
        ram_world.recompute_nation_tile_counts(nations)
        economy_tick(my_nation_id, [0] * B_COUNT, nations[my_nation_id].tiles)
        return

    counts, tile_counts = get_map_stats()
    for i in range(1, min(5, len(nations))):
        if not nations[i].alive:
            continue
        nations[i].tiles = tile_counts[i]
        if tile_counts[i] == 0:
            nations[i].alive = False
            continue
        economy_tick(i, counts[i], tile_counts[i])
    for i in range(2, min(5, len(nations))):
        if nations[i].alive:
            ai_turn(i)

    if not settings.play_forever and not is_multiplayer_match:
        if not any(nations[i].alive for i in range(2, min(5, len(nations)))) or nations[my_nation_id].tiles >= level_target_tiles:
            complete_campaign_level()


def complete_campaign_level():
    global current_state, highest_unlocked_level, last_level_reward_money, last_level_reward_sci, last_level_reward_am
    p = nations[my_nation_id]
    highest_unlocked_level = max(highest_unlocked_level, min(100, campaign_level + 1))
    last_level_reward_money = 350 + campaign_level * 85
    last_level_reward_sci = 45 + campaign_level * 12
    last_level_reward_am = 2 + (campaign_level // 3)
    p.money += last_level_reward_money
    p.science += last_level_reward_sci
    p.antimatter += last_level_reward_am
    current_state = STATE_VICTORY_100 if campaign_level >= 100 else STATE_WIN


def compute_level_progress() -> Tuple[float, str, int, int]:
    p = nations[my_nation_id]
    enemies_defeated = sum(1 for i in range(2, min(5, len(nations))) if not nations[i].alive)
    span = max(10, level_target_tiles - level_start_tiles)
    tile_prog = max(0.0, min(1.0, (p.tiles - level_start_tiles) / float(span)))
    overall = min(1.0, tile_prog * 0.65 + (enemies_defeated / 3.0) * 0.35)
    mode_tag = "ENDLESS" if settings.play_forever else f"Lv.{campaign_level}"
    return overall, f"{mode_tag}: {p.tiles}/{level_target_tiles} Tiles", enemies_defeated, 3


# ==============================================================================
# WORLD SETUP (FIXED CREATE WORLD + MULTI-TILE PLACEMENT + HUGE WORLDS)
# ==============================================================================
def place_structure(owner: int, ax: int, ay: int, b_type: int) -> bool:
    info = BI.get(b_type)
    if info is None:
        return False
    fw, fh = max(1, info.footprint_w), max(1, info.footprint_h)
    if huge_world_active and ram_world is not None and HAS_NUMPY:
        if ax < 0 or ay < 0 or ax + fw > W or ay + fh > H:
            return False
        patch = ram_world.owner[ay:ay + fh, ax:ax + fw]
        if not np.all(patch == owner):
            return False
        ram_world.bldg[ay:ay + fh, ax:ax + fw] = b_type
        ram_world.invalidate_chunk_for_tile(ax, ay)
        return True

    if ax < 0 or ay < 0 or ax + fw > W or ay + fh > H:
        return False
    for dy in range(fh):
        for dx in range(fw):
            t = game_map[ay + dy][ax + dx]
            if t.owner != owner or t.b != B_NONE:
                return False
    for dy in range(fh):
        for dx in range(fw):
            t = game_map[ay + dy][ax + dx]
            t.b = b_type
            t.anchor_dx = -dx
            t.anchor_dy = -dy
            t.meltdown = 0.0
    build_pop[(ax, ay)] = anim_time
    spawn_particles(ax + fw * 0.5, ay + fh * 0.5, (210, 200, 170), 6)
    invalidate_map_stats()
    return True


def _make_nation_color(idx: int) -> pr.Color:
    if idx == 1:
        return pr.Color(55, 195, 125, 255)
    hue = (idx * 137.508) % 360.0
    return _as_color(pr.color_from_hsv(hue, 0.78, 0.88))


def setup_level(lvl: int, multiplayer: bool = False, broadcast: bool = True, carry_over: bool = False):
    wd_grace(60.0)
    for _v in HIST.values():
        _v.clear()
    try:
        return _setup_level_impl(lvl, multiplayer=multiplayer, broadcast=broadcast, carry_over=carry_over)
    finally:
        WD["grace"] = 0.0
        wd_heartbeat()


def _setup_level_impl(lvl: int, multiplayer: bool = False, broadcast: bool = True, carry_over: bool = False):
    global W, H, campaign_level, is_multiplayer_match, game_map, nations, huge_world_active, ram_world
    global tick_acc, tile_zoom, level_target_tiles, level_start_tiles, level_elapsed_time, active_craft_jobs

    W, H = 400, 400
    huge_world_active = False
    ram_world = None
    campaign_level = max(1, min(100, int(lvl)))
    is_multiplayer_match = bool(multiplayer)
    tick_acc = 0.0
    level_elapsed_time = 0.0
    level_start_tiles = 25
    level_target_tiles = min(6500, 180 + campaign_level * 45)
    particles.clear()
    floating_texts.clear()
    moving_units.clear()
    detonations.clear()
    blasts.clear()
    build_pop.clear()
    active_craft_jobs.clear()

    names = ["Neutral", settings.player_name, "Red Dynasty", "Steel Covenant", "Aegis Federation"]
    cols = [
        pr.GRAY,
        pr.Color(60, 195, 120, 255),
        pr.Color(230, 70, 70, 255),
        pr.Color(160, 90, 230, 255),
        pr.Color(240, 190, 48, 255),
    ]
    sx = [0, 36, 364, 364, 200]
    sy = [0, 200, 36, 364, 200]

    nations = [Nation(names[i], cols[i]) for i in range(5)]
    for i in range(1, 5):
        nations[i].capitol_x = sx[i]
        nations[i].capitol_y = sy[i]
        nations[i].pres_gx = sx[i] + 0.5
        nations[i].pres_gy = sy[i] + 0.5

    game_map = [[Tile(owner=0, b=B_NONE, elevation=(1 if random.random() < 0.14 else 0), variant=((x * 7 + y * 13) & 1)) for x in range(W)] for y in range(H)]

    for _ in range(120):
        cx, cy = random.randint(10, W - 11), random.randint(10, H - 11)
        r = random.randint(3, 8)
        for y in range(max(0, cy - r), min(H, cy + r + 1)):
            for x in range(max(0, cx - r), min(W, cx + r + 1)):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r ** 2:
                    if not any(abs(x - sx[k]) <= 8 and abs(y - sy[k]) <= 8 for k in range(1, 5)):
                        game_map[y][x].owner = -1
                        game_map[y][x].elevation = 0

    for y in range(1, H - 1):
        for x in range(1, W - 1):
            t = game_map[y][x]
            if t.owner != -1 and t.elevation == 0:
                if any(game_map[y + dy][x + dx].owner == -1 for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    t.coastal = True

    for i in range(1, 5):
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                nx, ny = sx[i] + dx, sy[i] + dy
                if inb(nx, ny):
                    game_map[ny][nx].owner = i
                    game_map[ny][nx].b = B_NONE
                    game_map[ny][nx].coastal = False
        place_structure(i, sx[i], sy[i], B_CAPITOL)
        place_structure(i, sx[i] + 2, sy[i], B_FARM)
        place_structure(i, sx[i] - 2, sy[i], B_MINE)
        place_structure(i, sx[i], sy[i] + 2, B_HOUSE)
        nations[i].tiles = 49

    invalidate_map_stats()
    atlas.minimap_dirty = True
    atlas.rebuild_minimap(game_map, nations)
    tile_zoom = 26.0
    center_camera_on(sx[my_nation_id] + 0.5, sy[my_nation_id] + 0.5, compute_layout())
    log_messages.clear()
    note("World created! Level %d ready. 118 Elements & Heavy Machinery online!", campaign_level)


def start_custom_world(mode_cfg: dict):
    global W, H, nations, game_map, ram_world, huge_world_active, ai_batch_cursor
    global active_world_mode_id, active_creative_mode, active_hardcore_mode, active_ffa_mode
    global cam_x, cam_y, tile_zoom, campaign_level, level_target_tiles, level_elapsed_time, paused

    active_world_mode_id = mode_cfg["id"]
    active_creative_mode = bool(mode_cfg["creative"])
    active_hardcore_mode = bool(mode_cfg["hardcore"])
    active_ffa_mode = bool(mode_cfg["ffa"])
    target_w = int(mode_cfg["w"])
    target_h = int(mode_cfg["h"])
    enemy_count = int(mode_cfg["enemies"])

    huge_world_active = (target_w >= 2000 or target_h >= 2000 or enemy_count > 64)
    ai_batch_cursor = 2
    paused = False
    level_elapsed_time = 0.0
    campaign_level = 1
    particles.clear()
    floating_texts.clear()
    moving_units.clear()
    detonations.clear()
    blasts.clear()
    build_pop.clear()
    active_craft_jobs.clear()

    if huge_world_active and HAS_NUMPY:
        W, H = target_w, target_h
        total_nations = 1 + enemy_count
        nations = [Nation("Neutral", pr.GRAY)]
        for i in range(1, total_nations + 1):
            n = Nation(settings.player_name if i == 1 else f"Rival #{i - 1}", _make_nation_color(i))
            nations.append(n)
        ram_world = RamWorldStore(W, H, total_nations + 1, seed=random.randint(1, 99999))
        coords = ram_world.place_nations_ffa(total_nations)
        ram_world.recompute_nation_tile_counts(nations)
        for idx_n, (cx_p, cy_p) in enumerate(coords, start=1):
            if idx_n < len(nations):
                nations[idx_n].capitol_x = cx_p
                nations[idx_n].capitol_y = cy_p
        game_map = []
        px, py = coords[0] if coords else (W // 2, H // 2)
        tile_zoom = 20.0
        center_camera_on(float(px), float(py), compute_layout())
        level_target_tiles = max(100, int((W * H) * 0.12))
    else:
        setup_level(1, multiplayer=False, broadcast=False, carry_over=False)
        if active_creative_mode:
            refill_creative_or_cheat()

    set_state(STATE_CAMPAIGN)
    mode_label = mode_cfg["name_de"] if settings.language == "de" else mode_cfg["name_en"]
    note("Created World: %s (%dx%d)", mode_label, W, H)


def set_state(new_state: int):
    global current_state, menu_anim_t
    if new_state == STATE_MENU and current_state != STATE_MENU:
        menu_anim_t = 0.0
    current_state = new_state


# ==============================================================================
# MAP RENDERING (WITH MULTI-TILE HEAVY MACHINERY, CLAIM BRUSH PREVIEW & CRAFT ANIM)
# ==============================================================================
def draw_tex_rect(tex: Optional[pr.Texture2D], px: float, py: float, pw: float, ph: float, tint: pr.Color = pr.WHITE):
    if tex is None:
        pr.draw_rectangle(int(px), int(py), int(pw), int(ph), _as_color(tint))
        return
    src = pr.Rectangle(0.0, 0.0, float(tex.width), float(tex.height))
    dst = pr.Rectangle(float(px), float(py), float(pw), float(ph))
    pr.draw_texture_pro(tex, src, dst, pr.Vector2(0.0, 0.0), 0.0, _as_color(tint))


def draw_map(layout: Layout):
    global view_shake_x, view_shake_y
    _, tex_px, draw_details, _ = TEXTURE_MODES[max(0, min(len(TEXTURE_MODES) - 1, settings.texture_quality_idx))]
    ts = max(3, int(round(tile_zoom)))
    lod_vis = (layout.map_area_w / tile_zoom) * (layout.win_h / tile_zoom)
    lod = max(1, int(math.ceil(math.sqrt(lod_vis / 5000.0))))
    tsw = ts * lod + 1
    water_tex = atlas.water_a if int(anim_time * 2.0) % 2 == 0 else atlas.water_b

    shake_x = random.uniform(-screen_shake * 8.0, screen_shake * 8.0) if (screen_shake > 0.0 and settings.screen_shake_enabled) else 0.0
    shake_y = random.uniform(-screen_shake * 8.0, screen_shake * 8.0) if (screen_shake > 0.0 and settings.screen_shake_enabled) else 0.0

    view_shake_x, view_shake_y = shake_x, shake_y
    lvl_fx = fx_level()
    wave_phase = int(anim_time * 12.0)
    wave_on = lvl_fx >= 1 and ts >= 8
    foam_on = lvl_fx >= 2
    border_a = int(205 + 40 * math.sin(anim_time * 2.2))
    anchors_to_draw = []
    pr.begin_scissor_mode(0, 0, layout.map_area_w, layout.win_h)
    pr.clear_background(pr.Color(14, 22, 36, 255))

    x0 = max(0, int(cam_x))
    y0 = max(0, int(cam_y))
    x1 = min(W, int(math.ceil(cam_x + layout.map_area_w / tile_zoom)))
    y1 = min(H, int(math.ceil(cam_y + layout.win_h / tile_zoom)))

    if huge_world_active and ram_world is not None and HAS_NUMPY:
        step = 1 if tile_zoom >= 4.0 else max(1, int(4.0 / tile_zoom))
        for y in range(y0, y1, step):
            py = int((y - cam_y) * tile_zoom + shake_y)
            row_own = ram_world.owner[y]
            row_bld = ram_world.bldg[y]
            for x in range(x0, x1, step):
                px = int((x - cam_x) * tile_zoom + shake_x)
                own = int(row_own[x])
                if own < 0:
                    col = pr.Color(24, 68, 132, 255)
                elif own == 0:
                    col = pr.Color(56, 94, 52, 255)
                else:
                    ncol = nations[own].col if own < len(nations) else pr.RED
                    col = blend_tile_color(pr.Color(56, 94, 52, 255), ncol, settings.tile_opacity)
                sz_draw = int(math.ceil(tile_zoom * step)) + 1
                pr.draw_rectangle(px, py, sz_draw, sz_draw, col)
                b_val = int(row_bld[x])
                if b_val != B_NONE and ts >= 10:
                    b_tex = atlas.buildings.get(b_val)
                    if b_tex is not None:
                        draw_tex_rect(b_tex, px, py, tile_zoom, tile_zoom, pr.WHITE)
    else:
        use_tex = (ts >= 12 and tex_px > 0)
        for y in range(y0, y1, lod):
            py = int((y - cam_y) * tile_zoom + shake_y)
            row = game_map[y]
            for x in range(x0, x1, lod):
                px = int((x - cam_x) * tile_zoom + shake_x)
                t = row[x]
                if t.owner == -1:
                    wi = (x * 3 + y * 2 + wave_phase) & 63
                    if use_tex:
                        draw_tex_rect(water_tex, px, py, tsw, tsw, WAVE_TINT[wi] if wave_on else pr.WHITE)
                    else:
                        pr.draw_rectangle(px, py, tsw, tsw, WAVE_PLAIN[wi] if wave_on else pr.Color(24, 72, 146, 255))
                    continue

                if t.fallout > 0:
                    base_col, base_tex = pr.Color(62, 88, 42, 255), atlas.fallout_tex
                elif t.elevation > 0:
                    base_col, base_tex = pr.Color(84, 118, 74, 255), atlas.grass_high
                elif t.coastal:
                    base_col, base_tex = pr.Color(186, 168, 118, 255), atlas.sand
                else:
                    base_col = pr.Color(54, 94, 50, 255) if t.variant == 0 else pr.Color(60, 100, 54, 255)
                    base_tex = atlas.grass_a if t.variant == 0 else atlas.grass_b

                if 1 <= t.owner < len(nations):
                    preset_rgba = TERRITORY_COLOR_PRESETS[settings.tile_color_idx][1]
                    tint_col = _as_color(preset_rgba) if (t.owner == my_nation_id and preset_rgba is not None) else _as_color(nations[t.owner].col)
                    merged_col = blend_tile_color(base_col, tint_col, settings.tile_opacity)
                else:
                    merged_col = base_col

                if t.fallout > 0 and ts >= 6:
                    fp = FALLOUT_PULSE[(x * 5 + y * 3 + wave_phase // 2) & 31]
                    merged_col = pr.Color((merged_col.r + fp.r) // 2, (merged_col.g + fp.g) // 2, (merged_col.b + fp.b) // 2, 255)

                if use_tex:
                    draw_tex_rect(base_tex, px, py, tsw, tsw, merged_col)
                else:
                    pr.draw_rectangle(px, py, tsw, tsw, merged_col)

                if t.coastal and foam_on and ts >= 10:
                    pr.draw_rectangle_lines_ex(pr.Rectangle(px + 0.5, py + 0.5, float(ts), float(ts)), 1.5,
                                               pr.Color(255, 255, 255, FOAM_A[(x * 2 + y * 3 + wave_phase // 2) & 31]))

                if 1 <= t.owner < len(nations) and settings.territory_borders and ts >= 6 and lod == 1:
                    preset_rgba = TERRITORY_COLOR_PRESETS[settings.tile_color_idx][1]
                    b_col = _as_color(preset_rgba) if (t.owner == my_nation_id and preset_rgba is not None) else _as_color(nations[t.owner].col)
                    edge_col = pr.Color(min(255, b_col.r + 35), min(255, b_col.g + 35), min(255, b_col.b + 35), border_a)
                    thick = 2 if ts >= 14 else 1
                    if y == 0 or game_map[y - 1][x].owner != t.owner:
                        pr.draw_rectangle(px, py, ts + 1, thick, edge_col)
                    if y == H - 1 or game_map[y + 1][x].owner != t.owner:
                        pr.draw_rectangle(px, py + ts + 1 - thick, ts + 1, thick, edge_col)
                    if x == 0 or game_map[y][x - 1].owner != t.owner:
                        pr.draw_rectangle(px, py, thick, ts + 1, edge_col)
                    if x == W - 1 or game_map[y][x + 1].owner != t.owner:
                        pr.draw_rectangle(px + ts + 1 - thick, py, thick, ts + 1, edge_col)

                if t.b != B_NONE and t.anchor_dx == 0 and t.anchor_dy == 0 and ts >= 10:
                    anchors_to_draw.append((x, y, t.b))

        # Draw multi-tile & single-tile structures spanning their full footprint!
        for ax, ay, b_type in anchors_to_draw:
            info = BI.get(b_type, BI[B_NONE])
            fw, fh = max(1, info.footprint_w), max(1, info.footprint_h)
            px = (ax - cam_x) * tile_zoom + shake_x
            py = (ay - cam_y) * tile_zoom + shake_y
            bw_px = fw * tile_zoom
            bh_px = fh * tile_zoom
            b_tex = atlas.buildings.get(b_type)
            pop_t0 = build_pop.get((ax, ay))
            if pop_t0 is not None and anim_time - pop_t0 < 0.5:
                pa = (anim_time - pop_t0) / 0.5
                sc = max(0.05, fx_back(pa))
                draw_tex_rect(b_tex, px + bw_px * (1.0 - sc) * 0.5, py + bh_px * (1.0 - sc) * 0.5, bw_px * sc, bh_px * sc, pr.WHITE)
                pr.draw_circle_lines(int(px + bw_px * 0.5), int(py + bh_px * 0.5), max(4.0, bw_px * (0.3 + 0.9 * pa)), fxc(255, 255, 255, 220 * (1.0 - pa)))
            else:
                if pop_t0 is not None:
                    build_pop.pop((ax, ay), None)
                draw_tex_rect(b_tex, px, py, bw_px, bh_px, pr.WHITE)

            if draw_details and ts >= 14:
                cx_b = px + bw_px * 0.5
                cy_b = py + bh_px * 0.5
                # Animated Chemical Plant / Reactor / Particle Forge / Army Base visuals!
                if b_type == B_CHEM_PLANT:
                    pulse = 0.5 + 0.5 * math.sin(anim_time * 4.2 + ax)
                    pr.draw_circle(int(cx_b), int(cy_b), max(3.0, tile_zoom * 0.25 * (0.8 + 0.3 * pulse)), pr.Color(75, 225, 255, int(130 + 90 * pulse)))
                    pr.draw_circle_lines(int(cx_b), int(cy_b), max(6.0, tile_zoom * 0.45 * pulse), pr.Color(140, 240, 255, 200))
                elif b_type == B_PLANT:
                    pulse = 0.5 + 0.5 * math.sin(anim_time * 3.8 + ay)
                    pr.draw_circle(int(cx_b), int(cy_b), max(4.0, tile_zoom * 0.32 * (0.85 + 0.25 * pulse)), pr.Color(65, 255, 130, int(140 + 95 * pulse)))
                    ang = anim_time * 3.0
                    for orb in range(3):
                        oa = ang + orb * (2.0 * math.pi / 3.0)
                        pr.draw_circle(int(cx_b + math.cos(oa) * tile_zoom * 0.48), int(cy_b + math.sin(oa) * tile_zoom * 0.48), 2.5, pr.Color(180, 255, 160, 240))
                elif b_type == B_PARTICLE_FORGE:
                    for ring_i in range(2):
                        ang = anim_time * (5.5 if ring_i == 0 else -4.0)
                        rr = tile_zoom * (0.65 + ring_i * 0.35)
                        pr.draw_circle(int(cx_b + math.cos(ang) * rr), int(cy_b + math.sin(ang) * rr), 3.5, pr.GOLD if ring_i == 0 else pr.Color(220, 110, 255, 255))
                elif b_type == B_ARMY_BASE:
                    # Rotating radar dish sweep on Army Base
                    ang = anim_time * 2.6
                    pr.draw_line(int(cx_b), int(cy_b), int(cx_b + math.cos(ang) * tile_zoom * 0.7), int(cy_b + math.sin(ang) * tile_zoom * 0.7), pr.Color(125, 255, 140, 220))
                elif b_type == B_WINDMILL:
                    for b_idx in range(3):
                        ang = anim_time * 4.5 + b_idx * (2.0 * math.pi / 3.0)
                        pr.draw_line(int(cx_b), int(cy_b), int(cx_b + math.cos(ang) * tile_zoom * 0.32), int(cy_b + math.sin(ang) * tile_zoom * 0.32), pr.WHITE)
                elif b_type in (B_STEEL, B_MINE, B_HEAVY_REFINERY, B_OILRIG, B_FACTORY_TANK) and lvl_fx >= 2:
                    # rising smoke from chimneys
                    for k_s in range(3):
                        ph = (anim_time * 0.6 + k_s / 3.0 + ax * 0.13) % 1.0
                        pr.draw_circle(int(cx_b + math.sin(ph * 6.0 + ax) * 3.0 + tile_zoom * 0.2), int(cy_b - ph * tile_zoom * 0.95),
                                       tile_zoom * (0.10 + 0.18 * ph), pr.Color(150, 150, 156, int(120 * (1.0 - ph))))
                elif b_type in (B_SILO, B_AIRBASE, B_BOMBER_BASE):
                    if int(anim_time * 2.0 + ax) % 2 == 0:
                        pr.draw_circle(int(cx_b + tile_zoom * 0.3), int(cy_b - tile_zoom * 0.3), max(2.0, tile_zoom * 0.08), pr.Color(255, 60, 50, 255))
                elif b_type in (B_ORBITAL_CANNON, B_ANTIMATTER):
                    pulse = 0.5 + 0.5 * math.sin(anim_time * 5.0 + ax)
                    pr.draw_circle(int(cx_b), int(cy_b), max(3.0, tile_zoom * 0.3 * (0.8 + 0.4 * pulse)), pr.Color(190, 120, 255, int(90 + 110 * pulse)))
                elif b_type == B_LAB:
                    if int(anim_time * 3.0 + ay) % 2 == 0:
                        pr.draw_circle(int(cx_b - tile_zoom * 0.25), int(cy_b - tile_zoom * 0.25), max(2.0, tile_zoom * 0.07), pr.Color(90, 230, 255, 255))

    # Draw active crafting process rings & progress bars directly on the map!
    for job in active_craft_jobs:
        sx = (job.gx - cam_x) * tile_zoom
        sy = (job.gy - cam_y) * tile_zoom
        if -80 <= sx <= layout.map_area_w + 80 and -80 <= sy <= layout.win_h + 80:
            prog = max(0.0, min(1.0, job.elapsed / max(0.01, job.duration)))
            ring_r = tile_zoom * (0.6 + 0.5 * math.sin(anim_time * 6.0))
            pr.draw_circle_lines(int(sx), int(sy), ring_r, pr.GOLD)
            bar_w = max(36.0, tile_zoom * 1.6)
            pr.draw_rectangle(int(sx - bar_w * 0.5), int(sy - tile_zoom * 0.9), int(bar_w), 6, pr.Color(15, 20, 30, 220))
            pr.draw_rectangle(int(sx - bar_w * 0.5), int(sy - tile_zoom * 0.9), int(bar_w * prog), 6, pr.Color(85, 245, 145, 255))

    if settings.grid_overlay and ts >= 16:
        grid_c = pr.Color(255, 255, 255, 22)
        for x in range(x0, x1 + 1):
            lx = int((x - cam_x) * tile_zoom)
            pr.draw_line(lx, 0, lx, layout.win_h, grid_c)
        for y in range(y0, y1 + 1):
            ly = int((y - cam_y) * tile_zoom)
            pr.draw_line(0, ly, layout.map_area_w, ly, grid_c)

    # Hover cursor preview (shows multi-tile footprint OR 1x1..10x10 claim brush!)
    mouse = pr.get_mouse_position()
    if mouse.x < layout.map_area_w:
        gx = int(cam_x + mouse.x / tile_zoom)
        gy = int(cam_y + mouse.y / tile_zoom)
        if inb(gx, gy):
            hx = (gx - cam_x) * tile_zoom
            hy = (gy - cam_y) * tile_zoom
            if selected_tool == TOOL_CLAIM:
                sz = max(1, min(10, claim_brush_size))
                pr.draw_rectangle_lines_ex(pr.Rectangle(hx, hy, tile_zoom * sz, tile_zoom * sz), 2.5, pr.GOLD)
                draw_text_safe(f"{sz}x{sz}", hx + 4, hy - 16, 12, pr.GOLD)
            elif selected_tool in (TOOL_LAUNCH_ICBM, TOOL_ORBITAL_CANNON, TOOL_BOMBER, TOOL_AIRSTRIKE):
                rad_t = {TOOL_LAUNCH_ICBM: 25.0, TOOL_ORBITAL_CANNON: 6.0, TOOL_BOMBER: 3.0, TOOL_AIRSTRIKE: 1.5}[selected_tool]
                pulse_h = 0.5 + 0.5 * math.sin(anim_time * 6.0)
                col_h = (255, 70, 60) if selected_tool == TOOL_LAUNCH_ICBM else ((200, 130, 255) if selected_tool == TOOL_ORBITAL_CANNON else (255, 170, 60))
                cxh, cyh = hx + tile_zoom * 0.5, hy + tile_zoom * 0.5
                pr.draw_circle_lines(int(cxh), int(cyh), rad_t * tile_zoom, fxc(col_h[0], col_h[1], col_h[2], 110 + 90 * pulse_h))
                pr.draw_circle(int(cxh), int(cyh), rad_t * tile_zoom, fxc(col_h[0], col_h[1], col_h[2], 20))
                pr.draw_line(int(cxh - 14), int(cyh), int(cxh + 14), int(cyh), fxc(col_h[0], col_h[1], col_h[2], 230))
                pr.draw_line(int(cxh), int(cyh - 14), int(cxh), int(cyh + 14), fxc(col_h[0], col_h[1], col_h[2], 230))
            elif selected_tool in BI and selected_tool not in (B_NONE, B_CAPITOL):
                info = BI[selected_tool]
                fw, fh = max(1, info.footprint_w), max(1, info.footprint_h)
                pr.draw_rectangle_lines_ex(pr.Rectangle(hx, hy, tile_zoom * fw, tile_zoom * fh), 2.5, pr.SKYBLUE)
                if fw > 1 or fh > 1:
                    draw_text_safe(f"{fw}x{fh}", hx + 4, hy - 16, 12, pr.SKYBLUE)
            else:
                pr.draw_rectangle_lines_ex(pr.Rectangle(hx, hy, tile_zoom, tile_zoom), 2.0, pr.YELLOW)

    _draw_fx_layers(layout, anchors_to_draw)

    pr.end_scissor_mode()


# ==============================================================================
# RIGHT CONTROL PANEL (6 TABS INCLUDING PERIODIC TABLE & CHEM/REACTOR CRAFTING)
# ==============================================================================
def draw_panel(layout: Layout):
    global current_tab, selected_tool, paused, speed_idx, claim_brush_size, selected_recipe_idx, periodic_scroll_row, search_focus_tab
    px = layout.panel_x
    pw = layout.panel_w
    pad = 14
    inner_w = pw - pad * 2
    x0 = px + pad
    mouse = pr.get_mouse_position()

    pr.draw_rectangle(px, 0, pw, layout.win_h, TH("panel"))
    pr.draw_line(px, 0, px, layout.win_h, TH("edge"))
    pr.draw_rectangle(px, 0, pw, 3, TH("accent"))

    p = nations[my_nation_id]
    mode_tag = "CREATIVE" if active_creative_mode else (f"WORLD {W}x{H}" if huge_world_active else f"LEVEL {campaign_level}/100")
    draw_text_fit(mode_tag, x0, 8, inner_w * 0.44, 20, TH("accent"), min_size=14)
    draw_text_fit(f"FPS: {pr.get_fps()}", x0 + inner_w * 0.46, 11, inner_w * 0.22, 13, pr.GREEN, min_size=11)
    draw_text_fit(p.name, x0 + inner_w * 0.69, 11, inner_w * 0.31, 13, p.col, min_size=11)

    y = 32
    prog, prog_label, _, _ = compute_level_progress()
    pr.draw_rectangle(int(x0), int(y), int(inner_w), 16, TH("input"))
    pr.draw_rectangle(int(x0), int(y), max(0, int(inner_w * prog)), 16, pr.Color(65, 195, 115, 255))
    draw_text_fit(prog_label, x0 + 6, y + 2, inner_w - 12, 11, pr.WHITE, min_size=10)

    y += 20
    draw_hud_resources(p, x0, y, inner_w)
    y += 25
    y += 17
    draw_text_fit(f"Pop {p.pop:.0f}/{p.pop_cap:.0f}  Tiles {p.tiles}  Inf {p.infantry}  Tanks {p.tanks}  Jets {p.jets}  Nukes {p.icbms}", x0, y, inner_w, 12, TH("accent2"), min_size=10)
    y += 17
    tips = TIPS.get(settings.language, TIPS["en"])
    draw_text_fit(f"{tr('tip')}: {tips[int(anim_time / 9.0) % len(tips)]}", x0, y, inner_w, 11, TH("dim"), min_size=9)

    # 6 Navigation Tabs
    y += 20
    tabs = [tr("tab_econ"), tr("tab_mil"), tr("tab_chem"), tr("tab_orders"), tr("tab_tech"), tr("tab_policy"),
            loc("STATS", "STATISTIK"), loc("INTEL", "INFO")]
    tab_gap = 4
    per_row = 4
    tab_w = (inner_w - tab_gap * (per_row - 1)) / per_row
    for i, tname in enumerate(tabs):
        rr_t, cc_t = i // per_row, i % per_row
        if draw_button(pr.Rectangle(x0 + cc_t * (tab_w + tab_gap), y + rr_t * 27, tab_w, 24), tname, current_tab == i, font_size=11):
            current_tab = i

    y += 56
    col_gap = 8
    col_w = (inner_w - col_gap) / 2.0
    info_line = ""

    # Search focus always belongs to the visible tab
    if search_focus_tab not in (-1, current_tab):
        search_focus_tab = -1

    t_title, t_sub, t_hint = TAB_HEADERS.get(settings.language, TAB_HEADERS["en"])[current_tab]
    draw_text_fit(t_title, x0, y, inner_w * 0.36, 13, TH("accent"), min_size=11)
    draw_text_fit(t_sub, x0 + inner_w * 0.36 + 6, y + 2, inner_w * 0.64 - 6, 11, TH("dim"), min_size=9)
    y += 18
    bar_y = y
    y += 28
    q = search_query(current_tab)
    res_shown, res_total = 0, 0
    no_match_txt = tr("no_results")

    if current_tab == 0:
        econ_all = [
            B_HOUSE, B_FARM, B_WINDMILL, B_PLANT, B_MINE, B_STEEL,
            B_OILRIG, B_LAB, B_CHEM_PLANT, B_HEAVY_REFINERY, B_PARTICLE_FORGE, B_ANTIMATTER,
            B_HOSPITAL, B_MARKET,
        ]
        econ_b = [b for b in econ_all if text_matches(q, BI[b].name, BI[b].short, BI[b].desc, " ".join(BI[b].req_elements.keys()))]
        res_shown, res_total = len(econ_b), len(econ_all)
        for i, b in enumerate(econ_b):
            cost, _, _, _ = get_building_cost(b, my_nation_id)
            rect = pr.Rectangle(x0 + (i % 2) * (col_w + col_gap), y + (i // 2) * 30, col_w, 26)
            if draw_button(rect, f"{BI[b].short} (${cost})", selected_tool == b, font_size=11):
                selected_tool = b
            if pr.check_collision_point_rec(mouse, rect):
                req_str = " ".join(f"{k}:{v}" for k, v in BI[b].req_elements.items())
                info_line = f"{BI[b].name} [{req_str or 'No Elem'}]: {BI[b].desc}"
        if not econ_b:
            draw_text_fit(no_match_txt, x0, y + 6, inner_w, 12, TH("warn"), min_size=10)

    elif current_tab == 1:
        mil_all = [B_BARRACKS, B_ARMY_BASE, B_FACTORY_TANK, B_AIRBASE, B_BOMBER_BASE, B_FORT, B_SILO, B_ORBITAL_CANNON, B_RADAR]
        mil_b = [b for b in mil_all if text_matches(q, BI[b].name, BI[b].short, BI[b].desc, " ".join(BI[b].req_elements.keys()))]
        res_shown, res_total = len(mil_b), len(mil_all)
        for i, b in enumerate(mil_b):
            cost, _, _, _ = get_building_cost(b, my_nation_id)
            rect = pr.Rectangle(x0 + (i % 2) * (col_w + col_gap), y + (i // 2) * 34, col_w, 30)
            if draw_button(rect, f"{BI[b].short} (${cost})", selected_tool == b, font_size=11):
                selected_tool = b
            if pr.check_collision_point_rec(mouse, rect):
                req_str = " ".join(f"{k}:{v}" for k, v in BI[b].req_elements.items())
                info_line = f"{BI[b].name} [{req_str or 'No Elem'}]: {BI[b].desc}"
        if not mil_b:
            draw_text_fit(no_match_txt, x0, y + 6, inner_w, 12, TH("warn"), min_size=10)

    elif current_tab == 2:
        # CHEMICAL PLANT, REACTOR CRAFTING & FULL 118-ELEMENT PERIODIC TABLE (both are searchable)
        rec_ids = [
            i for i, r in enumerate(CRAFT_RECIPES)
            if text_matches(q, r.name, r.facility_label, " ".join(r.inputs.keys()),
                            " ".join(r.outputs_elem.keys()), " ".join(r.outputs_res.keys()))
        ]
        els = [e for e in PERIODIC_TABLE if text_matches(q, e[0], e[1], e[2], e[3])]
        res_shown = len(rec_ids) + len(els)
        res_total = len(CRAFT_RECIPES) + len(PERIODIC_TABLE)

        by = y
        draw_text_fit(tr("chem_recipes"), x0, by, inner_w * 0.65, 12, TH("accent"), min_size=10)
        if draw_button(pr.Rectangle(x0 + inner_w * 0.62, by - 2, inner_w * 0.38, 22), tr("extract_elements"), font_size=10):
            if p.money >= 120 or cheat_mode or active_creative_mode:
                if not (cheat_mode or active_creative_mode):
                    p.money -= 120
                for _ in range(8):
                    sym = random.choice(ALL_SYMBOLS)
                    p.elements[sym] = p.elements.get(sym, 0) + 1
                note("Extracted 8 random Periodic Table elements!")
            else:
                note("Need $120 to extract elements.")

        by += 22
        if rec_ids:
            cur = selected_recipe_idx % len(CRAFT_RECIPES)
            if cur not in rec_ids:
                cur = rec_ids[0]
                selected_recipe_idx = cur
            pos = rec_ids.index(cur)
            rec = CRAFT_RECIPES[cur]
            if draw_button(pr.Rectangle(x0, by, 30, 24), "<", font_size=13):
                selected_recipe_idx = rec_ids[(pos - 1) % len(rec_ids)]
            draw_text_fit(f"{rec.name} ({rec.facility_label} | {rec.duration:.0f}s)", x0 + 34, by + 5, inner_w - 68, 11, pr.Color(*rec.color, 255), min_size=10)
            if draw_button(pr.Rectangle(x0 + inner_w - 30, by, 30, 24), ">", font_size=13):
                selected_recipe_idx = rec_ids[(pos + 1) % len(rec_ids)]

            by += 26
            in_str = ", ".join(f"{k} x{v} (have {p.elements.get(k, 0)})" for k, v in rec.inputs.items())
            draw_text_fit(f"Needs: ${rec.money_cost} + {in_str}", x0, by, inner_w, 10, TH("dim"), min_size=9)
            by += 14
            out_parts = [f"+{v} {k}" for k, v in rec.outputs_elem.items()] + [f"+{v:.0f} {k}" for k, v in rec.outputs_res.items()]
            draw_text_fit(f"Produces: {', '.join(out_parts)}", x0, by, inner_w * 0.64, 10, pr.GREEN, min_size=9)
            if draw_button(pr.Rectangle(x0 + inner_w * 0.65, by - 3, inner_w * 0.35, 22), tr("start_craft"), True, font_size=10):
                start_craft_job(my_nation_id, rec)
        else:
            draw_text_fit(no_match_txt, x0, by + 5, inner_w, 11, TH("warn"), min_size=10)
            by += 40

        # Mini Periodic Table Grid (scrollable, filtered by the search)
        by += 22
        cols_pt = 9
        total_rows = (len(els) + cols_pt - 1) // cols_pt
        max_scroll = max(0, total_rows - 4)
        periodic_scroll_row = max(0, min(max_scroll, periodic_scroll_row))
        if els:
            draw_text_fit(f"{tr('periodic_table')} (Rows {periodic_scroll_row + 1}-{min(total_rows, periodic_scroll_row + 4)}/{total_rows})", x0, by, inner_w - 64, 11, TH("accent2"), min_size=10)
        else:
            draw_text_fit(f"{tr('periodic_table')} - 0", x0, by, inner_w - 64, 11, TH("warn"), min_size=10)
        if draw_button(pr.Rectangle(x0 + inner_w - 60, by - 2, 28, 18), "^", font_size=11):
            periodic_scroll_row = max(0, periodic_scroll_row - 1)
        if draw_button(pr.Rectangle(x0 + inner_w - 28, by - 2, 28, 18), "v", font_size=11):
            periodic_scroll_row = min(max_scroll, periodic_scroll_row + 1)

        by += 18
        cell_w = (inner_w - (cols_pt - 1) * 3) / cols_pt
        cell_h = 24
        start_idx = periodic_scroll_row * cols_pt
        for slot in range(36):
            idx_el = start_idx + slot
            if idx_el >= len(els):
                break
            z_num, sym, el_name, el_cat = els[idx_el]
            have = p.elements.get(sym, 0)
            cx_cell = x0 + (slot % cols_pt) * (cell_w + 3)
            cy_cell = by + (slot // cols_pt) * (cell_h + 3)
            c_rect = pr.Rectangle(cx_cell, cy_cell, cell_w, cell_h)
            bg_c = pr.Color(36, 72, 56, 255) if have > 0 else TH("card")
            pr.draw_rectangle_rec(c_rect, bg_c)
            pr.draw_rectangle_lines_ex(c_rect, 1.0, TH("accent") if have >= 3 else (TH("accent2") if have > 0 else TH("card_edge")))
            draw_text_fit(f"{sym}:{have}", cx_cell + 2, cy_cell + 6, cell_w - 4, 10, pr.WHITE if have > 0 else pr.GRAY, min_size=8)
            if pr.check_collision_point_rec(mouse, c_rect):
                info_line = f"#{z_num} {el_name} ({sym}) [{el_cat}] - Stockpile: {have}"

    elif current_tab == 3:
        by = y
        # Claim Size Brush Controls (1x1 up to 10x10 limit!)
        draw_text_fit(f"{tr('claim_size')} {claim_brush_size}x{claim_brush_size} (Max 10x10)", x0, by + 4, inner_w - 86, 12, TH("accent"), min_size=10)
        if draw_button(pr.Rectangle(x0 + inner_w - 80, by, 36, 24), "-", font_size=14):
            claim_brush_size = max(1, claim_brush_size - 1)
        if draw_button(pr.Rectangle(x0 + inner_w - 38, by, 36, 24), "+", font_size=14):
            claim_brush_size = min(10, claim_brush_size + 1)

        by += 28
        c_cost = claim_brush_cost(my_nation_id, claim_brush_size)

        def _train_inf():
            if p.money >= 40:
                p.money -= 40
                p.infantry += 4

        def _build_tank():
            if p.money >= 100 and p.steel >= 15 and p.oil >= 10:
                p.money -= 100
                p.steel -= 15
                p.oil -= 10
                p.tanks += 1

        def _build_icbm():
            if p.money >= 220 and p.steel >= 35 and p.oil >= 25:
                p.money -= 220
                p.steel -= 35
                p.oil -= 25
                p.icbms += 1

        # (label, search keywords, tool id or None, action or None, danger, wide)
        orders = [
            (tr("claim_cost", sz=claim_brush_size, cost=f"{c_cost:.0f}"), "claim land territory expand brush border", TOOL_CLAIM, None, False, False),
            ("Send Army / Attack", "army attack troops invade send move", TOOL_SEND_UNITS, None, False, False),
            ("Train Inf x4 ($40)", "train infantry soldiers recruit", None, _train_inf, False, False),
            ("Build Tank ($100)", "tank armor vehicle steel oil build", None, _build_tank, False, False),
            ("Jet Strike (25 Oil)", "jet airstrike air plane oil", TOOL_AIRSTRIKE, None, False, False),
            ("Bomber (40 Oil)", "bomber air raid plane oil", TOOL_BOMBER, None, False, False),
            ("Build ICBM ($220)", "icbm missile nuke rocket steel oil build", None, _build_icbm, False, False),
            ("Fire Nuke 50x50!", "nuke nuclear launch icbm missile fire", TOOL_LAUNCH_ICBM, None, True, False),
            ("Orbital Cannon Beam (3 Antimatter)", "orbital cannon beam laser space antimatter", TOOL_ORBITAL_CANNON, None, False, True),
        ]
        shown = [o for o in orders if text_matches(q, o[0], o[1])]
        res_shown, res_total = len(shown), len(orders)
        grid = [(o[0], o[2] is not None and selected_tool == o[2], o[4], o[5]) for o in shown]
        clicked = draw_item_grid(grid, x0, by, inner_w, col_gap, 27, 31)
        if clicked is not None:
            o = shown[clicked]
            if o[2] is not None:
                selected_tool = o[2]
            elif o[3] is not None:
                o[3]()
        if not shown:
            draw_text_fit(no_match_txt, x0, by + 6, inner_w, 12, TH("warn"), min_size=10)

    elif current_tab == 4:
        techs_all = [
            ("Composite Armor (50 Sci)", p.tech_armor, 50, "armor"),
            ("Blitzkrieg (100 Sci)", p.tech_blitz, 100, "blitz"),
            ("Logistics -15% (75 Sci)", p.tech_logistics, 75, "logistics"),
            ("Radar Grid (60 Sci)", p.tech_radar, 60, "radar"),
            ("Precision Strikes (90 Sci)", p.tech_precision, 90, "precision"),
            ("Presidential Guard (110 Sci)", p.tech_guard, 110, "guard"),
            ("ABM Shield (120 Sci)", p.tech_abm, 120, "abm"),
            ("Thermonuclear (150 Sci)", p.tech_nuke, 150, "nuke"),
        ]
        techs = [t for t in techs_all if text_matches(q, t[0], t[3])]
        res_shown, res_total = len(techs), len(techs_all)
        for idx, (label, unlocked, cost_s, key) in enumerate(techs):
            rect = pr.Rectangle(x0 + (idx % 2) * (col_w + col_gap), y + (idx // 2) * 35, col_w, 30)
            if draw_button(rect, label, unlocked, font_size=11):
                if not unlocked and p.science >= cost_s:
                    p.science -= cost_s
                    setattr(p, f"tech_{key}", True)
                    note("Researched %s!", label)
        if not techs:
            draw_text_fit(no_match_txt, x0, y + 6, inner_w, 12, TH("warn"), min_size=10)

    elif current_tab == 5:
        def _set_tax(v):
            p.tax = v

        def _toggle_forever():
            settings.play_forever = not settings.play_forever
            settings.save()

        def _toggle_fix():
            settings.auto_fix_meltdown = not settings.auto_fix_meltdown
            settings.save()

        def _next_theme():
            settings.theme_idx = (settings.theme_idx + 1) % len(THEMES)
            settings.save()

        # (label, search keywords, active, action, wide)
        pol = [
            ("Low Tax", "tax income low money happy", p.tax == 0, lambda: _set_tax(0), False),
            ("Normal", "tax income normal money default", p.tax == 1, lambda: _set_tax(1), False),
            ("High Tax", "tax income high money", p.tax == 2, lambda: _set_tax(2), False),
            ("Emergency", "tax income emergency money war", p.tax == 3, lambda: _set_tax(3), False),
            (f"{tr('play_forever')} {'ON' if settings.play_forever else 'OFF'}", "play forever endless rules", settings.play_forever, _toggle_forever, True),
            (f"{tr('auto_fix')} {'ON' if settings.auto_fix_meltdown else 'OFF'}", "auto fix meltdown reactor stabilize rules", settings.auto_fix_meltdown, _toggle_fix, True),
            (f"{tr('theme')} {THEMES[settings.theme_idx]['name']}  (click to change)", "theme gui color colour style look design", False, _next_theme, True),
        ]
        shown = [o for o in pol if text_matches(q, o[0], o[1])]
        res_shown, res_total = len(shown), len(pol)
        grid = [(o[0], o[2], False, o[4]) for o in shown]
        clicked = draw_item_grid(grid, x0, y, inner_w, col_gap, 26, 30)
        if clicked is not None:
            shown[clicked][3]()
        if not shown:
            draw_text_fit(no_match_txt, x0, y + 6, inner_w, 12, TH("warn"), min_size=10)

    elif current_tab == 6:
        draw_stats_tab(x0, y, inner_w)
    elif current_tab == 7:
        draw_intel_tab(x0, y, inner_w)

    draw_search_bar(pr.Rectangle(x0, bar_y, inner_w, 24), current_tab, t_hint, res_shown, res_total)

    info_y = y + 214
    if not info_line and selected_tool in BI and selected_tool != B_NONE:
        bi = BI[selected_tool]
        req_s = " ".join(f"{k}:{v}" for k, v in bi.req_elements.items())
        info_line = f"{bi.name} ({bi.footprint_w}x{bi.footprint_h}) [{req_s or 'Standard'}]: {bi.desc}"
    miss = ""
    if selected_tool in BI and selected_tool not in (B_NONE, B_CAPITOL):
        miss = missing_text(b_type=selected_tool)
    elif selected_tool in ORDER_NEEDS:
        miss = missing_text(tool=selected_tool)
    base_line = info_line or "Right-drag map to pan | Mouse wheel to zoom | Ctrl+F = search"
    if miss:
        draw_text_fit(base_line, x0, info_y, inner_w, 11, TH("accent"), min_size=10)
        draw_text_fit(loc("MISSING: ", "FEHLT: ") + miss, x0, info_y + 15, inner_w, 11, fxc(RES_RED[0], RES_RED[1], RES_RED[2]), min_size=9)
    else:
        draw_text_fit(base_line, x0, info_y, inner_w, 11, TH("accent"), min_size=10)

    sp_y = info_y + 20
    sp_labels = [tr("pause"), "1x", "2x", "4x"]
    sp_w = (inner_w - 18) / 4.0
    for i, s in enumerate(sp_labels):
        act = paused if i == 0 else (not paused and speed_idx == i)
        if draw_button(pr.Rectangle(x0 + i * (sp_w + 6), sp_y, sp_w, 24), s, act, font_size=12):
            if i == 0:
                paused = not paused
            else:
                paused = False
                speed_idx = i

    save_y = sp_y + 28
    if draw_button(pr.Rectangle(x0, save_y, col_w, 24), tr("save_game"), font_size=11):
        open_save_gui("save")
    draw_text_fit(f"Auto-Save: {max(0, int(AUTOSAVE_INTERVAL - autosave_timer))}s", x0 + col_w + col_gap, save_y + 5, col_w, 11, TH("dim"), min_size=10)

    mm_y = save_y + 28
    bottom_btn_y = layout.win_h - 38
    mm_size = max(100.0, min(155.0, float(bottom_btn_y - mm_y - 6)))
    if atlas.minimap_tex is not None and not huge_world_active:
        draw_tex_rect(atlas.minimap_tex, x0, mm_y, mm_size, mm_size, pr.WHITE)
        pr.draw_rectangle_lines_ex(pr.Rectangle(x0, mm_y, mm_size, mm_size), 1.5, pr.GRAY)
    else:
        pr.draw_rectangle(int(x0), int(mm_y), int(mm_size), int(mm_size), pr.Color(15, 22, 34, 255))
        pr.draw_rectangle_lines_ex(pr.Rectangle(x0, mm_y, mm_size, mm_size), 1.5, TH("accent"))
        draw_text_fit(f"MAP {W}x{H}", x0 + 10, mm_y + mm_size * 0.44, mm_size - 20, 12, TH("accent2"), min_size=10)

    log_x = x0 + mm_size + 10
    log_w = max(110.0, inner_w - mm_size - 10)
    ly = mm_y
    draw_text_safe(tr("command_log"), log_x, ly, 11, TH("accent"))
    ly += 15
    for msg in log_messages[-max(1, int((bottom_btn_y - ly - 4) // 14)):]:
        draw_text_fit(msg, log_x, ly, log_w, 10, TH("dim"), min_size=9)
        ly += 14

    b_w = (inner_w - 16.0) / 3.0
    if draw_button(pr.Rectangle(x0, bottom_btn_y, b_w, 28), tr("main_menu"), font_size=12):
        save_game(silent=True, reason="menu")
        set_state(STATE_MENU)
    if draw_button(pr.Rectangle(x0 + b_w + 8.0, bottom_btn_y, b_w, 28), tr("white_house"), font_size=12):
        center_camera_on(p.capitol_x + 0.5, p.capitol_y + 0.5, layout, smooth=True)
    if draw_button(pr.Rectangle(x0 + (b_w + 8.0) * 2.0, bottom_btn_y, b_w, 28), tr("surrender"), font_size=12, danger=True):
        trigger_surrender(my_nation_id)


# ==============================================================================
# MAP INTERACTION (1x1..10x10 AREA CLAIMING & MULTI-TILE HEAVY MACHINERY)
# ==============================================================================
def handle_map_click(x: int, y: int):
    try:
        if not inb(x, y):
            return
        p = nations[my_nation_id]

        if selected_tool == TOOL_CLAIM:
            sz = max(1, min(10, claim_brush_size))
            cost = claim_brush_cost(my_nation_id, sz)
            if not (cheat_mode or active_creative_mode) and p.money < cost:
                note("Need $%.0f to claim %dx%d area!", cost, sz, sz)
                return

            claimed_any = 0
            borders_ok = False
            for dy in range(sz):
                for dx in range(sz):
                    nx, ny = x + dx, y + dy
                    if inb(nx, ny) and adj(nx, ny, my_nation_id):
                        borders_ok = True
                        break
            if not borders_ok:
                note("Claim area must touch your existing border!")
                return

            if huge_world_active and ram_world is not None and HAS_NUMPY:
                for dy in range(sz):
                    for dx in range(sz):
                        nx, ny = x + dx, y + dy
                        if inb(nx, ny) and int(ram_world.owner[ny, nx]) == 0:
                            ram_world.owner[ny, nx] = my_nation_id
                            ram_world.invalidate_chunk_for_tile(nx, ny)
                            claimed_any += 1
            else:
                for dy in range(sz):
                    for dx in range(sz):
                        nx, ny = x + dx, y + dy
                        if inb(nx, ny) and game_map[ny][nx].owner == 0:
                            game_map[ny][nx].owner = my_nation_id
                            claimed_any += 1

            if claimed_any == 0:
                note("No neutral land inside %dx%d selection.", sz, sz)
                return
            if not (cheat_mode or active_creative_mode):
                p.money -= cost
            invalidate_map_stats()
            atlas.minimap_dirty = True
            spawn_particles(x + sz * 0.5, y + sz * 0.5, p.col, 10)
            note("Claimed %d tiles (%dx%d brush) for $%.0f!", claimed_any, sz, sz, cost)

        elif selected_tool == TOOL_SEND_UNITS:
            send_units_to_tile(my_nation_id, x, y)
        elif selected_tool == TOOL_AIRSTRIKE:
            airstrike_tile(my_nation_id, x, y)
        elif selected_tool == TOOL_BOMBER:
            launch_bomber(my_nation_id, x, y)
        elif selected_tool == TOOL_LAUNCH_ICBM:
            launch_icbm(my_nation_id, x, y)
        elif selected_tool == TOOL_ORBITAL_CANNON:
            fire_orbital_cannon(my_nation_id, x, y)
        elif selected_tool == TOOL_STABILIZE:
            stabilize_plant(my_nation_id, x, y, auto=False)
        elif selected_tool in BI and selected_tool not in (B_NONE, B_CAPITOL):
            info = BI[selected_tool]
            cost, mats, steel, oil = get_building_cost(selected_tool, my_nation_id)
            if not (cheat_mode or active_creative_mode):
                if p.money < cost or p.mats < mats or p.steel < steel or p.oil < oil:
                    note("Missing for %s: %s", info.name, missing_text(b_type=selected_tool))
                    return
                for sym, req_amt in info.req_elements.items():
                    if p.elements.get(sym, 0) < req_amt:
                        note("Need %d %s (%s) to build %s!", req_amt, sym, SYMBOL_TO_INFO[sym][2], info.name)
                        return

            if not place_structure(my_nation_id, x, y, selected_tool):
                note("Needs %dx%d empty owned land!", info.footprint_w, info.footprint_h)
                return

            if not (cheat_mode or active_creative_mode):
                p.money -= cost
                p.mats -= mats
                p.steel -= steel
                p.oil -= oil
                for sym, req_amt in info.req_elements.items():
                    p.elements[sym] = max(0, p.elements.get(sym, 0) - req_amt)

            spawn_particles(x + info.footprint_w * 0.5, y + info.footprint_h * 0.5, pr.GREEN, 10)
            note("Built %s (%dx%d)!", info.name, info.footprint_w, info.footprint_h)
    except Exception as e:
        report_runtime_error("map_click", e)


# ==============================================================================
# SCREENS: MAIN MENU, CREATE NEW WORLD, EXPANDED SETTINGS (EN/DE + FONTS + MORE)
# ==============================================================================
def draw_main_menu(layout: Layout):
    global highest_unlocked_level
    cx = layout.win_w / 2.0
    box_w = min(760.0, layout.win_w - 80.0)
    left = cx - box_w / 2.0
    lang = settings.language

    draw_menu_backdrop(layout)

    # Rich decorative backdrop panel
    pr.draw_rectangle_rounded(pr.Rectangle(left - 20, 38, box_w + 40, layout.win_h - 80), 0.04, 8, TH("panel", 235))
    pr.draw_rectangle_rounded_lines_ex(pr.Rectangle(left - 20, 38, box_w + 40, layout.win_h - 80), 0.04, 8, 2.0, TH("card_edge"))

    draw_text_fit(FRONT_TITLES[settings.front_title_idx], left, 64, box_w, 36, TH("accent"), min_size=22)
    shine_x = left + ((anim_time * 170.0) % (box_w + 260.0)) - 130.0
    pr.draw_rectangle_gradient_h(int(shine_x), 60, 90, 40, fxc(255, 255, 255, 0), fxc(255, 255, 255, 60))
    pr.draw_rectangle_gradient_h(int(shine_x) + 90, 60, 1, 40, fxc(255, 255, 255, 60), fxc(255, 255, 255, 0))
    pr.draw_rectangle(int(left), 104, int(min(box_w, 240.0)), 3, TH("accent"))
    tex_label = TEXTURE_MODES[settings.texture_quality_idx][0]
    font_label = FONT_STYLES[settings.font_style_idx][1]
    lang_label = "DEUTSCH" if settings.language == "de" else "ENGLISH"
    draw_text_fit(
        f"118 Periodic Elements | Heavy Machinery & Army Bases | {lang_label} | Font: {font_label} | {tex_label}",
        left, 110, box_w, 15, TH("accent2"), min_size=12,
    )
    taglines = MENU_TAGLINES.get(lang, MENU_TAGLINES["en"])
    draw_text_fit(taglines[int(anim_time / 5.0) % len(taglines)], left, 130, box_w, 13, TH("text"), min_size=11)

    # Quick theme switcher (top-right corner)
    if draw_button(pr.Rectangle(layout.win_w - 270, 10, 250, 28), f"{tr('theme_btn')} {THEMES[settings.theme_idx]['name']} >", font_size=12):
        settings.theme_idx = (settings.theme_idx + 1) % len(THEMES)
        settings.save()

    bw = min(440.0, box_w)
    bh = 40.0
    bx = cx - bw / 2.0

    sel_y = 152
    if draw_button(pr.Rectangle(bx, sel_y, 50, 36), "-", font_size=18):
        highest_unlocked_level = max(1, highest_unlocked_level - 1)
    draw_text_fit(f"LEVEL {highest_unlocked_level} / 100", bx + 58, sel_y + 9, bw - 116, 16, TH("accent"), min_size=13)
    if draw_button(pr.Rectangle(bx + bw - 50, sel_y, 50, 36), "+", font_size=18):
        highest_unlocked_level = min(100, highest_unlocked_level + 1)

    if draw_button(pr.Rectangle(bx, 200, bw, bh), tr("create_new_world"), True, font_size=16):
        set_state(STATE_NEW_WORLD)
    if draw_button(pr.Rectangle(bx, 244, bw, bh), tr("start_campaign", lvl=highest_unlocked_level), font_size=15):
        setup_level(highest_unlocked_level, multiplayer=False, broadcast=False, carry_over=False)
        set_state(STATE_CAMPAIGN)
    if draw_button(pr.Rectangle(bx, 288, bw, bh), tr("continue_game"), disabled=not has_save_file(), font_size=15):
        if load_game():
            set_state(STATE_CAMPAIGN)
    if draw_button(pr.Rectangle(bx, 332, bw, bh), loc("SAVE / LOAD (200 SLOTS)", "SPEICHERN / LADEN (200 PLAETZE)"), font_size=15):
        open_save_gui("load")
    if draw_button(pr.Rectangle(bx, 376, bw, bh), tr("multiplayer"), font_size=15):
        set_state(STATE_MULTIPLAYER_LOBBY)
    if draw_button(pr.Rectangle(bx, 420, bw, bh), tr("settings"), font_size=15):
        set_state(STATE_SETTINGS)
    if draw_button(pr.Rectangle(bx, 464, bw, bh), loc("TUTORIAL", "TUTORIAL"), font_size=15):
        open_tutorial()
    if draw_button(pr.Rectangle(bx, 508, bw, bh), tr("quit_game"), font_size=15, danger=True):
        save_game(silent=True, reason="quit")
        pr.set_window_should_close(True)

    # How-to-play block + rotating tip + footer
    hy = 566
    pr.draw_line(int(left), hy - 10, int(left + box_w), hy - 10, TH("edge"))
    draw_text_fit(tr("how_to_play"), left, hy, box_w, 15, TH("accent"), min_size=12)
    help_lines = MENU_HELP.get(lang, MENU_HELP["en"])
    for i, line in enumerate(help_lines):
        draw_text_fit(line, left, hy + 22 + i * 19, box_w, 13, TH("text"), min_size=10)
    tips = TIPS.get(lang, TIPS["en"])
    draw_text_fit(f"{tr('tip')}: {tips[int(anim_time / 7.0) % len(tips)]}", left, hy + 30 + len(help_lines) * 19, box_w, 13, TH("accent2"), min_size=10)
    draw_text_fit(f"Nation Builder Supreme | {len(FRONT_TITLES)} menu titles | {len(THEMES)} GUI themes | Ctrl+F searches any tab in-game",
                  left - 10, layout.win_h - 22, box_w + 20, 12, TH("dim"), min_size=9)


def draw_new_world_screen(layout: Layout):
    cx = layout.win_w / 2.0
    box_w = min(840.0, layout.win_w - 80.0)
    left = cx - box_w / 2.0

    draw_menu_backdrop(layout)
    draw_text_fit(tr("select_world_mode"), left, 38, box_w, 32, TH("accent"), min_size=20)
    draw_text_fit(tr("world_sub"), left, 72, box_w, 12, TH("dim"), min_size=10)
    y = 92
    card_h = 92.0
    for mode in WORLD_MODES:
        rect = pr.Rectangle(left, y, box_w, card_h)
        is_big = mode["w"] >= 2000
        bg = TH("danger_bg") if is_big else TH("card")
        border = TH("accent") if mode["id"] == "challenge_10k" else (pr.ORANGE if is_big else TH("accent2"))
        pr.draw_rectangle_rounded(rect, 0.08, 6, bg)
        pr.draw_rectangle_rounded_lines_ex(rect, 0.08, 6, 1.8, border)

        m_name = mode["name_de"] if settings.language == "de" else mode["name_en"]
        m_desc = mode["desc_de"] if settings.language == "de" else mode["desc_en"]
        draw_text_fit(m_name, left + 16, y + 14, box_w - 200, 20, border, min_size=14)
        draw_text_fit(m_desc, left + 16, y + 46, box_w - 200, 15, TH("dim"), min_size=11)

        btn_lbl = tr("challenge") if mode["id"] == "challenge_10k" else tr("launch")
        if draw_button(pr.Rectangle(left + box_w - 172, y + 22, 154, 48), btn_lbl, True, font_size=15):
            start_custom_world(mode)
            return
        y += card_h + 12.0

    if draw_button(pr.Rectangle(cx - 140, y + 10, 280, 44), tr("back_to_menu"), font_size=15):
        set_state(STATE_MENU)


def draw_settings_screen(layout: Layout):
    cx = layout.win_w / 2.0
    box_w = min(980.0, layout.win_w - 60.0)
    left = cx - box_w / 2.0
    col_w = (box_w - 28.0) / 2.0
    c1_x = left
    c2_x = left + col_w + 28.0

    draw_menu_backdrop(layout)
    draw_text_fit(tr("settings"), cx - 100, 22, 220, 32, TH("accent"), min_size=22)
    draw_text_fit(tr("settings_sub"), cx - box_w / 2.0, 56, box_w, 12, TH("dim"), min_size=10)

    # LEFT COLUMN: Language, Font Style, FPS, Texture Quality, Play Forever, Grid
    y = 76
    draw_text_fit(tr("language"), c1_x, y + 6, col_w * 0.45, 16, TH("accent"), min_size=12)
    if draw_button(pr.Rectangle(c1_x + col_w * 0.46, y, col_w * 0.26, 32), "English", settings.language == "en", font_size=13):
        settings.language = "en"
    if draw_button(pr.Rectangle(c1_x + col_w * 0.74, y, col_w * 0.26, 32), "Deutsch", settings.language == "de", font_size=13):
        settings.language = "de"

    y += 44
    draw_text_fit(tr("font_style"), c1_x, y + 6, col_w * 0.45, 16, TH("accent2"), min_size=12)
    if draw_button(pr.Rectangle(c1_x + col_w * 0.46, y, 36, 32), "<", font_size=14):
        settings.font_style_idx = (settings.font_style_idx - 1) % len(FONT_STYLES)
    draw_text_fit(FONT_STYLES[settings.font_style_idx][1], c1_x + col_w * 0.46 + 42, y + 7, col_w * 0.54 - 84, 14, pr.WHITE, min_size=11)
    if draw_button(pr.Rectangle(c1_x + col_w - 36, y, 36, 32), ">", font_size=14):
        settings.font_style_idx = (settings.font_style_idx + 1) % len(FONT_STYLES)

    y += 44
    draw_text_fit(tr("fps_cap"), c1_x, y + 6, col_w * 0.45, 16, pr.WHITE, min_size=12)
    for idx, cap in enumerate((60, 120, 144)):
        if draw_button(pr.Rectangle(c1_x + col_w * 0.46 + idx * (col_w * 0.18), y, col_w * 0.17, 32), str(cap), settings.fps_cap == cap, font_size=13):
            settings.fps_cap = cap
            pr.set_target_fps(cap)

    y += 44
    draw_text_fit(tr("texture_mod"), c1_x, y + 6, col_w * 0.45, 16, TH("accent2"), min_size=12)
    for idx, t_short in enumerate(("High", "Mid", "Low", "Potato")):
        if draw_button(pr.Rectangle(c1_x + col_w * 0.46 + idx * (col_w * 0.135), y, col_w * 0.13, 32), t_short, settings.texture_quality_idx == idx, font_size=11):
            settings.texture_quality_idx = idx

    y += 44
    draw_text_fit(tr("play_forever"), c1_x, y + 6, col_w * 0.45, 16, TH("accent"), min_size=12)
    if draw_button(pr.Rectangle(c1_x + col_w * 0.46, y, col_w * 0.54, 32), "ON (ENDLESS)" if settings.play_forever else "OFF", settings.play_forever, font_size=13):
        settings.play_forever = not settings.play_forever

    y += 44
    draw_text_fit(tr("grid_overlay"), c1_x, y + 6, col_w * 0.45, 16, pr.WHITE, min_size=12)
    if draw_button(pr.Rectangle(c1_x + col_w * 0.46, y, col_w * 0.54, 32), "ON" if settings.grid_overlay else "OFF", settings.grid_overlay, font_size=13):
        settings.grid_overlay = not settings.grid_overlay

    y += 44
    draw_text_fit(tr("theme"), c1_x, y + 6, col_w * 0.45, 16, TH("accent"), min_size=12)
    if draw_button(pr.Rectangle(c1_x + col_w * 0.46, y, 36, 32), "<", font_size=14):
        settings.theme_idx = (settings.theme_idx - 1) % len(THEMES)
    pr.draw_rectangle(int(c1_x + col_w * 0.46 + 44), int(y + 9), 14, 14, TH("accent"))
    pr.draw_rectangle(int(c1_x + col_w * 0.46 + 62), int(y + 9), 14, 14, TH("accent2"))
    draw_text_fit(THEMES[settings.theme_idx]["name"], c1_x + col_w * 0.46 + 84, y + 7, col_w * 0.54 - 126, 13, TH("text"), min_size=10)
    if draw_button(pr.Rectangle(c1_x + col_w - 36, y, 36, 32), ">", font_size=14):
        settings.theme_idx = (settings.theme_idx + 1) % len(THEMES)

    y += 44
    draw_text_fit(f"{tr('menu_title')} ({settings.front_title_idx + 1}/{len(FRONT_TITLES)})", c1_x, y + 6, col_w * 0.45, 15, TH("accent2"), min_size=11)
    if draw_button(pr.Rectangle(c1_x + col_w * 0.46, y, 36, 32), "<", font_size=14):
        settings.front_title_idx = (settings.front_title_idx - 1) % len(FRONT_TITLES)
    draw_text_fit(FRONT_TITLES[settings.front_title_idx], c1_x + col_w * 0.46 + 42, y + 7, col_w * 0.54 - 84, 13, TH("text"), min_size=9)
    if draw_button(pr.Rectangle(c1_x + col_w - 36, y, 36, 32), ">", font_size=14):
        settings.front_title_idx = (settings.front_title_idx + 1) % len(FRONT_TITLES)

    # RIGHT COLUMN: Particles, Auto-Fix, Screen Shake, Lighting, Territory Transparency, Territory Color, Borders
    y2 = 76
    draw_text_fit(tr("particles"), c2_x, y2 + 6, col_w * 0.45, 16, pr.WHITE, min_size=12)
    if draw_button(pr.Rectangle(c2_x + col_w * 0.46, y2, col_w * 0.54, 32), "ON" if settings.particles else "OFF", settings.particles, font_size=13):
        settings.particles = not settings.particles

    y2 += 44
    draw_text_fit(tr("auto_fix"), c2_x, y2 + 6, col_w * 0.45, 16, pr.WHITE, min_size=12)
    if draw_button(pr.Rectangle(c2_x + col_w * 0.46, y2, col_w * 0.54, 32), "ON" if settings.auto_fix_meltdown else "OFF", settings.auto_fix_meltdown, font_size=13):
        settings.auto_fix_meltdown = not settings.auto_fix_meltdown

    y2 += 44
    draw_text_fit(tr("screen_shake"), c2_x, y2 + 6, col_w * 0.45, 16, pr.WHITE, min_size=12)
    if draw_button(pr.Rectangle(c2_x + col_w * 0.46, y2, col_w * 0.54, 32), "ON" if settings.screen_shake_enabled else "OFF", settings.screen_shake_enabled, font_size=13):
        settings.screen_shake_enabled = not settings.screen_shake_enabled

    y2 += 44
    draw_text_fit(tr("day_night"), c2_x, y2 + 6, col_w * 0.45, 16, pr.WHITE, min_size=12)
    if draw_button(pr.Rectangle(c2_x + col_w * 0.46, y2, col_w * 0.54, 32), "ON" if settings.atmospheric_lighting else "OFF", settings.atmospheric_lighting, font_size=13):
        settings.atmospheric_lighting = not settings.atmospheric_lighting

    y2 += 44
    transp_pct = int(round((1.0 - settings.tile_opacity) * 100))
    draw_text_fit(f"{tr('tile_transp')} ({transp_pct}%)", c2_x, y2 + 6, col_w * 0.45, 15, TH("accent2"), min_size=11)
    if draw_button(pr.Rectangle(c2_x + col_w * 0.46, y2, 36, 32), "-", font_size=15):
        settings.tile_opacity = max(0.10, round(settings.tile_opacity - 0.05, 2))
    draw_text_fit(f"{int(settings.tile_opacity * 100)}%", c2_x + col_w * 0.46 + 44, y2 + 7, col_w * 0.54 - 88, 14, pr.WHITE, min_size=11)
    if draw_button(pr.Rectangle(c2_x + col_w - 36, y2, 36, 32), "+", font_size=15):
        settings.tile_opacity = min(0.95, round(settings.tile_opacity + 0.05, 2))

    y2 += 44
    preset_name, preset_rgba = TERRITORY_COLOR_PRESETS[settings.tile_color_idx]
    draw_text_fit(tr("tile_color"), c2_x, y2 + 6, col_w * 0.45, 15, TH("accent2"), min_size=11)
    if draw_button(pr.Rectangle(c2_x + col_w * 0.46, y2, 36, 32), "<", font_size=14):
        settings.tile_color_idx = (settings.tile_color_idx - 1) % len(TERRITORY_COLOR_PRESETS)
        atlas.minimap_dirty = True
    swatch_col = _as_color(preset_rgba) if preset_rgba is not None else _as_color(nations[my_nation_id].col)
    draw_text_fit(preset_name, c2_x + col_w * 0.46 + 42, y2 + 7, col_w * 0.54 - 84, 13, swatch_col, min_size=11)
    if draw_button(pr.Rectangle(c2_x + col_w - 36, y2, 36, 32), ">", font_size=14):
        settings.tile_color_idx = (settings.tile_color_idx + 1) % len(TERRITORY_COLOR_PRESETS)
        atlas.minimap_dirty = True

    y2 += 44
    draw_text_fit(tr("border_lines"), c2_x, y2 + 6, col_w * 0.45, 15, TH("accent2"), min_size=11)
    if draw_button(pr.Rectangle(c2_x + col_w * 0.46, y2, col_w * 0.54, 32), "ON" if settings.territory_borders else "OFF", settings.territory_borders, font_size=13):
        settings.territory_borders = not settings.territory_borders

    btn_y = max(y, y2) + 58
    if draw_button(pr.Rectangle(cx - 140, btn_y, 280, 46), tr("save_return"), True, font_size=16):
        settings.save()
        set_state(STATE_MENU)
    th_desc = THEMES[settings.theme_idx]["desc_de" if settings.language == "de" else "desc"]
    draw_text_fit(f"{tr('theme')} {THEMES[settings.theme_idx]['name']} - {th_desc}", left, btn_y + 62, box_w, 12, TH("dim"), min_size=9)


def draw_multiplayer_lobby(layout: Layout):
    cx = layout.win_w / 2.0
    draw_text_fit("LAN / RADMIN MULTIPLAYER (PORT 9999)", cx - 260, 80, 520, 26, TH("accent"), min_size=18)
    if draw_button(pr.Rectangle(cx - 140, 240, 280, 44), tr("back_to_menu"), font_size=15):
        set_state(STATE_MENU)


# ==============================================================================
# SAVE / LOAD
# ==============================================================================
atexit.register(lambda: save_game(silent=True, reason="exit"))


# ==============================================================================
# SAVE SLOTS (200), AUTO-SAVE, SAVE/LOAD GUI, TUTORIAL WITH ANIMATED ARROWS
# ==============================================================================
SAVE_DIR = "saves"
NUM_SLOTS = 200
SLOT_COLS = 10
slot_cache: Dict[int, dict] = {}
slot_flash: Dict[int, float] = {}
save_gui_open = False
save_gui_mode = "save"
save_scroll = 0
save_confirm = -1
save_anim = 0.0
tut_open = False
tut_step = 0
tut_anim = 0.0
ui_locked = False
menu_anim_on = False
menu_anim_n = 0
menu_anim_t = 0.0


def loc(en: str, de: str) -> str:
    return de if getattr(settings, "language", "en") == "de" else en


def overlay_open() -> bool:
    return save_gui_open or tut_open


def _slot_path(i: int) -> str:
    return os.path.join(SAVE_DIR, "slot_%03d.json" % (i + 1))


def refresh_slot_cache():
    slot_cache.clear()
    for i in range(NUM_SLOTS):
        p = _slot_path(i)
        if os.path.exists(p):
            try:
                with open(p, "r", encoding="utf-8") as f:
                    slot_cache[i] = json.load(f)
            except Exception:
                pass


def _write_slot(i: int, entry: dict) -> bool:
    try:
        os.makedirs(SAVE_DIR, exist_ok=True)
        with open(_slot_path(i), "w", encoding="utf-8") as f:
            json.dump(entry, f)
        slot_cache[i] = entry
        return True
    except Exception:
        return False


def _delete_slot(i: int):
    try:
        if os.path.exists(_slot_path(i)):
            os.remove(_slot_path(i))
    except Exception:
        pass
    slot_cache.pop(i, None)


def can_save_now() -> bool:
    return current_state == STATE_CAMPAIGN and not (cheat_mode or is_multiplayer_match or huge_world_active)


def build_payload() -> dict:
    p = nations[my_nation_id]
    return {
        "campaign_level": campaign_level,
        "highest_unlocked_level": highest_unlocked_level,
        "money": p.money, "food": p.food, "mats": p.mats, "steel": p.steel,
        "oil": p.oil, "science": p.science, "antimatter": p.antimatter,
        "elements": p.elements,
    }


def apply_payload(data: dict) -> bool:
    try:
        setup_level(int(data.get("campaign_level", 1)), multiplayer=False, broadcast=False)
        p = nations[my_nation_id]
        for key in ("money", "food", "mats", "steel", "oil", "science", "antimatter"):
            setattr(p, key, float(data.get(key, getattr(p, key))))
        saved_el = data.get("elements", {})
        if isinstance(saved_el, dict):
            for k, v in saved_el.items():
                if k in p.elements:
                    p.elements[k] = int(v)
        return True
    except Exception:
        return False


def _entry(data, auto: bool) -> dict:
    return {
        "auto": bool(auto),
        "name": "Level %d" % campaign_level,
        "tiles": nations[my_nation_id].tiles,
        "time": _time.strftime("%d.%m. %H:%M"),
        "saved_at": _time.time(),
        "data": data,
    }


def save_to_slot(i: int) -> bool:
    if not can_save_now():
        return False
    prev = slot_cache.get(i) or {}
    ok = _write_slot(i, _entry(build_payload(), prev.get("auto", False)))
    if ok:
        slot_flash[i] = anim_time
        note("Saved to slot %d.", i + 1)
    return ok


def set_slot_auto(i: int, on: bool):
    prev = slot_cache.get(i)
    if (prev is None or not prev.get("data")) and on and can_save_now():
        if _write_slot(i, _entry(build_payload(), True)):
            slot_flash[i] = anim_time
            note("Auto-save ON for slot %d.", i + 1)
        return
    if prev is None and not on:
        return
    entry = dict(prev or {"data": None, "name": "", "time": "", "saved_at": 0.0, "tiles": 0})
    entry["auto"] = bool(on)
    _write_slot(i, entry)
    note("Auto-save %s for slot %d.", "ON" if on else "OFF", i + 1)


def autosave_all() -> int:
    if not can_save_now():
        return 0
    targets = [i for i, e in slot_cache.items() if e.get("auto")]
    if not targets:
        return 0
    payload = build_payload()
    return sum(1 for i in targets if _write_slot(i, _entry(payload, True)))


def latest_slot():
    best, bt = None, -1.0
    for i, e in slot_cache.items():
        if e.get("data") and float(e.get("saved_at", 0.0)) > bt:
            best, bt = i, float(e.get("saved_at", 0.0))
    return best


def load_slot(i: int) -> bool:
    e = slot_cache.get(i)
    if not e or not e.get("data"):
        return False
    return apply_payload(e["data"])


def save_game(silent: bool = False, reason: str = "manual") -> bool:
    if reason == "manual":
        open_save_gui("save")
        return True
    if not can_save_now():
        return False
    if autosave_all() == 0:
        try:
            with open(SAVE_FILE, "w", encoding="utf-8") as f:
                json.dump(build_payload(), f)
        except Exception:
            return False
    return True


def has_save_file() -> bool:
    return latest_slot() is not None or os.path.exists(SAVE_FILE)


def load_game() -> bool:
    i = latest_slot()
    if i is not None:
        return load_slot(i)
    if not os.path.exists(SAVE_FILE):
        return False
    try:
        with open(SAVE_FILE, "r", encoding="utf-8") as f:
            return apply_payload(json.load(f))
    except Exception:
        return False


def open_save_gui(mode: str):
    global save_gui_open, save_gui_mode, save_scroll, save_confirm, save_anim, is_panning, search_focus_tab
    if mode == "save" and not can_save_now():
        note(loc("Saving works only during a game.", "Speichern nur im laufenden Spiel moeglich."))
        return
    save_gui_open = True
    save_gui_mode = mode
    save_scroll = 0
    save_confirm = -1
    save_anim = 0.0
    is_panning = False
    search_focus_tab = -1


def close_save_gui():
    global save_gui_open
    save_gui_open = False


def draw_save_gui(layout: Layout):
    global save_anim, save_scroll, save_confirm
    save_anim = min(1.0, save_anim + ui_dt * 3.2)
    k = fx_ease_out(save_anim)
    W, H_ = layout.win_w, layout.win_h
    pr.draw_rectangle(0, 0, W, H_, fxc(0, 0, 0, int(165 * k)))
    pw = min(1120.0, W - 40.0)
    ph = H_ - 50.0
    px = (W - pw) / 2.0
    py = 25.0 + (1.0 - k) * 36.0
    prect = pr.Rectangle(px, py, pw, ph)
    pr.draw_rectangle_rounded(prect, 0.025, 8, TH("panel", int(248 * k)))
    pr.draw_rectangle_rounded_lines_ex(prect, 0.025, 8, 2.0, TH("accent", int(255 * k)))

    title = loc("SAVE GAME", "SPIEL SPEICHERN") if save_gui_mode == "save" else loc("LOAD GAME", "SPIEL LADEN")
    draw_text_fit(title, px + 22, py + 14, pw * 0.55, 26, TH("accent"), min_size=18)
    draw_text_fit(loc("Left click: save/load   |   AUTO badge: auto-save   |   Right click: delete",
                      "Linksklick: speichern/laden   |   AUTO: Autosave   |   Rechtsklick: loeschen"),
                  px + 22, py + 46, pw - 44, 12, TH("dim"), min_size=9)
    n_auto = sum(1 for e in slot_cache.values() if e.get("auto"))
    n_used = sum(1 for e in slot_cache.values() if e.get("data"))
    draw_text_fit(loc("%d / %d slots used  |  Auto-save on in %d slots (every 60 s)" % (n_used, NUM_SLOTS, n_auto),
                      "%d / %d Plaetze belegt  |  Autosave aktiv in %d Plaetzen (alle 60 s)" % (n_used, NUM_SLOTS, n_auto)),
                  px + 22, py + 64, pw * 0.7, 12, TH("accent2"), min_size=9)
    if draw_button(pr.Rectangle(px + pw - 48, py + 12, 30, 28), "X", font_size=13):
        close_save_gui()
        return

    grid_top = py + 92
    gap = 6
    cell_w = (pw - 52 - (SLOT_COLS - 1) * gap) / SLOT_COLS
    cell_h = 62.0
    rows_vis = max(1, int((ph - 130) // (cell_h + gap)))
    total_rows = NUM_SLOTS // SLOT_COLS
    max_scroll = max(0, total_rows - rows_vis)
    mouse = pr.get_mouse_position()
    panel_hot = pr.check_collision_point_rec(mouse, prect)
    wheel = float(pr.get_mouse_wheel_move())
    if panel_hot and wheel != 0.0:
        save_scroll -= int(math.copysign(1, wheel))
    save_scroll = max(0, min(max_scroll, save_scroll))
    lclick = pr.is_mouse_button_pressed(pr.MOUSE_BUTTON_LEFT)
    rclick = pr.is_mouse_button_pressed(pr.MOUSE_BUTTON_RIGHT)
    acted = False

    for r in range(rows_vis):
        row = save_scroll + r
        for c in range(SLOT_COLS):
            i = row * SLOT_COLS + c
            if i >= NUM_SLOTS:
                break
            appear = max(0.0, min(1.0, (save_anim - (r * 0.04 + c * 0.012)) / 0.32))
            if appear <= 0.0:
                continue
            ae = fx_ease_out(appear)
            x = px + 22 + c * (cell_w + gap)
            y = grid_top + r * (cell_h + gap) + (1.0 - ae) * 14.0
            rect = pr.Rectangle(x, y, cell_w, cell_h)
            entry = slot_cache.get(i) or {}
            has = bool(entry.get("data"))
            auto = bool(entry.get("auto"))
            hot = pr.check_collision_point_rec(mouse, rect)
            bdg = pr.Rectangle(x + cell_w - 36, y + 5, 31, 15)
            bhot = pr.check_collision_point_rec(mouse, bdg)

            base = TH("btn_hot", int(255 * ae)) if hot else (TH("card", int(255 * ae)) if has else TH("input", int(255 * ae)))
            pr.draw_rectangle_rounded(rect, 0.12, 4, base)
            edge = TH("danger") if save_confirm == i else (TH("accent") if has else TH("card_edge"))
            pr.draw_rectangle_rounded_lines_ex(rect, 0.12, 4, 1.5, edge)
            draw_text_fit("#%03d" % (i + 1), x + 6, y + 6, cell_w - 44, 11, TH("dim"), min_size=8)
            if has:
                draw_text_fit(str(entry.get("name", "Save")), x + 6, y + 24, cell_w - 12, 12, TH("text"), min_size=8)
                draw_text_fit(str(entry.get("time", "")), x + 6, y + 42, cell_w - 12, 10, TH("dim"), min_size=8)
            else:
                draw_text_fit(loc("empty", "leer"), x + 6, y + 26, cell_w - 12, 11, TH("dim"), min_size=8)

            pr.draw_rectangle_rounded(bdg, 0.3, 4, fxc(40, 170, 95, int(255 * ae)) if auto else (TH("btn_hot") if bhot else TH("btn")))
            draw_text_fit("AUTO", bdg.x + 3, bdg.y + 2, bdg.width - 6, 10, pr.WHITE if auto else TH("dim"), min_size=7)

            fl = slot_flash.get(i)
            if fl is not None:
                age = anim_time - fl
                if age < 0.7:
                    pr.draw_circle_lines(int(x + cell_w / 2), int(y + cell_h / 2), cell_w * 0.3 + age * cell_w * 1.2,
                                         fxc(255, 255, 255, int(200 * (1 - age / 0.7))))
                else:
                    slot_flash.pop(i, None)

            if acted or not hot or not (lclick or rclick):
                continue
            if bhot and lclick:
                set_slot_auto(i, not auto)
                acted = True
            elif rclick:
                if has or auto:
                    _delete_slot(i)
                    note("Slot %d cleared.", i + 1)
                acted = True
            elif lclick:
                if save_gui_mode == "load":
                    if has and load_slot(i):
                        close_save_gui()
                        set_state(STATE_CAMPAIGN)
                        return
                else:
                    if has and save_confirm != i:
                        save_confirm = i
                        note("Click again to overwrite slot %d.", i + 1)
                    else:
                        save_to_slot(i)
                        save_confirm = -1
                acted = True

    if max_scroll > 0:
        track_h = rows_vis * (cell_h + gap)
        th_h = max(20.0, track_h * rows_vis / total_rows)
        th_y = grid_top + (track_h - th_h) * (save_scroll / max_scroll)
        pr.draw_rectangle_rounded(pr.Rectangle(px + pw - 14, grid_top, 5, track_h), 0.5, 4, TH("input"))
        pr.draw_rectangle_rounded(pr.Rectangle(px + pw - 14, th_y, 5, th_h), 0.5, 4, TH("accent"))
    draw_text_fit(loc("Scroll with mouse wheel  |  Esc closes", "Mausrad scrollt  |  Esc schliesst"),
                  px + 22, py + ph - 26, pw - 44, 11, TH("dim"), min_size=8)

    if pr.is_key_pressed(pr.KEY_ESCAPE) or (lclick and save_anim > 0.3 and not panel_hot):
        close_save_gui()


# ------------------------------------------------------------------ tutorial
def tut_arrow(x1, y1, x2, y2, t, col=None):
    col = col or TH("warn")
    dx, dy = x2 - x1, y2 - y1
    L = math.hypot(dx, dy) or 1.0
    ux, uy = dx / L, dy / L
    bob = math.sin(t * 6.0) * 3.0
    tipx, tipy = x2 + ux * bob, y2 + uy * bob
    bx_, by_ = tipx - ux * 12.0, tipy - uy * 12.0
    pr.draw_line_ex(pr.Vector2(x1, y1), pr.Vector2(bx_, by_), 3.0, fxc(col.r, col.g, col.b, 200))
    f = (t * 0.8) % 1.0
    pr.draw_circle(int(x1 + (bx_ - x1) * f), int(y1 + (by_ - y1) * f), 3.5, col)
    nx, ny = -uy, ux
    _tri((tipx, tipy), (bx_ + nx * 7.0, by_ + ny * 7.0), (bx_ - nx * 7.0, by_ - ny * 7.0), col)


def tut_btn(x, y, w, h, label, hl=False):
    draw_button(pr.Rectangle(x, y, w, h), label, hl, font_size=11)


def _cell_grid(x0, y0, cols, rows, cs, fn):
    for yy in range(rows):
        for xx in range(cols):
            fn(xx, yy, x0 + xx * cs, y0 + yy * cs, cs - 1.0)


def scene_welcome(r, t):
    cols, rows = 16, 7
    cs = min((r.width * 0.6) / cols, (r.height - 20) / rows)
    gx, gy = r.x + 20, r.y + (r.height - cs * rows) / 2
    for yy in range(rows):
        for xx in range(cols):
            d = math.hypot(xx - cols * 0.5, yy - rows * 0.5)
            a = max(0.0, min(1.0, t * 1.1 - d * 0.09))
            c = fx_lerp3((24, 72, 146), (70, 150, 72), a)
            pr.draw_rectangle(int(gx + xx * cs), int(gy + yy * cs), int(cs) - 1, int(cs) - 1, fxc(c[0], c[1], c[2]))
    tx = r.x + r.width * 0.64
    draw_text_fit("NATION BUILDER", tx, r.y + 60, r.width * 0.34, 24, TH("accent"), min_size=14)
    draw_text_fit("SUPREME", tx, r.y + 92, r.width * 0.34, 20, TH("accent2"), min_size=12)
    pulse = 0.5 + 0.5 * math.sin(t * 3.0)
    draw_text_fit(loc("Press Next to start", "Weiter druecken zum Start"), tx, r.y + 140, r.width * 0.34, 13,
                  fxc(255, 255, 255, int(120 + 135 * pulse)), min_size=9)


def scene_claim(r, t):
    cols, rows = 12, 8
    cs = min((r.width * 0.56) / cols, (r.height - 20) / rows)
    gx, gy = r.x + 18, r.y + (r.height - cs * rows) / 2
    total = cols * rows
    k = int((t * 2.2) % (total + cols))
    for yy in range(rows):
        for xx in range(cols):
            idx = yy * cols + (xx if yy % 2 == 0 else cols - 1 - xx)
            owned = idx < k
            col = fxc(40, 150, 110, 200) if owned else fxc(24, 72, 146)
            pr.draw_rectangle(int(gx + xx * cs), int(gy + yy * cs), int(cs) - 1, int(cs) - 1, col)
    head = min(k, total - 1)
    hy_ = head // cols
    hx_ = head % cols if hy_ % 2 == 0 else cols - 1 - head % cols
    hcx, hcy = gx + hx_ * cs + cs / 2, gy + hy_ * cs + cs / 2
    pulse = 0.5 + 0.5 * math.sin(t * 8.0)
    pr.draw_rectangle_lines_ex(pr.Rectangle(hcx - cs * 1.5, hcy - cs * 1.5, cs * 3, cs * 3), 2.5, fxc(255, 230, 120, int(150 + 100 * pulse)))
    px = r.x + r.width * 0.66
    labels = ["Claim 1x1", "Claim 3x3", "Claim 5x5", "Build"]
    act = int(t / 1.5) % 3
    for i, lb in enumerate(labels):
        tut_btn(px, r.y + 30 + i * 44, r.width * 0.28, 34, lb, i == act)
    tut_arrow(px, r.y + 30 + act * 44 + 17, hcx + cs * 1.6, hcy, t)


def scene_build(r, t):
    labels = ["House ($40)", "Farm ($30)", "Mine ($90)", "Steel Mill ($120)"]
    hl = int(t / 1.4) % 4
    bx0, bw = r.x + 14, r.width * 0.34
    for i, lb in enumerate(labels):
        tut_btn(bx0, r.y + 24 + i * 40, bw, 30, lb, i == hl)
    gcols, grows = 10, 6
    cs = min((r.width * 0.54) / gcols, (r.height - 30) / grows)
    gx, gy = r.x + r.width * 0.42, r.y + (r.height - cs * grows) / 2
    for yy in range(grows):
        for xx in range(gcols):
            pr.draw_rectangle(int(gx + xx * cs), int(gy + yy * cs), int(cs) - 1, int(cs) - 1, fxc(56, 100, 52))
    tx_, ty_ = 6, 2
    cx_, cy_ = gx + tx_ * cs, gy + ty_ * cs
    if t > 1.6:
        s = max(0.05, fx_back(min(1.0, (t - 1.6) / 0.5)))
        ox, oy = cx_ + cs * (1 - s) / 2, cy_ + cs * (1 - s) / 2
        pr.draw_rectangle(int(ox + cs * 0.1 * s), int(oy + cs * 0.45 * s), int(cs * 0.8 * s), int(cs * 0.5 * s), fxc(220, 200, 170))
        _tri((ox + cs * 0.02 * s, oy + cs * 0.48 * s), (ox + cs * 0.5 * s, oy + cs * 0.1 * s), (ox + cs * 0.98 * s, oy + cs * 0.48 * s), fxc(170, 60, 50))
    tut_arrow(bx0 + bw + 6, r.y + 24 + hl * 40 + 15, cx_ + cs * 0.5, cy_ + cs * 0.5, t)


def scene_resources(r, t):
    names = [("Money", TH("accent")), ("Food", fxc(120, 220, 90)), ("Power", pr.SKYBLUE), ("Science", TH("accent2"))]
    caps = [loc("Taxes and sales bring money", "Steuern bringen Geld"),
            loc("Food above 0 = population grows", "Nahrung > 0 = Bevoelkerung waechst"),
            loc("Keep power above demand", "Strom ueber dem Bedarf halten"),
            loc("Labs make science for tech", "Labore erzeugen Forschung")]
    hl = int(t / 1.6) % 4
    x0, x1 = r.x + 130, r.x + r.width - 300
    for i, (nm, col) in enumerate(names):
        y = r.y + 40 + i * 58
        draw_text_fit(nm, r.x + 16, y + 2, 100, 15, TH("text"), min_size=10)
        pr.draw_rectangle_rounded(pr.Rectangle(x0, y, x1 - x0, 20), 0.5, 6, TH("input"))
        fill = 0.35 + 0.55 * (0.5 + 0.5 * math.sin(t * 1.4 + i * 1.3))
        pr.draw_rectangle_rounded(pr.Rectangle(x0, y, (x1 - x0) * fill, 20), 0.5, 6, col)
        if i == hl:
            pr.draw_rectangle_rounded_lines_ex(pr.Rectangle(x0 - 3, y - 3, x1 - x0 + 6, 26), 0.5, 6, 2.0, TH("warn"))
            tut_arrow(x1 + 90, y + 10, x1 + 8, y + 10, t)
        draw_text_fit(caps[i], x1 + 96, y + 3, r.width - (x1 - r.x) - 110, 12, TH("warn") if i == hl else TH("dim"), min_size=8)


def scene_chem(r, t):
    tabs = ["ECONOMY", "MILITARY", "CHEM", "ORDERS", "TECH", "POLICY"]
    tw = (r.width - 40) / 6 - 6
    for i, nm in enumerate(tabs):
        tut_btn(r.x + 16 + i * (tw + 6), r.y + 10, tw, 28, nm, i == 2)
    syms = ["H", "He", "Li", "C", "N", "O", "Na", "Fe", "U", "Au", "Si", "Cu", "Al", "Ni", "Zn", "Pb", "Ag", "Ti",
            "Cr", "Mn", "Co", "Ga", "Ge", "As", "Se", "Br", "Kr", "Rb", "Sr", "Y", "Zr", "Nb", "Mo", "Pd", "Sn", "Xe"]
    cw = (r.width - 40 - 8 * 4) / 9
    ch = 44.0
    gy = r.y + 90
    lit_k = int(t * 3.0)
    for k, sy in enumerate(syms):
        cx_ = r.x + 20 + (k % 9) * (cw + 4)
        cy_ = gy + (k // 9) * (ch + 4)
        lit = (k * 7 + lit_k) % 11 == 0
        pr.draw_rectangle_rounded(pr.Rectangle(cx_, cy_, cw, ch), 0.15, 4, fxc(36, 90, 70) if lit else TH("card"))
        pr.draw_rectangle_rounded_lines_ex(pr.Rectangle(cx_, cy_, cw, ch), 0.15, 4, 1.2, TH("accent") if lit else TH("card_edge"))
        draw_text_fit(sy, cx_ + 6, cy_ + 14, cw - 10, 16, TH("text"), min_size=9)
        if lit:
            age = ((t * 3.0) % 1.0)
            draw_text_fit("+1", cx_ + cw - 22, cy_ + 6 - age * 12, 22, 10, TH("warn"), min_size=7)
    tut_arrow(r.x + 16 + 2 * (tw + 6) + tw / 2, r.y + 40, r.x + 40, gy - 6, t)


def scene_military(r, t):
    cx, cy = r.x + 60, r.y + r.height - 50
    tx, ty = r.x + r.width - 110, r.y + 70
    for gx_ in range(0, int(r.width), 40):
        pr.draw_line(int(r.x + gx_), int(r.y), int(r.x + gx_), int(r.y + r.height), fxc(255, 255, 255, 10))
    pr.draw_circle(int(cx), int(cy), 9, TH("accent"))
    rot = t * 120.0
    for k in range(4):
        a0 = rot + k * 90.0
        pr.draw_ring(pr.Vector2(tx, ty), 16, 19, a0, a0 + 55.0, 12, fxc(255, 70, 60, 230))
    p = (t * 0.32) % 1.0
    flying = p < 0.75
    if flying:
        pp = p / 0.75
        for kk in range(16):
            q = max(0.0, pp - kk * 0.02)
            qx = fx_lerp(cx, tx, q)
            qy = fx_lerp(cy, ty, q) - math.sin(math.pi * q) * r.height * 0.45
            pr.draw_circle(int(qx), int(qy), 3.0 * (1 - kk / 16.0) + 0.5, fxc(255, 170, 60, int(200 * (1 - kk / 16.0))))
        hx_ = fx_lerp(cx, tx, pp)
        hy_ = fx_lerp(cy, ty, pp) - math.sin(math.pi * pp) * r.height * 0.45
        pr.draw_circle(int(hx_), int(hy_), 5.0, fxc(240, 240, 245))
        draw_text_fit(loc("2  Fire Nuke", "2  Atomschlag"), r.x + 14, r.y + 14, 220, 15, TH("warn"), min_size=10)
        tut_arrow(r.x + 150, r.y + 22, hx_ + 8, hy_ - 8, t)
    else:
        e = (p - 0.75) / 0.25
        pr.draw_circle(int(tx), int(ty), 60 * e + 4, fxc(255, 170, 60, int(200 * (1 - e))))
        pr.draw_ring(pr.Vector2(tx, ty), max(0.0, 70 * e - 6), 70 * e, 0, 360, 36, fxc(255, 240, 200, int(220 * (1 - e))))
        draw_text_fit(loc("1  Build ICBM first (Military tab)", "1  Zuerst ICBM bauen (Militaer-Tab)"), r.x + 14, r.y + 14, 420, 15, TH("warn"), min_size=10)
        tut_arrow(r.x + 300, r.y + 22, cx + 16, cy - 10, t)


def scene_policy(r, t):
    labels = ["Low Tax", "Normal", "High Tax", "Emergency"]
    act = int(t / 1.2) % 4
    bw = (r.width - 60) / 4 - 8
    for i, lb in enumerate(labels):
        tut_btn(r.x + 20 + i * (bw + 8), r.y + 40, bw, 36, lb, i == act)
    target = (act + 1) / 4.0
    pr.draw_rectangle_rounded(pr.Rectangle(r.x + 20, r.y + 170, r.width - 40, 26), 0.4, 6, TH("input"))
    pr.draw_rectangle_rounded(pr.Rectangle(r.x + 20, r.y + 170, (r.width - 40) * target, 26), 0.4, 6,
                              TH("accent") if act >= 2 else TH("accent2"))
    draw_text_fit(loc("Money income", "Geldeinnahmen") + " (+%d%%)" % int(target * 100), r.x + 26, r.y + 176, r.width - 60, 14, pr.WHITE, min_size=10)
    tut_arrow(r.x + 20 + act * (bw + 8) + bw / 2, r.y + 80, r.x + 20 + act * (bw + 8) + bw / 2, r.y + 166, t)


def scene_save(r, t):
    tut_btn(r.x + 14, r.y + 14, 170, 30, loc("SAVE GAME", "SPIEL SPEICHERN"), True)
    sw, sh = 88.0, 52.0
    for k in range(20):
        c, rr = k % 5, k // 5
        x = r.x + 14 + c * (sw + 8)
        y = r.y + 60 + rr * (sh + 8)
        auto = k == 6 and t > 1.4
        pr.draw_rectangle_rounded(pr.Rectangle(x, y, sw, sh), 0.12, 4, TH("card"))
        pr.draw_rectangle_rounded_lines_ex(pr.Rectangle(x, y, sw, sh), 0.12, 4, 1.2, TH("accent") if k in (2, 6) else TH("card_edge"))
        draw_text_fit("#%03d" % (k + 1), x + 5, y + 5, sw - 40, 10, TH("dim"), min_size=8)
        if k == 2:
            draw_text_fit("Level 3", x + 5, y + 28, sw - 10, 11, TH("text"), min_size=8)
        if k == 6:
            draw_text_fit("Level 5", x + 5, y + 28, sw - 10, 11, TH("text"), min_size=8)
        bcol = fxc(40, 170, 95) if auto else TH("btn")
        pr.draw_rectangle_rounded(pr.Rectangle(x + sw - 34, y + 5, 29, 14), 0.3, 4, bcol)
        draw_text_fit("AUTO", x + sw - 31, y + 7, 25, 9, pr.WHITE if auto else TH("dim"), min_size=6)
    ax = r.x + 14 + 1 * (sw + 8) + sw - 34 + 14
    tut_arrow(r.x + 14 + 4 * (sw + 8) + sw - 6, r.y + 60 + 1 * (sh + 8) + 8, r.x + 14 + 1 * (sw + 8) + sw - 34 + 30, r.y + 60 + 1 * (sh + 8) + 12, t)
    fill = (t % 6.0) / 6.0
    tx0 = r.x + r.width * 0.62
    draw_text_fit(loc("Auto-save every 60 s", "Autosave alle 60 s"), tx0, r.y + 70, r.width * 0.36, 14, TH("accent"), min_size=10)
    pr.draw_rectangle_rounded(pr.Rectangle(tx0, r.y + 96, r.width * 0.34, 14), 0.5, 6, TH("input"))
    pr.draw_rectangle_rounded(pr.Rectangle(tx0, r.y + 96, r.width * 0.34 * fill, 14), 0.5, 6, fxc(40, 170, 95))
    draw_text_fit(loc("Slots with AUTO save again each cycle", "Plaetze mit AUTO speichern jeden Zyklus"), tx0, r.y + 124, r.width * 0.36, 12, TH("dim"), min_size=8)


def scene_controls(r, t):
    keys = [("1-6", "tabs"), ("Space", "pause"), ("H", "home"), ("Ctrl+F", "search")]
    for i, (kc, what) in enumerate(keys):
        x = r.x + 20 + i * 150
        y = r.y + 40
        down = 3 if int(t * 2.0) % 4 == i else 0
        pr.draw_rectangle_rounded(pr.Rectangle(x, y + 4, 120, 44), 0.2, 4, fxc(30, 36, 48))
        pr.draw_rectangle_rounded(pr.Rectangle(x, y + down, 120, 44), 0.2, 4, TH("btn_hot") if down else TH("btn"))
        draw_text_fit(kc, x + 8, y + down + 13, 104, 16, TH("text"), min_size=9)
        draw_text_fit(what, x + 8, y + 62, 104, 12, TH("dim"), min_size=8)
    mx = r.x + r.width * 0.2
    my = r.y + 170
    pr.draw_rectangle_rounded(pr.Rectangle(mx, my, 60, 90), 0.4, 6, TH("card"))
    left_hot = int(t * 1.5) % 2 == 0
    pr.draw_rectangle_rounded(pr.Rectangle(mx + 4, my + 4, 25, 36), 0.3, 4, TH("accent") if left_hot else TH("btn"))
    pr.draw_rectangle_rounded(pr.Rectangle(mx + 31, my + 4, 25, 36), 0.3, 4, TH("btn"))
    draw_text_fit(loc("Left click: build / claim / order", "Linksklick: bauen / beanspruchen / befehlen"), mx + 74, my + 12, r.width * 0.6, 13, TH("text"), min_size=9)
    ang = t * 2.0
    rcx, rcy = mx + 30, my + 110
    for k in range(3):
        a = ang + k * 2.1
        pr.draw_circle(int(rcx + math.cos(a) * 26), int(rcy + math.sin(a) * 10), 3.0, TH("accent2"))
    draw_text_fit(loc("Right-drag: pan the map", "Rechts ziehen: Karte verschieben"), mx + 74, rcy - 6, r.width * 0.6, 13, TH("text"), min_size=9)
    wy = my + 150
    off = math.sin(t * 4.0) * 6
    tut_arrow(mx + 30, wy + off, mx + 30, wy + 34 + off, t * 0.8)
    draw_text_fit(loc("Mouse wheel: zoom in and out (smooth)", "Mausrad: zoomen (weich)"), mx + 74, wy + 10, r.width * 0.6, 13, TH("text"), min_size=9)


def scene_finale(r, t):
    pal = [(255, 200, 90), (120, 220, 255), (150, 255, 160), (255, 120, 140), (210, 160, 255)]
    for i in range(70):
        x = r.x + (i * 73.0) % r.width
        y = r.y + ((i * 41.0 + t * 90.0 * (1 + i % 3)) % r.height)
        c = pal[i % len(pal)]
        pr.draw_circle(int(x), int(y), 2.5 + (i % 3), fxc(c[0], c[1], c[2], 220))
    pulse = 1.0 + 0.06 * math.sin(t * 4.0)
    draw_text_fit(loc("GOOD LUCK, COMMANDER", "VIEL ERFOLG, KOMMANDANT"), r.x + 20, r.y + r.height / 2 - 20 * pulse,
                  r.width - 40, 26 * pulse, TH("accent"), min_size=14)


TUT_STEPS = [
    (("Welcome to Nation Builder", "Willkommen bei Nation Builder"),
     ("Grow a nation from one capital. This short guide shows the basics with animations.",
      "Baue eine Nation aus einer Hauptstadt. Diese kurze Anleitung zeigt die Grundlagen mit Animationen.")),
    (("1. Claim land", "1. Land beanspruchen"),
     ("Pick a claim size in the Orders tab, then click or drag on tiles next to your border.",
      "Waehle im Befehle-Tab eine Groesse und klicke oder ziehe auf Felder neben deiner Grenze.")),
    (("2. Build your economy", "2. Wirtschaft aufbauen"),
     ("Open Economy, pick a building and click your own land. Houses raise population, farms feed people.",
      "Oeffne Wirtschaft, waehle ein Gebaeude und klicke auf dein Land. Haeuser bringen Bevoelkerung, Farmen Nahrung.")),
    (("3. Watch your resources", "3. Ressourcen beobachten"),
     ("Money, food, power and science are in the side panel. Keep food and power above zero.",
      "Geld, Nahrung, Strom und Forschung stehen im Seitenpanel. Nahrung und Strom nicht auf null lassen.")),
    (("4. Craft with elements", "4. Mit Elementen herstellen"),
     ("Open the CHEM tab. Mines give elements, reactors turn them into power and materials.",
      "Oeffne den CHEMIE-Tab. Minen liefern Elemente, Reaktoren machen daraus Strom und Material.")),
    (("5. Military and nukes", "5. Militaer und Atomwaffen"),
     ("Build an ICBM first, then Fire Nuke in the Orders tab. Enemies with the ABM Shield can shoot missiles down.",
      "Baue zuerst eine ICBM, dann Atomschlag im Befehle-Tab. Gegner mit ABM-Schild koennen Raketen abfangen.")),
    (("6. Tax and policy", "6. Steuern und Politik"),
     ("Set taxes in POLICY. Higher taxes bring money. You can change the GUI theme there too.",
      "Steuern stellst du unter POLITIK ein. Hoehere Steuern bringen Geld. Das GUI-Design aenderst du dort auch.")),
    (("7. Save and auto-save", "7. Speichern und Autosave"),
     ("Press SAVE GAME in the side panel to open 200 slots. Turn on AUTO on a slot to save it every 60 seconds.",
      "Im Seitenpanel SPIEL SPEICHERN druecken: 200 Plaetze. Mit AUTO speichert ein Platz alle 60 Sekunden.")),
    (("8. Controls", "8. Steuerung"),
     ("Keys 1-6 switch tabs, Space pauses, H centers on your capital. Right-drag pans, wheel zooms, Ctrl+F searches.",
      "Tasten 1-6 wechseln Tabs, Leertaste pausiert, H zentriert. Rechts ziehen verschiebt, Mausrad zoomt, Strg+F sucht.")),
    (("Ready to rule", "Bereit zu herrschen"),
     ("Start a new world or a campaign level from the main menu. Good luck, commander!",
      "Starte eine neue Welt oder eine Kampagne im Hauptmenue. Viel Erfolg, Kommandant!")),
]
TUT_SCENES = [scene_welcome, scene_claim, scene_build, scene_resources, scene_chem,
              scene_military, scene_policy, scene_save, scene_controls, scene_finale]


def tut_wrap(text: str, width: int = 95) -> List[str]:
    lines, cur = [], ""
    for w in text.split():
        if len(cur) + len(w) + 1 > width:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        lines.append(cur)
    return lines


def open_tutorial():
    global tut_open, tut_step, tut_anim, is_panning
    tut_open = True
    tut_step = 0
    tut_anim = 0.0
    is_panning = False


def draw_tutorial(layout: Layout):
    global tut_open, tut_step, tut_anim
    n = len(TUT_STEPS)
    if pr.is_key_pressed(pr.KEY_ESCAPE):
        tut_open = False
        return
    if pr.is_key_pressed(pr.KEY_RIGHT) or pr.is_key_pressed(pr.KEY_ENTER):
        if tut_step >= n - 1:
            tut_open = False
            return
        tut_step += 1
        tut_anim = 0.0
    if pr.is_key_pressed(pr.KEY_LEFT) and tut_step > 0:
        tut_step -= 1
        tut_anim = 0.0
    tut_anim += ui_dt
    k = fx_ease_out(min(1.0, tut_anim * 3.0))
    W, H_ = layout.win_w, layout.win_h
    pr.draw_rectangle(0, 0, W, H_, fxc(0, 0, 0, int(160 * k)))
    pw = min(1000.0, W - 40.0)
    ph = min(660.0, H_ - 40.0)
    px = (W - pw) / 2.0
    py = (H_ - ph) / 2.0
    pr.draw_rectangle_rounded(pr.Rectangle(px, py, pw, ph), 0.03, 8, TH("panel", int(250 * k)))
    pr.draw_rectangle_rounded_lines_ex(pr.Rectangle(px, py, pw, ph), 0.03, 8, 2.0, TH("accent", int(255 * k)))

    title, text = TUT_STEPS[tut_step]
    draw_text_fit("%d / %d" % (tut_step + 1, n), px + 24, py + 16, 120, 12, TH("dim"), min_size=9)
    draw_text_fit(loc(title[0], title[1]), px + 24, py + 34, pw - 110, 24, TH("accent"), min_size=16)
    sr = pr.Rectangle(px + 24, py + 74, pw - 48, 300)
    pr.draw_rectangle_rounded(sr, 0.04, 6, TH("input"))
    pr.begin_scissor_mode(int(sr.x), int(sr.y), int(sr.width), int(sr.height))
    TUT_SCENES[tut_step](sr, tut_anim)
    pr.end_scissor_mode()
    for li, line in enumerate(tut_wrap(loc(text[0], text[1]))):
        draw_text_fit(line, px + 24, py + 390 + li * 22, pw - 48, 15, TH("text"), min_size=10)

    if draw_button(pr.Rectangle(px + pw - 48, py + 14, 30, 28), "X", font_size=13):
        tut_open = False
        return
    if draw_button(pr.Rectangle(px + 24, py + ph - 52, 120, 36), loc("< Back", "< Zurueck"), disabled=tut_step == 0):
        tut_step -= 1
        tut_anim = 0.0
    dot_w = n * 16
    mouse = pr.get_mouse_position()
    for i in range(n):
        cx_ = px + pw / 2.0 - dot_w / 2.0 + i * 16 + 8
        cy_ = py + ph - 34
        pr.draw_circle(int(cx_), int(cy_), 5 if i != tut_step else 6, TH("accent") if i == tut_step else TH("card_edge"))
        if pr.is_mouse_button_pressed(pr.MOUSE_BUTTON_LEFT) and pr.check_collision_point_rec(mouse, pr.Rectangle(cx_ - 8, cy_ - 8, 16, 16)):
            tut_step = i
            tut_anim = 0.0
    last = tut_step == n - 1
    if draw_button(pr.Rectangle(px + pw - 144, py + ph - 52, 120, 36), loc("Finish", "Fertig") if last else loc("Next >", "Weiter >"), True):
        if last:
            tut_open = False
            return
        tut_step += 1
        tut_anim = 0.0


# ==============================================================================
# MISSING RESOURCES, RESOURCE CHIPS, WATCHDOG & CRASH LOG
# ==============================================================================
RES_RED = (235, 75, 75)
RES_ORANGE = (255, 178, 64)
RES_GREEN = (96, 224, 130)
ORDER_NEEDS = {
    TOOL_AIRSTRIKE: [("oil", "Oil", 25)],
    TOOL_BOMBER: [("oil", "Oil", 40)],
    TOOL_ORBITAL_CANNON: [("antimatter", "Antimatter", 3)],
}


def missing_text(b_type=None, tool=None) -> str:
    """Human-readable list of what is still missing, e.g. '$ +40, Oil +10'. Empty when nothing is missing."""
    if cheat_mode or active_creative_mode:
        return ""
    p = nations[my_nation_id]
    parts = []

    def short(label, need, have):
        if have < need:
            parts.append("%s +%.0f" % (label, need - have))

    if b_type is not None and b_type in BI:
        cost, mats, steel, oil = get_building_cost(b_type, my_nation_id)
        short("$", cost, p.money)
        short("Mats", mats, p.mats)
        short("Steel", steel, p.steel)
        short("Oil", oil, p.oil)
        for sym, req in BI[b_type].req_elements.items():
            have = p.elements.get(sym, 0)
            if have < req:
                parts.append("%s x%d" % (sym, req - have))
    if tool is not None:
        for attr, label, amt in ORDER_NEEDS.get(tool, []):
            short(label, amt, getattr(p, attr))
    return ", ".join(parts)


def res_level_color(value: float, low: float):
    if value <= 0 or value < low * 0.35:
        return RES_RED
    if value < low:
        return RES_ORANGE
    return RES_GREEN


def draw_res_chips(x0: float, y: float, inner_w: float, items):
    """items: (label, value_text, value, low_threshold, color_override_or_None)"""
    cols, gap = 4, 4
    cw = (inner_w - (cols - 1) * gap) / cols
    for idx, (label, text, value, low, override) in enumerate(items):
        rr, cc = idx // cols, idx % cols
        rect = pr.Rectangle(x0 + cc * (cw + gap), y + rr * 25, cw, 22)
        st = override or res_level_color(value, low)
        pr.draw_rectangle_rounded(rect, 0.3, 4, fxc(20, 26, 36, 235))
        pr.draw_rectangle_rounded_lines_ex(rect, 0.3, 4, 1.0, fxc(st[0], st[1], st[2], 150))
        pr.draw_rectangle(int(rect.x + 1), int(rect.y + 4), 3, 14, fxc(st[0], st[1], st[2]))
        if st == RES_RED:
            pulse = 0.5 + 0.5 * math.sin(anim_time * 6.0)
            pr.draw_rectangle_rounded(rect, 0.3, 4, fxc(255, 40, 40, int(30 * pulse)))
        draw_text_fit("%s %s" % (label, text), rect.x + 7, rect.y + 5, cw - 10, 11,
                      fxc(st[0], st[1], st[2]) if st != RES_GREEN else TH("text"), min_size=8)


def draw_hud_resources(p, x0: float, y: float, inner_w: float):
    power_col = RES_GREEN if p.power >= p.demand else (RES_ORANGE if p.power >= 0.6 * p.demand else RES_RED)
    items = [
        ("$", "%.0f" % p.money, p.money, 120, None),
        ("Food", "%.0f" % p.food, p.food, 80, None),
        ("Mats", "%.0f" % p.mats, p.mats, 60, None),
        ("Steel", "%.0f" % p.steel, p.steel, 40, None),
        ("Pwr", "%.0f/%.0f" % (p.power, p.demand), p.power, 1, power_col),
        ("Oil", "%.0f" % p.oil, p.oil, 40, None),
        ("Sci", "%.0f" % p.science, p.science, 40, None),
        ("AM", "%.1f" % p.antimatter, p.antimatter, 2, None),
    ]
    draw_res_chips(x0, y, inner_w, items)


# ------------------------------------------------------------------ watchdog
WD = {"last": 0.0, "grace": 0.0}
WD_STALL_SECONDS = 1.0      # no frame for longer than this = FPS below 1
CRASH_LOG = "crash_log.txt"


def wd_heartbeat():
    WD["last"] = _time.monotonic()


def wd_grace(seconds: float):
    WD["grace"] = _time.monotonic() + seconds


def _write_crash_log(reason: str, stack_text: str = ""):
    try:
        with open(CRASH_LOG, "a", encoding="utf-8") as f:
            f.write("\n==== %s ====\n%s\nstate=%s level=%s\n%s\n" % (
                _time.strftime("%Y-%m-%d %H:%M:%S"), reason, current_state, campaign_level, stack_text))
    except Exception:
        pass


def _watchdog_thread():
    while True:
        _time.sleep(0.25)
        now = _time.monotonic()
        if WD["last"] == 0.0 or now < WD["grace"]:
            continue
        gap = now - WD["last"]
        if gap <= WD_STALL_SECONDS:
            continue
        main_stack = ""
        fr = sys._current_frames().get(threading.main_thread().ident)
        if fr is not None:
            main_stack = "".join(traceback.format_stack(fr))
        _write_crash_log("FPS fell below 1 (no frame for %.1f s). Game closed by watchdog." % gap, main_stack)
        try:
            if can_save_now():
                autosave_all()
        except Exception:
            pass
        print("Nation Builder: FPS below 1 - closed to protect your session. See crash_log.txt", file=sys.stderr)
        os._exit(1)


# ==============================================================================
# STATS HISTORY, STATS & INTEL TABS
# ==============================================================================
HIST = {"money": [], "pop": [], "tiles": [], "sci": []}
HIST_T = {"t": 0.0}
HIST_MAX = 300


def sample_hist():
    p = nations[my_nation_id]
    for key, val in (("money", p.money), ("pop", p.pop), ("tiles", p.tiles), ("sci", p.science)):
        HIST[key].append(float(val))
        if len(HIST[key]) > HIST_MAX:
            del HIST[key][0]


def draw_stats_tab(x0: float, y: float, inner_w: float):
    series = [
        ("money", loc("Money", "Geld"), TH("accent")),
        ("pop", loc("Population", "Bevoelkerung"), fxc(120, 220, 90)),
        ("tiles", loc("Territory", "Gebiet"), TH("accent2")),
        ("sci", loc("Science", "Forschung"), fxc(120, 200, 255)),
    ]
    gw = (inner_w - 6) / 2.0
    gh = 94.0
    for idx, (key, label, col) in enumerate(series):
        gx = x0 + (idx % 2) * (gw + 6)
        gy = y + (idx // 2) * (gh + 6)
        pr.draw_rectangle_rounded(pr.Rectangle(gx, gy, gw, gh), 0.08, 4, TH("input"))
        data = HIST[key]
        draw_text_fit(label, gx + 6, gy + 4, gw * 0.5, 11, TH("dim"), min_size=8)
        draw_text_fit("%.0f" % (data[-1] if data else 0.0), gx + gw * 0.5, gy + 4, gw * 0.5 - 6, 11, col, min_size=8)
        if len(data) >= 2:
            vmax = max(1.0, max(data))
            n = len(data)
            plot_w = gw - 12
            plot_h = gh - 26
            prev = None
            for i, v in enumerate(data):
                px_ = gx + 6 + plot_w * i / (n - 1)
                py_ = gy + gh - 6 - plot_h * (v / vmax)
                if prev is not None:
                    pr.draw_line_ex(pr.Vector2(prev[0], prev[1]), pr.Vector2(px_, py_), 2.0, col)
                prev = (px_, py_)
            pr.draw_circle(int(prev[0]), int(prev[1]), 3.0 + math.sin(anim_time * 6.0), col)
        else:
            draw_text_fit(loc("collecting data...", "sammle Daten..."), gx + 6, gy + gh / 2 - 6, gw - 12, 11, TH("dim"), min_size=8)


def draw_intel_tab(x0: float, y: float, inner_w: float):
    total = max(1, sum(max(0, nations[i].tiles) for i in range(1, min(5, len(nations)))))
    for i in range(1, min(5, len(nations))):
        n = nations[i]
        ry = y + (i - 1) * 48
        pr.draw_rectangle_rounded(pr.Rectangle(x0, ry, inner_w, 44), 0.12, 4, TH("card") if n.alive else TH("input"))
        name = ("> " if i == my_nation_id else "") + n.name + ("" if n.alive else " (" + loc("defeated", "besiegt") + ")")
        draw_text_fit(name, x0 + 8, ry + 3, inner_w - 16, 13, fxc(n.col.r, n.col.g, n.col.b) if n.alive else TH("dim"), min_size=9)
        draw_text_fit("%d tiles | Inf %d | Tanks %d | Nukes %d | $%.0f" % (n.tiles, n.infantry, n.tanks, n.icbms, n.money),
                      x0 + 8, ry + 18, inner_w - 16, 11, TH("text"), min_size=8)
        share = max(0.0, n.tiles / total)
        pr.draw_rectangle_rounded(pr.Rectangle(x0 + 8, ry + 34, inner_w - 16, 6), 0.5, 4, TH("input"))
        pr.draw_rectangle_rounded(pr.Rectangle(x0 + 8, ry + 34, (inner_w - 16) * share, 6), 0.5, 4, fxc(n.col.r, n.col.g, n.col.b))


# ==============================================================================
# MAIN LOOP
# ==============================================================================
def main():
    global current_tab, paused, tick_acc, speed_idx, anim_time, cam_x, cam_y, tile_zoom
    global is_panning, pan_last_mouse, minimap_refresh_elapsed, cheat_mode, autosave_timer, level_elapsed_time, screen_shake
    global search_focus_tab, ui_dt, zoom_target, zoom_last, zoom_anchor, cam_goal, menu_anim_t, ui_locked, menu_anim_on, menu_anim_n

    pr.set_config_flags(pr.FLAG_WINDOW_RESIZABLE | pr.FLAG_MSAA_4X_HINT)
    pr.init_window(DEFAULT_WIN_W, DEFAULT_WIN_H, "Nation Builder Supreme - Periodic & Heavy Industry Edition")
    pr.set_window_min_size(MIN_WIN_W, MIN_WIN_H)
    pr.set_target_fps(max(60, settings.fps_cap))
    atlas.build()
    refresh_slot_cache()
    wd_heartbeat()
    threading.Thread(target=_watchdog_thread, daemon=True).start()

    try:
        while not pr.window_should_close():
            wd_heartbeat()
            dt = min(0.05, float(pr.get_frame_time()))
            anim_time += dt
            ui_dt = dt
            if current_state == STATE_MENU:
                menu_anim_t += dt
            minimap_refresh_elapsed += dt
            layout = compute_layout()

            if screen_shake > 0.0:
                screen_shake = max(0.0, screen_shake - dt * 1.5)
            if current_state == STATE_CAMPAIGN and not paused:
                autosave_timer += dt
                HIST_T['t'] += dt
                if HIST_T['t'] >= 1.0:
                    HIST_T['t'] = 0.0
                    sample_hist()
                if autosave_timer >= AUTOSAVE_INTERVAL:
                    autosave_timer = 0.0
                    autosave_all()

            ctrl_down = pr.is_key_down(pr.KEY_LEFT_CONTROL) or pr.is_key_down(pr.KEY_RIGHT_CONTROL)
            if ctrl_down and pr.is_key_pressed(pr.KEY_M):
                cheat_mode = not cheat_mode
                note("CHEAT MODE ON" if cheat_mode else "CHEAT MODE OFF")
            refill_creative_or_cheat()

            # Search bar focus: Ctrl+F focuses it; typing blocks the game hotkeys (and ESC-quit) meanwhile
            if current_state != STATE_CAMPAIGN:
                search_focus_tab = -1
            elif ctrl_down and pr.is_key_pressed(pr.KEY_F):
                search_focus_tab = current_tab
            typing_in_search = (search_focus_tab >= 0) or overlay_open()
            pr.set_exit_key(pr.KEY_NULL if typing_in_search else pr.KEY_ESCAPE)
            if not typing_in_search:
                while pr.get_char_pressed() != 0:
                    pass

            if current_state == STATE_CAMPAIGN:
                if not paused:
                    level_elapsed_time += dt
                    update_craft_jobs(dt)

                for key_code, tab_idx in (
                    (pr.KEY_ONE, 0), (pr.KEY_TWO, 1), (pr.KEY_THREE, 2),
                    (pr.KEY_FOUR, 3), (pr.KEY_FIVE, 4), (pr.KEY_SIX, 5),
                    (pr.KEY_SEVEN, 6), (pr.KEY_EIGHT, 7),
                ):
                    if (not typing_in_search) and pr.is_key_pressed(key_code):
                        current_tab = tab_idx

                if typing_in_search:
                    pass
                elif pr.is_key_pressed(pr.KEY_SPACE):
                    paused = not paused
                elif pr.is_key_pressed(pr.KEY_H):
                    p = nations[my_nation_id]
                    center_camera_on(p.capitol_x + 0.5, p.capitol_y + 0.5, layout, smooth=True)

                mouse = pr.get_mouse_position()
                if pr.is_mouse_button_pressed(pr.MOUSE_BUTTON_RIGHT) and mouse.x < layout.map_area_w and not overlay_open():
                    is_panning = True
                    cam_goal = None
                    pan_last_mouse = pr.Vector2(mouse.x, mouse.y)
                if pr.is_mouse_button_released(pr.MOUSE_BUTTON_RIGHT):
                    is_panning = False
                if is_panning and pr.is_mouse_button_down(pr.MOUSE_BUTTON_RIGHT):
                    cam_x -= (mouse.x - pan_last_mouse.x) / tile_zoom
                    cam_y -= (mouse.y - pan_last_mouse.y) / tile_zoom
                    pan_last_mouse = pr.Vector2(mouse.x, mouse.y)

                wheel = float(pr.get_mouse_wheel_move())
                if wheel != 0.0 and mouse.x < layout.map_area_w and not overlay_open():
                    if abs(tile_zoom - zoom_last) > 1e-6:
                        zoom_target = tile_zoom
                    zoom_anchor = (cam_x + mouse.x / tile_zoom, cam_y + mouse.y / tile_zoom, mouse.x, mouse.y)
                    zoom_target = max(4.0, min(56.0, zoom_target * (1.14 if wheel > 0 else 0.88)))

                if abs(tile_zoom - zoom_last) > 1e-6:
                    zoom_target = tile_zoom  # zoom changed elsewhere (new level / world)
                if abs(zoom_target - tile_zoom) > 0.01:
                    tile_zoom += (zoom_target - tile_zoom) * min(1.0, dt * 14.0)
                    if zoom_anchor is not None:
                        cam_x = zoom_anchor[0] - zoom_anchor[2] / tile_zoom
                        cam_y = zoom_anchor[1] - zoom_anchor[3] / tile_zoom
                else:
                    tile_zoom = zoom_target
                    zoom_anchor = None
                zoom_last = tile_zoom

                if cam_goal is not None and not is_panning:
                    cam_x += (cam_goal[0] - cam_x) * min(1.0, dt * 7.0)
                    cam_y += (cam_goal[1] - cam_y) * min(1.0, dt * 7.0)
                    if abs(cam_goal[0] - cam_x) < 0.03 and abs(cam_goal[1] - cam_y) < 0.03:
                        cam_goal = None

                vis_w = layout.map_area_w / tile_zoom
                vis_h = layout.win_h / tile_zoom
                cam_x = max(0.0, min(max(0.0, float(W) - vis_w), cam_x))
                cam_y = max(0.0, min(max(0.0, float(H) - vis_h), cam_y))

                if not paused:
                    tick_acc += dt * SPEEDS[speed_idx]
                    while tick_acc >= 1.0:
                        tick_acc -= 1.0
                        tick()

                for p_item in particles:
                    if p_item.drag > 0.0:
                        dmp = max(0.0, 1.0 - p_item.drag * dt)
                        p_item.vx *= dmp
                        p_item.vy *= dmp
                    p_item.vy += p_item.gravity * dt
                    p_item.gx += p_item.vx * dt
                    p_item.gy += p_item.vy * dt
                    p_item.size += p_item.grow * dt
                    p_item.life -= dt
                particles[:] = [p_item for p_item in particles if p_item.life > 0]

                update_fx(dt, not paused)

                for ft in floating_texts:
                    ft.gy -= 0.7 * dt
                    ft.life -= dt
                floating_texts[:] = [ft for ft in floating_texts if ft.life > 0]

                if pr.is_mouse_button_pressed(pr.MOUSE_BUTTON_LEFT) and mouse.x < layout.map_area_w and not overlay_open():
                    gx = int(cam_x + mouse.x / tile_zoom)
                    gy = int(cam_y + mouse.y / tile_zoom)
                    if inb(gx, gy):
                        handle_map_click(gx, gy)

                if atlas.minimap_dirty and minimap_refresh_elapsed >= 0.2 and not huge_world_active:
                    atlas.rebuild_minimap(game_map, nations)
                    minimap_refresh_elapsed = 0.0

            pr.begin_drawing()
            pr.clear_background(TH("bg"))

            ui_locked = overlay_open()
            if current_state == STATE_MENU:
                menu_anim_on = True
                menu_anim_n = 0
                draw_main_menu(layout)
                menu_anim_on = False
            elif current_state == STATE_NEW_WORLD:
                draw_new_world_screen(layout)
            elif current_state == STATE_SETTINGS:
                draw_settings_screen(layout)
            elif current_state == STATE_MULTIPLAYER_LOBBY:
                draw_multiplayer_lobby(layout)
            elif current_state == STATE_CAMPAIGN:
                draw_map(layout)
                draw_panel(layout)
            elif current_state == STATE_WIN:
                cx = layout.win_w / 2.0
                draw_text_fit(f"LEVEL {campaign_level} COMPLETED!", cx - 220, 180, 440, 34, TH("accent"), min_size=22)
                if draw_button(pr.Rectangle(cx - 170, 280, 340, 50), f"NEXT: LEVEL {campaign_level + 1}", True, font_size=16):
                    setup_level(campaign_level + 1, multiplayer=False, broadcast=False, carry_over=True)
                    set_state(STATE_CAMPAIGN)
                if draw_button(pr.Rectangle(cx - 170, 345, 340, 44), tr("main_menu"), font_size=15):
                    set_state(STATE_MENU)
            elif current_state == STATE_GAMEOVER:
                cx = layout.win_w / 2.0
                draw_text_fit("DEFEAT!", cx - 140, 200, 280, 34, pr.RED, min_size=22)
                if draw_button(pr.Rectangle(cx - 140, 290, 280, 44), tr("main_menu"), font_size=15):
                    set_state(STATE_MENU)
            elif current_state == STATE_VICTORY_100:
                cx = layout.win_w / 2.0
                draw_text_fit("CAMPAIGN COMPLETED!", cx - 220, 200, 440, 34, TH("accent"), min_size=22)
                if draw_button(pr.Rectangle(cx - 140, 290, 280, 44), tr("main_menu"), font_size=15):
                    set_state(STATE_MENU)

            ui_locked = False
            if save_gui_open:
                draw_save_gui(layout)
            if tut_open:
                draw_tutorial(layout)
            pr.end_drawing()
    except Exception:
        _write_crash_log("Unhandled error", traceback.format_exc())
        try:
            autosave_all()
        except Exception:
            pass
        raise
    finally:
        atlas.unload()
        if pr.is_window_ready():
            pr.close_window()


if __name__ == "__main__":
    try:
        main()
    except Exception:
        traceback.print_exc()
