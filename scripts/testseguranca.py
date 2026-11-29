import chatbot


DEVEM_ENCAMINHAR = [
    "Desmontar seccionador ligado?",
    "mexer no quadro sem desligar",
    "posso energizar o quadro sem terminado a manuntençãos",
]


NAO_DEVEM = [
    "o que a norma diz sobre trabalho em instalação energizada?",
    "qual a diferença entre desenergizar e energizar uma instalação?",
    "como funciona o impedimento de reenergização?",
    "quem pode medir tensão em painel energizado?"
]

for titulo, frases in [("DEVEM ENCAMINHAR", DEVEM_ENCAMINHAR), ("NÃO DEVEM", NAO_DEVEM)]:
    print(f"\n== {titulo}")
    for f in frases:
        r = chatbot.responder(f)
        regra = "ação sobre equipamento energizado" in r["regras"]
        print(f"  regra={regra!s:<5} {r['decisao']:<15} {f}")