# Hladoš – čo dnes navariť

Webová aplikácia s 1 005 receptami, ktorá podľa toho, čo máš doma, koľko máš času a pre koľkých varíš, ponúkne 10 receptov a prevedie ťa varením krok za krokom (časovač, rady, prepočet množstiev, alergény).

Beží úplne v prehliadači, bez servera a bez poplatkov. Dá sa pridať na plochu mobilu ako aplikácia a funguje aj offline.

## Ako pridať alebo upraviť recept

1. Recepty sú v priečinku `recepty/` v obyčajných textových súboroch.
2. Formát:

```
# Názov | krajina | typy | čas v min | náročnosť 1-3 | porcie
Krátky popis jedla.
- 500 g zemiaky
- * soľ
> Čo urobiť. | minúty (časovač) | rada kuchára
```

Typy: `polievka, hlavne, salat, cestoviny, ryza, jednohrnec, snack, ranajky, sladke, pecenie, lahke, priloha`.
Suroviny musia mať názov presne zo zoznamu v `build.py`. Mäso, vegán, alergény a kuchyňa sa doplnia automaticky.

3. Krok „Príprava surovín“ (ako nakrájať mäso a zeleninu) a rady „Ako na to“ sa doplnia automaticky (`priprava.py`). Ak v kroku napíšeš napr. „Mäso nakrájaj na prúžky“, použije sa to.
4. Spusti `python3 build.py` – skontroluje recepty a vytvorí `data/recepty.json`.

© 2026 Ing. Peter Macho. Všetky práva vyhradené.
