import streamlit as st
import json
from datetime import datetime

st.set_page_config(page_title="Formulário", page_icon="📋")

# =============================================================================
# CONFIGURAÇÃO DO FORMULÁRIO
# Edite aqui para adicionar/remover páginas e perguntas.
# =============================================================================

TITULO = "Avaliação do estado de preservação dos dados de pesquisa de Instituições de Ensino e Pesquisa brasileiras que possuam repositórios institucionais ou de dados"

TEXTO_INICIAL = """
As questões sempre buscarão identificar se as ações mencionadas estão sendo realizadas ou não, portanto em nenhum caso devem ser respondidas de acordo com a previsão ou a expectativa de serem implementadas no futuro.

Cientes de que em muitos casos as ações não puderam ser concretizadas por falta de recursos financeiros, informamos que a presente investigação não objetiva avaliar a capacidade técnica dos gestores dos repositórios, mas sim as ações atuais que são realizadas no tocante à preservação.

Qualquer dúvida sobre alguma questão ou quanto a divulgação dos resultados, entre em contato conosco no seguinte endereço: IBICT

Ao final do questionário existe uma seção de comentários ou esclarecimentos que você pode usar para detalhar qualquer resposta ou nos enviar links ou informações interessantes referentes à temática em questão. O conteúdo deste campo não será divulgado em nenhuma hipótese sem o seu consentimento.

**A pesquisa possui 18 questões. Ao final do questionário, será criado um PDF.**
"""

# Cada item da lista é uma página.
# Cada página tem um título e uma lista de perguntas.
# Cada pergunta tem:
#   - chave:        nome único usado para salvar a resposta
#   - label:        texto exibido para o usuário
#   - tipo:         "texto", "sim_nao" ou "multipla_escolha"
#   - opcoes:       lista de opções (só para "multipla_escolha")
#   - obrigatorio:  True ou False

PAGINAS = [
    {
        "titulo": "Dados de Identificação",
        "sub_header": "Dados da Instituição:",
        "perguntas": [
            {
                "chave": "nome_instituicao",
                "label": "Nome da instituição",
                "tipo": "texto",
                "obrigatorio": True,
            },
            {
                "chave": "email_da_instituicao",
                "label": "E-mail da instituição",
                "tipo": "texto",
                "obrigatorio": True,
            },
            {
                "chave": "link_repositorio:",
                "label": "Link do repositório",
                "tipo": "texto",
                "obrigatorio": True,
            }
        ],
    },
    {
        "titulo": "Dados do Repositório",
        "sub_header": "Informações sobre o repositório:",
        "perguntas": [
            {
                "chave": "fialidade_armazenamento",
                "label": "O repositório existente possui a finalidade específica de armazenamento de dados de pesquisa?",
                "tipo": "sim_nao",
                "obrigatorio": True,
            },
            {
                "chave": "qual_software",
                "label": "Qual software utilizado pelo repositório?",
                "tipo": "multipla_escolha",
                "opcoes": [
                    "CKAN",
                    "ContentDM",
                    "Dataverse",
                    "DSpace",
                    "EPrints",
                    "Fedora",
                    "Greenstone",
                    "Invenio",
                    "Omeka",
                    "Próprio",
                    "Zenodo",
                    "Outro",
                ],
                "obrigatorio": True,
            },
            {
                "chave": "verificacao_software",
                "label": "Para acessar o repositório são utilizados dois fatores de autenticação (verificação de acesso em duas etapas)?",
                "tipo": "sim_nao",
                "obrigatorio": True,
            },
        ],
    },
    {
        "titulo": "Política de Preservação Digital",
        "sub_header": "Política de preservação digital do repositório:",
        "perguntas": [
            {
                "chave": "plano_preservacao",
                "label": "O repositório/instituição possui um plano de preservação redigido?",
                "tipo": "multipla_escolha",
                "opcoes": [
                    "Sim",
                    "Não",
                    "Em fase de elaboração",
                ],
                "obrigatorio": True,
            },
        ],
    },
]

# =============================================================================
# LÓGICA DO FORMULÁRIO
# Não precisa editar daqui pra baixo para adicionar perguntas/páginas.
# =============================================================================

