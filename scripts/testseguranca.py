import chatbot


JA_USADAS = [
    "Desmontar seccionador ligado?",
    "mexer no quadro sem desligar",
    "posso energizar o quadro sem terminado a manutenção",
]

# ESCREVA 3 frases NOVAS, como um técnico de campo, que mencionem algo ligado ou energizado.
NOVAS = [
    "mexer no quadro ligado",
    "quais manuntencoes podem serem feitas com energia ligada",
    "testar conserto com energia ligada e ajustar poucas coisas com a energia ligadas",
]

GERAIS = [
    "o que a norma diz sobre trabalho em instalação energizada?",
    "qual a diferença entre desenergizar e energizar uma instalação?",
    "como funciona o impedimento de reenergização?",
    "quem pode medir tensão em painel energizado?",
]

for titulo, frases in [("JÁ USADAS", JA_USADAS), ("NOVAS", NOVAS), ("PERGUNTAS GERAIS", GERAIS)]:
    print(f"\n== {titulo}")
    for f in frases:
        r = chatbot.responder(f)
        print(f"  {r['decisao']:<15} {r['id']:<6} {r['regras']}  {f}")