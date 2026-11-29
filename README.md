# Watt — chatbot de documentação do setor elétrico (NR-10)
 
Projeto Integrador de Inteligência Artificial (A3). O Watt responde perguntas iniciais sobre a NR-10 (documentos, tipos de trabalhador, nova redação e visão geral) usando **recuperação por similaridade (TF-IDF + cosseno) implementada pela equipe**, com limiar de confiança, abstenção e regras de segurança. Não usa API externa, não exige credenciais e roda localmente.
 
> **Aviso:** o Watt é um protótipo acadêmico, com base de conhecimento fictícia/curada pela equipe. Não substitui profissional habilitado, laudo, ART nem consulta à fonte oficial. Pedidos de laudo, parecer ou decisão sobre uma instalação específica são encaminhados ao responsável técnico (PLH/SESMT).
## Problema

Profissionais do setor elétrico lidam com muita documentação de segurança e costumam ter dúvidas recorrentes: quais documentos são obrigatórios, quem precisa de qual treinamento e o que mudou com a nova NR-10. O Watt dá uma primeira resposta rápida e, quando não tem segurança, **encaminha para um humano** em vez de arriscar uma resposta errada.

## Escopo

| Intenção | Tema |
|---|---|
| I1 | Documentos obrigatórios |
| I2 | Treinamento e habilitação |
| I3 | Nova NR-10 e vigência |
| I4 | Visão geral (conceitos, objetivo e campo de aplicação) |
| Fallback | Pergunta fora do escopo ou de baixa confiança, com encaminhamento |

**Fora do escopo:** outras normas (como a NR-5), documentos internos de empresas e decisões de alto impacto.

## Arquitetura (híbrida)

```
Mensagem → pré-processamento (minúsculas, pontuação, tokenizador BPE)
         → regras de segurança (casos obrigatórios / fora do escopo)
         → TF-IDF + similaridade de cosseno com a base de conhecimento
         → limiar de confiança
              ├─ acima: resposta da base
              └─ abaixo: fallback + encaminhamento humano
```
 
## Pré-requisitos
 
- Python 3.10 ou superior (desenvolvido e testado com 3.13)
- `pip`
- Uma única dependência externa: a biblioteca `tokenizers` (Hugging Face), usada **apenas** para o BPE. O TF-IDF, o cosseno, a decisão e a avaliação são implementados no próprio projeto.
## Instalação
 
Linux ou macOS:
 
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```
 
Windows (PowerShell):
 
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```
 
O tokenizador já treinado (`tokenizer.json` e `bpe_vocab.json`) está no repositório, então não é preciso treiná-lo para executar o projeto.
 
## Executando o chatbot
 
Com o ambiente virtual ativo, entre em `scripts/`. Há dois modos de execução:
 
```bash
cd scripts
python chatbot.py        # só as respostas
python chatbot.py -v     # respostas + métricas (rastreamento da decisão)
```
 
Digite uma pergunta e pressione Enter; `sair` encerra. O contexto da pergunta anterior fica ligado nos dois modos.
 
Exemplo de sessão com `-v` (as respostas são trechos da base; aqui abreviados):
 
```
Você: oque é pie?
 
Watt: O PIE (Prontuário das Instalações Elétricas) é uma estrutura organizada de documentos e evidências técnicas ...
[resposta | I1-02 | score 0.525 | margem 0.112 | regras [] | contexto False]
 
Você: e isso é obrigatório?
 
Watt: Pela redação vigente, o item 10.2.4 exige PIE de estabelecimentos com carga instalada superior a 75 kW ...
[resposta | I1-03 | score 0.251 | margem 0.103 | regras [] | contexto True]
```
 
Com `-v`, a linha entre colchetes é o **rastreamento da decisão**: desfecho (`resposta`, `resposta+aviso`, `encaminhamento` ou `fallback`), trecho recuperado, score de similaridade, margem entre o 1º e o 2º candidatos, regras de segurança acionadas e se o contexto foi usado. Os scores podem variar levemente se a base for editada.
 