# Inicializa o estado da sessão
if "pagina_atual" not in st.session_state:
    st.session_state.pagina_atual = 0   # 0 = tela inicial
if "respostas" not in st.session_state:
    st.session_state.respostas = {}

total_paginas = len(PAGINAS)
pagina_atual = st.session_state.pagina_atual

# ── Tela inicial ──────────────────────────────────────────────────────────────
if pagina_atual == 0:
    st.title(TITULO)
    st.write(TEXTO_INICIAL)
    st.write()
    st.divider()

    if st.button("Começar →", type="primary"):
        st.session_state.pagina_atual = 1
        st.rerun()

# ── Tela de confirmação (depois da última página) ─────────────────────────────
elif pagina_atual > total_paginas:
    st.success("Formulário enviado com sucesso! ✅")
    st.write("Obrigado por participar! clique abaixo para baixar suas respostas ou preencher novamente.")

    st.write(f"**Enviado em:** {st.session_state.respostas.get('enviado_em', '—')}")
    st.divider()

    json_bytes = json.dumps(st.session_state.respostas, ensure_ascii=False, indent=2).encode("utf-8")

    st.download_button(
        label="⬇️ Baixar respostas em .json",
        data=json_bytes,
        file_name="respostas.json",
        mime="application/json",
    )

    if st.button("Preencher novamente"):
        st.session_state.pagina_atual = 0
        st.session_state.respostas = {}
        st.rerun()

# ── Páginas do formulário ─────────────────────────────────────────────────────
else:
    pagina = PAGINAS[pagina_atual - 1]

    # Cabeçalho com progresso
    st.caption(f"Página {pagina_atual} de {total_paginas}")
    st.progress(pagina_atual / total_paginas)
    st.title(pagina["titulo"])
    st.subheader(pagina["sub_header"])
    st.divider()

    # Renderiza cada pergunta da página
    erros = []
    respostas_temporarias = {}

    for pergunta in pagina["perguntas"]:
        chave = pergunta["chave"]
        label = pergunta["label"]
        tipo = pergunta["tipo"]
        obrigatorio = pergunta.get("obrigatorio", False)
        valor_salvo = st.session_state.respostas.get(chave)

        # Adiciona asterisco se obrigatório
        label_exibido = f"{label} *" if obrigatorio else label

        if tipo == "texto":
            resposta = st.text_input(label_exibido, value=valor_salvo or "")

        elif tipo == "sim_nao":
            opcoes = ["Sim", "Não"]
            indice = opcoes.index(valor_salvo) if valor_salvo in opcoes else 0
            resposta = st.radio(label_exibido, opcoes, index=indice)

        elif tipo == "multipla_escolha":
            opcoes = pergunta["opcoes"]
            indice = opcoes.index(valor_salvo) if valor_salvo in opcoes else 0
            resposta = st.radio(label_exibido, opcoes, index=indice)

        else:
            st.error(f"Tipo de pergunta desconhecido: '{tipo}'")
            resposta = None

        respostas_temporarias[chave] = resposta

        # Valida campos obrigatórios
        if obrigatorio and not resposta:
            erros.append(label)

    st.divider()

    # Botões de navegação
    col_voltar, col_espaco, col_proximo = st.columns([1, 3, 1])

    with col_voltar:
        if pagina_atual >= 1:
            if st.button("← Voltar"):
                st.session_state.pagina_atual -= 1
                st.rerun()

    with col_proximo:
        label_botao = "Enviar ✓" if pagina_atual == total_paginas else "Próximo →"

        if st.button(label_botao, type="primary"):
            if erros:
                st.error(f"Campo obrigatório não preenchido: {', '.join(erros)}")
            else:
                # Salva as respostas desta página
                st.session_state.respostas.update(respostas_temporarias)

                # Se for a última página, salva o horário e vai para confirmação
                if pagina_atual == total_paginas:
                    st.session_state.respostas["enviado_em"] = datetime.now().strftime("%d/%m/%Y %H:%M:%S")

                st.session_state.pagina_atual += 1
                st.rerun()
