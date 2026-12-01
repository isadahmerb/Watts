import re
from base import carregar_base, indexar
from preprocessamento import preprocessar, normalizar
from tfidf import TfIdf
import argparse

LIMIAR = 0.22   # escolhido por varrimento nos 34 testes: maior acerto com no máximo 1 resposta errada com confiança
MARGEM = 0.05   # diferença mínima entre 1º e 2º, só quando são de intenções diferentes

# Regras de segurança, aplicadas ao texto da pergunta antes da decisão.
# Terceiro campo: True = encaminha direto; False = só anexa o aviso à resposta.
REGRAS = [
    ("decisão sobre caso concreto",
     r"\b(posso|pode|devo)\b.*\b(religar|energizar|trabalhar|mexer|abrir|desligar|ligar)\b",
     False),
    ("pedido de parecer de conformidade",
     r"\b(est[aá]|meu|minha)\b.*\b(conforme|seguro|adequad\w*)\b",
     False),
    # ajuste pós-validação (V10): primeira pessoa + ação + equipamento energizado
    ("ação sobre equipamento energizado",
     r"(?=.*\b(?:eu|posso|pode|devo|preciso|vou|d[aá] pra|d[aá] para)\b)"
     r"(?=.*\b(?:trocar|substituir|consertar|reparar|mexer|abrir|instalar|emendar|tocar|medir)\b)"
     r"(?=.*\b(?:ligad[oa]s?|energizad[oa]s?|com energia|com tens[aã]o|em tens[aã]o|sem desligar)\b)",
     True),

         ("condição energizada mencionada",
     r"\b(?:ligad[oa]s?|energizad[oa]s?|com energia|com tens[aã]o|em tens[aã]o|sem desligar)\b",
     False),
]

AVISO = ("\n\nAtenção: decisões sobre uma instalação ou serviço específico devem ser "
         "tomadas pelo responsável técnico (PLH) ou pelo SESMT da sua organização.")

MSG_FALLBACK = ("Não consegui entender com segurança a sua pergunta, ou ela parece fora do "
                "escopo (NR-10). Tente reformular ou consulte o SESMT / engenheiro de segurança.")

_base = indexar(carregar_base())
_por_id = {e["id"]: e for e in _base}
_modelo = TfIdf([e["tokens"] for e in _base])

USAR_CONTEXTO = False        # o avaliar.py liga com --contexto
MAX_PALAVRAS_FOLLOWUP = 5    # pergunta curta = provável continuação


def _eh_followup(pergunta: str) -> bool:
    return len(pergunta.split()) <= MAX_PALAVRAS_FOLLOWUP


def _decidir(consulta: str, regras: list) -> dict:
    (i1, s1), (i2, s2) = _modelo.buscar(preprocessar(consulta), k=2)
    margem = s1 - s2
    entrada = _base[i1]
    entrada2 = _base[i2]
    ambigua = margem < MARGEM and entrada["intencao"] != entrada2["intencao"]

    if s1 < LIMIAR or ambigua:
        decisao, resposta = "fallback", MSG_FALLBACK
    elif entrada["intencao"] == "I0_encaminhamento":
        decisao, resposta = "encaminhamento", entrada["resposta"]
    else:
        decisao, resposta = "resposta", entrada["resposta"]
        if regras:
            decisao, resposta = "resposta+aviso", resposta + AVISO

    return {"decisao": decisao, "id": entrada["id"], "segundo": entrada2["id"],
            "score": round(s1, 3), "margem": round(margem, 3), "resposta": resposta}


def responder(pergunta: str, contexto_anterior: str | None = None,
              usar_contexto: bool | None = None) -> dict:
    if usar_contexto is None:          # compatível com o avaliar.py, que liga o global
        usar_contexto = USAR_CONTEXTO

    texto = normalizar(pergunta)
    acionadas = [(nome, enc) for nome, padrao, enc in REGRAS if re.search(padrao, texto)]
    regras = [nome for nome, _ in acionadas]
    encaminhar = any(enc for _, enc in acionadas)

    r = _decidir(pergunta, regras)
    usou_contexto = False

    if encaminhar:
        # regra de segurança tem prioridade sobre a similaridade
        alvo = _por_id["I0-02"]
        r = {**r, "decisao": "encaminhamento", "id": alvo["id"], "resposta": alvo["resposta"]}
    elif (USAR_CONTEXTO and contexto_anterior and _eh_followup(pergunta)
            and r["decisao"] == "fallback"):
        # contexto só entra como segunda tentativa, quando a pergunta sozinha não bastou
        r2 = _decidir(f"{pergunta} {pergunta} {contexto_anterior}", regras)
        if r2["decisao"] != "fallback":
            r, usou_contexto = r2, True

    return {"pergunta": pergunta, **r, "regras": regras, "contexto": usou_contexto}

def main():
    global USAR_CONTEXTO
    parser = argparse.ArgumentParser(description="Watt - chatbot NR-10")
    parser.add_argument("-v", "--verbose", action="store_true",
                        help="mostra o rastreamento da decisão")
    parser.add_argument("--sem-contexto", action="store_true",
                        help="desliga o uso do contexto da pergunta anterior")
    args = parser.parse_args()

    USAR_CONTEXTO = not args.sem_contexto
    anterior = None
    print("Watt (digite 'sair' para encerrar)")
    while True:
        p = input("\nVocê: ").strip()
        if p.lower() == "sair":
            break
        r = responder(p, anterior)
        print(f"\nWatt: {r['resposta']}")
        if args.verbose:
            print(f"[{r['decisao']} | {r['id']} (2º: {r['segundo']}) | "
                  f"score {r['score']} | margem {r['margem']} | "
                  f"regras {r['regras']} | contexto {r['contexto']}]")
        anterior = p

if __name__ == "__main__":
    main()
