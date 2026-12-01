
import streamlit as st
import json
import uuid

from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

st.set_page_config(
    page_title="Planejador de Estudos",
    page_icon="📚",
    layout="wide"
)

# ==============================
# ARMAZENAMENTO LOCAL
# ==============================

storage = st.components.v2.component(
    "armazenamento",
    html="<span></span>",
    js="""
    export default function(component) {
        const { data, setStateValue } = component;
        const key = "planejador-estudos:v1";

        try {
            if (data.salvar !== null) {
                localStorage.setItem(
                    key,
                    JSON.stringify(data.salvar)
                );
            }

            const raw = localStorage.getItem(key);
            const value = raw
                ? JSON.parse(raw)
                : {versao: 1, tarefas: []};

            setStateValue("erro", "");
            setStateValue("dados", value);

        } catch (error) {
            setStateValue("erro", String(error));
        }
    }
    """
)

if "salvar" not in st.session_state:
    st.session_state.salvar = None

resultado = storage(
    key="storage",
    data={"salvar": st.session_state.salvar},
    default={"dados": None, "erro": ""},
    on_dados_change=lambda: None,
    on_erro_change=lambda: None
)

if resultado.erro:
    st.error("Não foi possível acessar o armazenamento.")
    st.stop()

if resultado.dados is None:
    st.info("Carregando suas tarefas...")
    st.stop()


# ==============================
# VALIDAÇÃO
# ==============================

def validar(dados):
    if not isinstance(dados, dict):
        raise ValueError("Formato inválido.")

    if dados.get("versao") != 1:
        raise ValueError("Versão incompatível.")

    tarefas = dados.get("tarefas")

    if not isinstance(tarefas, list) or len(tarefas) > 10000:
        raise ValueError("Lista de tarefas inválida.")

    ids = set()

    for tarefa in tarefas:
        if not isinstance(tarefa, dict):
            raise ValueError("Tarefa inválida.")

        for campo, limite in [
            ("id", 100),
            ("titulo", 120),
            ("materia", 80)
        ]:
            valor = tarefa.get(campo)

            if (
                not isinstance(valor, str)
                or not valor.strip()
                or len(valor) > limite
            ):
                raise ValueError(f"Campo inválido: {campo}")

        if tarefa["id"] in ids:
            raise ValueError("ID duplicado.")

        ids.add(tarefa["id"])

        dia = tarefa.get("dia")

        if not isinstance(dia, str):
            raise ValueError("Data inválida.")

        if date.fromisoformat(dia).isoformat() != dia:
            raise ValueError("Data inválida.")

        minutos = tarefa.get("minutos")

        if type(minutos) is not int or not 1 <= minutos <= 1440:
            raise ValueError("Duração inválida.")

        if type(tarefa.get("concluida")) is not bool:
            raise ValueError("Status inválido.")

    return tarefas


try:
    tarefas = validar(resultado.dados)
except (ValueError, TypeError) as erro:
    st.error(str(erro))
    st.stop()


def salvar(tarefas):
    dados = {
        "versao": 1,
        "tarefas": tarefas
    }

    validar(dados)

    st.session_state.salvar = dados
    st.rerun()


# Aguarda confirmação do armazenamento
if st.session_state.salvar is not None:
    if resultado.dados == st.session_state.salvar:
        st.session_state.salvar = None
    else:
        st.info("Salvando alterações...")
        st.stop()


# ==============================
# CONFIGURAÇÕES
# ==============================

hoje = datetime.now(
    ZoneInfo("America/Sao_Paulo")
).date()

segunda = hoje - timedelta(days=hoje.weekday())
domingo = segunda + timedelta(days=6)


def duracao(minutos):
    horas, resto = divmod(minutos, 60)

    if horas:
        return f"{horas}h {resto:02d}min"

    return f"{resto} min"


# ==============================
# CABEÇALHO
# ==============================

st.title("📚 Planejador de Estudos")

st.caption(
    "Organize suas tarefas e acompanhe sua produtividade."
)

st.divider()


# ==============================
# CADASTRO DE TAREFAS
# ==============================

with st.expander("➕ Nova tarefa", expanded=True):

    with st.form("nova_tarefa", clear_on_submit=True):

        titulo = st.text_input(
            "Título da tarefa",
            max_chars=120
        )

        materia = st.text_input(
            "Matéria",
            max_chars=80
        )

        col1, col2 = st.columns(2)

        with col1:
            dia = st.date_input(
                "Data",
                value=hoje
            )

        with col2:
            minutos = st.number_input(
                "Duração em minutos",
                min_value=1,
                max_value=1440,
                value=60,
                step=1
            )

        cadastrar = st.form_submit_button(
            "Adicionar tarefa",
            type="primary"
        )

        if cadastrar:
            if not titulo.strip() or not materia.strip():
                st.error("Preencha todos os campos.")
            else:
                nova_tarefa = {
                    "id": str(uuid.uuid4()),
                    "titulo": titulo.strip(),
                    "materia": materia.strip(),
                    "dia": dia.isoformat(),
                    "minutos": int(minutos),
                    "concluida": False
                }

                salvar(tarefas + [nova_tarefa])


# ==============================
# FILTROS
# ==============================

st.subheader("Visão geral")

col1, col2 = st.columns(2)

with col1:
    periodo = st.selectbox(
        "Período",
        ["Todas", "Hoje", "Esta semana"]
    )

with col2:
    status = st.selectbox(
        "Status",
        ["Todas", "Pendentes", "Concluídas"]
    )