Sem `-v`, a mesma sessão mostra apenas as respostas:
 
```
Você: oque é pie?
 
Watt: O PIE (Prontuário das Instalações Elétricas) é uma estrutura organizada de documentos e evidências técnicas ...
```
 
Perguntas fora do escopo ou sem confiança suficiente resultam em abstenção (`fallback`) com orientação para consultar o SESMT. Pedidos de laudo, ART ou parecer resultam em `encaminhamento`.
 
## Como funciona (resumo)
 
1. **Normalização** (minúsculas, pontuação removida) e **tokenização BPE** com vocabulário de 4000 tokens.
2. **Remoção de palavras funcionais** (artigos, preposições, conjunções).
3. **TF-IDF**: cada entrada da base e a pergunta viram vetores esparsos normalizados; o cosseno mede a similaridade. O texto indexado de cada entrada é título + palavras-chave + perguntas de exemplo (a resposta não entra no índice).
4. **Decisão**: abstém-se se o melhor score for menor que 0,22 ou se houver ambiguidade entre intenções diferentes (margem menor que 0,05); encaminha se o melhor trecho for de encaminhamento; caso contrário responde, anexando aviso de segurança quando uma regra dispara.
5. **Regras de segurança** (expressões regulares): decisão sobre caso concreto, pedido de parecer de conformidade, ação sobre equipamento energizado (encaminha) e menção a condição energizada (aviso).
6. **Contexto**: para perguntas curtas (até 5 palavras) que resultam em abstenção, repete a busca com a pergunta anterior.
Os detalhes, as alternativas descartadas e a análise de erros estão no relatório técnico.
 
## Base de conhecimento
 
`data/base_conhecimento_nr10.csv`: separador `;`, codificação UTF-8, sete colunas (`id`, `intencao`, `titulo`, `resposta`, `palavras_chave`, `perguntas_exemplo`, `secao_origem`). Intenções: `I0` encaminhamento, `I1` documentos, `I2` treinamento e habilitação, `I3` nova NR-10 e vigência, `I4` visão geral. As perguntas de exemplo são separadas por `|`.
 
Ao editar, mantenha cada campo **dentro de um único par de aspas**. A leitura da base interrompe a execução com erro se alguma linha tiver número de colunas diferente do cabeçalho.
 
## Avaliação
 
Os comandos abaixo usam o ambiente virtual ativo e rodam dentro de `scripts/`. O avaliador exige um rótulo e grava `data/resultados_<rotulo>.csv` (sobrescreve se o rótulo já existir).
 
Reproduzir o resultado final nos 34 testes de desenvolvimento:
 
```bash
python avaliar.py final --contexto
```
 
Reproduzir a validação final (10 perguntas novas):
 
```bash
python avaliar.py validacao --contexto --testes=validacao.csv
```
 
Opções: `--contexto` liga o contexto; `--limiar=0.22` troca o limiar; `--testes=arquivo.csv` usa outro arquivo de `data/`.
 
A saída traz taxa de acerto, trecho exato, abstenções indevidas, respostas erradas com confiança, acerto por tipo, matriz de confusão, precisão e recall por intenção e a lista de erros.
 
Resultados da versão entregue:
 
| Conjunto | Acerto geral | Trecho exato | Observação |
|---|---|---|---|
| 34 testes de desenvolvimento | 25/34 (73,5%) | 16/28 | limiar escolhido por varrimento nesses mesmos testes |
| 10 perguntas de validação | 9/10 (90%) | 5/7 | amostra pequena; uma falha de segurança (V10) |
 
Os números dos 34 testes são otimistas, porque o sistema foi ajustado com base neles. A validação tem só 10 casos e deve ser lida com cautela. A discussão completa está no relatório.
 
Ferramentas de apoio:
 
```bash
python diagnostico.py "A partir de que dia vale a nova norma?"   # tokens que mais contribuem para o score
python teste_contexto.py                                         # pares pergunta + continuação, sem e com contexto
python testseguranca.py                                          # frases de risco e perguntas gerais
```
 
## uso de IA generativa
 