tarefas_periodo = tarefas.copy()

if periodo == "Hoje":
    tarefas_periodo = [
        t for t in tarefas
        if t["dia"] == hoje.isoformat()
    ]

elif periodo == "Esta semana":
    tarefas_periodo = [
        t for t in tarefas
        if segunda.isoformat()
        <= t["dia"]
        <= domingo.isoformat()
    ]


# ==============================
# INDICADORES
# ==============================

total = len(tarefas_periodo)

concluidas = sum(
    t["concluida"] for t in tarefas_periodo
)

pendentes = total - concluidas

tempo = sum(
    t["minutos"]
    for t in tarefas_periodo
    if t["concluida"]
)

percentual = concluidas / total if total else 0

c1, c2, c3, c4 = st.columns(4)

c1.metric("Total de tarefas", total)
c2.metric("Concluídas", concluidas)
c3.metric("Pendentes", pendentes)
c4.metric("Tempo estudado", duracao(tempo))

st.progress(
    percentual,
    text=f"Progresso: {percentual:.0%}"
)

st.divider()


# ==============================
# LISTAGEM DE TAREFAS
# ==============================

st.subheader("Minhas tarefas")

visiveis = tarefas_periodo.copy()

if status == "Pendentes":
    visiveis = [
        t for t in visiveis
        if not t["concluida"]
    ]

elif status == "Concluídas":
    visiveis = [
        t for t in visiveis
        if t["concluida"]
    ]

visiveis.sort(
    key=lambda t: (t["dia"], t["concluida"])
)

if not visiveis:
    st.info("Nenhuma tarefa encontrada.")

for tarefa in visiveis:

    id_tarefa = tarefa["id"]

    with st.container(border=True):

        info, acao = st.columns([4, 2])

        with info:
            st.text(tarefa["titulo"])

            data_formatada = date.fromisoformat(
                tarefa["dia"]
            ).strftime("%d/%m/%Y")

            st.text(
                f"{tarefa['materia']} | "
                f"{data_formatada} | "
                f"{duracao(tarefa['minutos'])}"
            )

            if tarefa["concluida"]:
                st.success("Concluída")
            else:
                st.warning("Pendente")

        with acao:

            texto = (
                "Reabrir"
                if tarefa["concluida"]
                else "Concluir"
            )

            if st.button(
                texto,
                key=f"status_{id_tarefa}",
                use_container_width=True
            ):
                novas = [
                    {
                        **t,
                        "concluida": not t["concluida"]
                    }
                    if t["id"] == id_tarefa else t
                    for t in tarefas
                ]

                salvar(novas)

            if st.button(
                "Excluir",
                key=f"excluir_{id_tarefa}",
                use_container_width=True
            ):
                st.session_state.confirmar = id_tarefa

        # Edição

        with st.expander("Editar tarefa"):

            with st.form(f"editar_{id_tarefa}"):

                novo_titulo = st.text_input(
                    "Título",
                    value=tarefa["titulo"],
                    max_chars=120
                )

                nova_materia = st.text_input(
                    "Matéria",
                    value=tarefa["materia"],
                    max_chars=80
                )

                nova_data = st.date_input(
                    "Data",
                    value=date.fromisoformat(tarefa["dia"])
                )

                novos_minutos = st.number_input(
                    "Duração",
                    min_value=1,
                    max_value=1440,
                    value=tarefa["minutos"]
                )

                if st.form_submit_button("Salvar edição"):

                    if not novo_titulo.strip() or not nova_materia.strip():
                        st.error("Preencha todos os campos.")
                    else:
                        novas = [
                            {
                                **t,
                                "titulo": novo_titulo.strip(),
                                "materia": nova_materia.strip(),
                                "dia": nova_data.isoformat(),
                                "minutos": int(novos_minutos)
                            }
                            if t["id"] == id_tarefa else t
                            for t in tarefas
                        ]

                        salvar(novas)

        # Confirmação de exclusão

        if st.session_state.get("confirmar") == id_tarefa:

            st.warning("Deseja realmente excluir esta tarefa?")

            c1, c2 = st.columns(2)

            if c1.button(
                "Confirmar",
                key=f"sim_{id_tarefa}"
            ):
                st.session_state.confirmar = None

                salvar([
                    t for t in tarefas
                    if t["id"] != id_tarefa
                ])

            if c2.button(
                "Cancelar",
                key=f"nao_{id_tarefa}"
            ):
                st.session_state.confirmar = None
                st.rerun()


# ==============================
# IMPORTAÇÃO E EXPORTAÇÃO
# ==============================

st.divider()

with st.expander("💾 Backup de tarefas"):

    backup = json.dumps(
        {
            "versao": 1,
            "tarefas": tarefas
        },
        ensure_ascii=False,
        indent=2
    )

    st.download_button(
        "Exportar tarefas",
        data=backup,
        file_name="backup-tarefas.json",
        mime="application/json"
    )

    arquivo = st.file_uploader(
        "Importar backup",
        type=["json"]
    )

    if arquivo is not None:

        confirmar = st.checkbox(
            "Confirmo a substituição das tarefas atuais."
        )

        if st.button(
            "Importar tarefas",
            disabled=not confirmar
        ):
            try:
                dados = json.loads(arquivo.getvalue())
                importadas = validar(dados)

                salvar(importadas)

            except (ValueError, TypeError) as erro:
                st.error(f"Backup inválido: {erro}")

st.caption(
    "Suas tarefas são armazenadas neste navegador."
)
