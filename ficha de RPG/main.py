import sqlite3
import random
import json
from flask import Flask, render_template, request, session, redirect, url_for
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "curses_and_puzzles_chave_secreta"
DB_PATH = "fichas.db"
DB_PATH = "fichas_generico.db"

SOMA_ALVO = 14
VALOR_MIN = 0
VALOR_MAX = 6

INFO_ATRIBUTOS = [
    (
        "forca",
        "Força",
        "Potência muscular e capacidade de carregar peso ou causar impacto físico.",
    ),
    (
        "constituicao",
        "Constituição",
        "Vigor físico, resistência a venenos, cansaço e ferimentos.",
    ),
    (
        "agilidade",
        "Agilidade",
        "Reflexos, equilíbrio, velocidade de movimento e coordenação motora.",
    ),
    (
        "inteligencia",
        "Inteligência",
        "Raciocínio lógico, memória, estudo e conhecimento técnico ou arcano.",
    ),
    (
        "carisma",
        "Carisma",
        "Presença social, liderança, persuasão e facilidade de interação.",
    ),
    (
        "sabedoria",
        "Sabedoria",
        "Percepção do ambiente, intuição, autocontrole e força de vontade.",
    ),
]

CLASSES = {
    "Guerreiro": {
        "descricao": "Especialista em combate corpo a corpo, resistência e domínio de armas.",
        "saude_base": 15,
        "saude_texto": "15 + Constituição (+3 por nível)",
        "mental_base": 10,
        "mental_texto": "10 + Inteligência (+1 a cada 2 níveis)",
        "habilidade_base": 5,
        "habilidade_texto": "5 + Agilidade (+1 por nível)",
        "pericia": "+1 bônus em Força (pode passar do limite)",
        "pericia_lista": [],
    },
    "Ladino": {
        "descricao": "Mestre em furtividade, precisão e infiltração em ambientes perigosos.",
        "saude_base": 10,
        "saude_texto": "10 + Constituição (+2 por nível)",
        "mental_base": 10,
        "mental_texto": "10 + Inteligência (+1 por nível)",
        "habilidade_base": 12,
        "habilidade_texto": "12 + Agilidade (+2 por nível)",
        "pericia": "Furtividade",
        "pericia_lista": ["Furtividade"],
    },
    "Mago": {
        "descricao": "Estudioso das artes arcanas que manipula energia e conhecimento antigo.",
        "saude_base": 8,
        "saude_texto": "8 + Constituição (+1 por nível)",
        "mental_base": 14,
        "mental_texto": "14 + Inteligência (+2 por nível)",
        "habilidade_base": 10,
        "habilidade_texto": "10 + Agilidade (+2 por nível)",
        "pericia": "Arcanismo",
        "pericia_lista": ["Arcanismo"],
    },
    "Arqueiro": {
        "descricao": "Atirador de elite focado em combate à distância e rastreamento.",
        "saude_base": 11,
        "saude_texto": "11 + Constituição (+2 por nível)",
        "mental_base": 11,
        "mental_texto": "11 + Inteligência (+1 por nível)",
        "habilidade_base": 8,
        "habilidade_texto": "8 + Agilidade (+1 por nível)",
        "pericia": "Pontaria",
        "pericia_lista": ["Pontaria"],
    },
    "Bardo": {
        "descricao": "Artista viajante que inspira aliados e resolve conflitos com talento.",
        "saude_base": 10,
        "saude_texto": "10 + Constituição (+2 por nível)",
        "mental_base": 12,
        "mental_texto": "12 + Inteligência (+1 por nível)",
        "habilidade_base": 9,
        "habilidade_texto": "9 + Agilidade (+2 a cada 2 níveis)",
        "pericia": "Atuação",
        "pericia_lista": ["Atuação"],
    },
    "Clérigo": {
        "descricao": "Devoto que canaliza fé para curar ferimentos e proteger o grupo.",
        "saude_base": 12,
        "saude_texto": "12 + Constituição (+2 por nível)",
        "mental_base": 13,
        "mental_texto": "13 + Inteligência (+2 por nível)",
        "habilidade_base": 7,
        "habilidade_texto": "7 + Agilidade (+1 por nível)",
        "pericia": "Medicina",
        "pericia_lista": ["Medicina"],
    },
}

PERSONALIDADES = {
    "Explorador": ["Sobrevivência", "Percepção"],
    "Erudito": ["História", "Investigação"],
    "Diplomata": ["Persuasão", "Intuição"],
    "Trapaceiro": ["Enganação", "Furtividade"],
    "Veterano": ["Atletismo", "Intimidação"],
    "Místico": ["Religião", "Arcanismo"],
    "Curandeiro": ["Medicina", "Natureza"],
    "Artífice": ["Ofícios", "Tecnologia"],
    "Acrobata": ["Acrobacia", "Reflexos"],
    "Vigilante": ["Percepção", "Reflexos"],
}

TODAS_PERICIAS = [
    "Acrobacia",
    "Adestramento",
    "Arcanismo",
    "Atletismo",
    "Atuação",
    "Enganação",
    "Furtividade",
    "História",
    "Intimidação",
    "Intuição",
    "Investigação",
    "Luta",
    "Medicina",
    "Natureza",
    "Ofícios",
    "Percepção",
    "Persuasão",
    "Pontaria",
    "Reflexos",
    "Religião",
    "Sobrevivência",
    "Tecnologia",
    "Vontade",
]


def iniciar_banco():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                senha_hash TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS fichas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                usuario_id INTEGER NOT NULL,
                nome TEXT NOT NULL,
                classe TEXT NOT NULL,
                atributos_json TEXT NOT NULL,
                status_json TEXT NOT NULL,
                personalidades_base_json TEXT NOT NULL,
                pericias_json TEXT NOT NULL,
                personalidade_texto TEXT NOT NULL,
                aparencia TEXT NOT NULL,
                historia TEXT NOT NULL,
                FOREIGN KEY (usuario_id) REFERENCES usuarios (id)
            )
        """)
        try:
            conn.execute(
                "ALTER TABLE fichas ADD COLUMN nivel INTEGER NOT NULL DEFAULT 1"
            )
        except sqlite3.OperationalError:
            pass


def iniciar_ficha():
    session["atributos"] = {
        "forca": 1,
        "constituicao": 1,
        "agilidade": 1,
        "inteligencia": 1,
        "carisma": 1,
        "sabedoria": 1,
    }
    session["etapa_classes_liberada"] = False
    session["classe_escolhida"] = None
    session["etapa_pericias_liberada"] = False
    session["personalidades_escolhidas"] = []
    session["pericias_livres"] = []
    session["etapa_detalhes_liberada"] = False


def calcular_status(atributos, nome_classe, nivel=1):
    if not nome_classe or nome_classe not in CLASSES:
        return None
    dados = CLASSES[nome_classe]
    nivel = max(1, int(nivel))
    ganhos = nivel - 1

    saude_extra = 0
    mental_extra = 0
    hab_extra = 0

    if nome_classe == "Guerreiro":
        saude_extra = ganhos * 3
        mental_extra = (ganhos // 2) * 1
        hab_extra = ganhos * 1
    elif nome_classe == "Ladino":
        saude_extra = ganhos * 2
        mental_extra = ganhos * 1
        hab_extra = ganhos * 2
    elif nome_classe == "Mago":
        saude_extra = ganhos * 1
        mental_extra = ganhos * 2
        hab_extra = ganhos * 2
    elif nome_classe == "Arqueiro":
        saude_extra = ganhos * 2
        mental_extra = ganhos * 1
        hab_extra = ganhos * 1
    elif nome_classe == "Bardo":
        saude_extra = ganhos * 2
        mental_extra = ganhos * 1
        hab_extra = (ganhos // 2) * 2
    elif nome_classe == "Clérigo":
        saude_extra = ganhos * 2
        mental_extra = ganhos * 2
        hab_extra = ganhos * 1

    forca_final = atributos["forca"] + (1 if nome_classe == "Guerreiro" else 0)
    return {
        "saude": dados["saude_base"] + atributos["constituicao"] + saude_extra,
        "mental": dados["mental_base"] + atributos["inteligencia"] + mental_extra,
        "habilidade": dados["habilidade_base"] + atributos["agilidade"] + hab_extra,
        "pericia": dados["pericia"],
        "forca_final": forca_final,
    }


def obter_pericias_automaticas(nome_classe, personalidades):
    automaticas = []
    if nome_classe in CLASSES:
        automaticas.extend(CLASSES[nome_classe]["pericia_lista"])
    for p in personalidades:
        if p in PERSONALIDADES:
            for per in PERSONALIDADES[p]:
                if per not in automaticas:
                    automaticas.append(per)
    return automaticas


@app.route("/")
def home():
    iniciar_ficha()
    return render_template("index.html")


@app.route("/ficha", methods=["GET", "POST"])
def ficha():
    if "atributos" not in session:
        iniciar_ficha()

    atributos = session["atributos"]
    personalidades_escolhidas = session.get("personalidades_escolhidas", [])
    pericias_livres = session.get("pericias_livres", [])
    erro_salvar = None
    dados_form = {}  # devolve o que o usuário digitou se o salvamento falhar

    if request.method == "POST":
        acao = request.form.get("acao")

        if acao in ["somar", "subtrair"]:
            nome_attr = request.form.get("atributo")
            delta = 1 if acao == "somar" else -1
            novo_valor = atributos[nome_attr] + delta

            if (
                VALOR_MIN <= novo_valor <= VALOR_MAX
                and (sum(atributos.values()) + delta) <= SOMA_ALVO
            ):
                atributos[nome_attr] = novo_valor
                session["atributos"] = atributos

            if sum(atributos.values()) != SOMA_ALVO:
                session["etapa_classes_liberada"] = False
                session["classe_escolhida"] = None
                session["etapa_pericias_liberada"] = False
                session["etapa_detalhes_liberada"] = False

        elif acao == "liberar_classes":
            if sum(atributos.values()) == SOMA_ALVO:
                session["etapa_classes_liberada"] = True

        elif acao == "escolher_classe":
            nova_classe = request.form.get("classe")
            session["classe_escolhida"] = nova_classe
            auto = obter_pericias_automaticas(nova_classe, personalidades_escolhidas)
            session["pericias_livres"] = [p for p in pericias_livres if p not in auto]

        elif acao == "liberar_pericias":
            if session.get("classe_escolhida"):
                session["etapa_pericias_liberada"] = True

        elif acao == "alternar_personalidade":
            pers = request.form.get("personalidade")
            if pers in personalidades_escolhidas:
                personalidades_escolhidas.remove(pers)
            elif len(personalidades_escolhidas) < 2:
                personalidades_escolhidas.append(pers)
            session["personalidades_escolhidas"] = personalidades_escolhidas

            auto = obter_pericias_automaticas(
                session.get("classe_escolhida"), personalidades_escolhidas
            )
            session["pericias_livres"] = [p for p in pericias_livres if p not in auto]

        elif acao == "alternar_pericia":
            per = request.form.get("pericia")
            auto = obter_pericias_automaticas(
                session.get("classe_escolhida"), personalidades_escolhidas
            )
            if per not in auto:
                if per in pericias_livres:
                    pericias_livres.remove(per)
                elif len(pericias_livres) < 6:
                    pericias_livres.append(per)
                session["pericias_livres"] = pericias_livres

        elif acao == "liberar_detalhes":
            if len(personalidades_escolhidas) == 2 and len(pericias_livres) == 6:
                session["etapa_detalhes_liberada"] = True

        elif acao == "salvar_ficha":
            nome = request.form.get("nome", "").strip()
            personalidade_texto = request.form.get("personalidade_texto", "").strip()
            aparencia = request.form.get("aparencia", "").strip()
            historia = request.form.get("historia", "").strip()
            email = request.form.get("email", "").strip().lower()
            senha = request.form.get("senha", "")
            dados_form = {
                "nome": nome,
                "personalidade_texto": personalidade_texto,
                "aparencia": aparencia,
                "historia": historia,
                "email": email,
            }

            classe_sessao = session.get("classe_escolhida")
            etapas_completas = (
                sum(atributos.values()) == SOMA_ALVO
                and classe_sessao in CLASSES
                and len(personalidades_escolhidas) == 2
                and len(pericias_livres) == 6
            )

            if not etapas_completas:
                # Sessão reiniciada (ex.: a tela inicial foi aberta em outra aba)
                # ou etapas anteriores incompletas: não tenta salvar.
                iniciar_ficha()
                return redirect(url_for("ficha"))
            elif not all(
                [nome, personalidade_texto, aparencia, historia, email, senha]
            ):
                erro_salvar = "Preencha todos os campos antes de salvar a ficha."
            else:
                with sqlite3.connect(DB_PATH) as conn:
                    cursor = conn.cursor()
                    cursor.execute(
                        "SELECT id, senha_hash FROM usuarios WHERE email = ?", (email,)
                    )
                    usuario = cursor.fetchone()

                    if usuario:
                        usuario_id, senha_hash = usuario
                        if not check_password_hash(senha_hash, senha):
                            erro_salvar = (
                                "Este e-mail já existe e a senha está incorreta."
                            )
                    else:
                        cursor.execute(
                            "INSERT INTO usuarios (email, senha_hash) VALUES (?, ?)",
                            (email, generate_password_hash(senha)),
                        )
                        usuario_id = cursor.lastrowid

                    if not erro_salvar:
                        classe = session.get("classe_escolhida")
                        status = calcular_status(atributos, classe)
                        status["saude_atual"] = status["saude"]
                        status["mental_atual"] = status["mental"]
                        status["habilidade_atual"] = status["habilidade"]

                        auto = obter_pericias_automaticas(
                            classe, personalidades_escolhidas
                        )
                        pericias_dict = {p: 5 for p in (auto + pericias_livres)}

                        cursor.execute(
                            """
                            INSERT INTO fichas (
                                usuario_id, nome, classe, nivel, atributos_json, status_json,
                                personalidades_base_json, pericias_json,
                                personalidade_texto, aparencia, historia
                            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                            (
                                usuario_id,
                                nome,
                                classe,
                                1,
                                json.dumps(atributos, ensure_ascii=False),
                                json.dumps(status, ensure_ascii=False),
                                json.dumps(
                                    personalidades_escolhidas, ensure_ascii=False
                                ),
                                json.dumps(pericias_dict, ensure_ascii=False),
                                personalidade_texto,
                                aparencia,
                                historia,
                            ),
                        )
                        conn.commit()
                        iniciar_ficha()
                        return redirect(url_for("ver_fichas", email=email, criada=1))

    soma_total = sum(atributos.values())
    pontos_restantes = SOMA_ALVO - soma_total
    classe_escolhida = session.get("classe_escolhida")
    status_calculados = calcular_status(atributos, classe_escolhida)
    pericias_auto = obter_pericias_automaticas(
        classe_escolhida, session.get("personalidades_escolhidas", [])
    )
    todas_treinadas = pericias_auto + session.get("pericias_livres", [])

    return render_template(
        "ficha.html",
        info_atributos=INFO_ATRIBUTOS,
        atributos=atributos,
        soma_total=soma_total,
        pontos_restantes=pontos_restantes,
        etapa_classes_liberada=session.get("etapa_classes_liberada", False),
        classes=CLASSES,
        classe_escolhida=classe_escolhida,
        status=status_calculados,
        etapa_pericias_liberada=session.get("etapa_pericias_liberada", False),
        personalidades=PERSONALIDADES,
        personalidades_escolhidas=session.get("personalidades_escolhidas", []),
        todas_pericias=TODAS_PERICIAS,
        pericias_auto=pericias_auto,
        pericias_livres=session.get("pericias_livres", []),
        todas_treinadas=todas_treinadas,
        etapa_detalhes_liberada=session.get("etapa_detalhes_liberada", False),
        erro_salvar=erro_salvar,
        dados_form=dados_form,
    )


@app.route("/ver-fichas", methods=["GET", "POST"])
def ver_fichas():
    erro = None
    fichas_usuario = None
    email_buscado = request.args.get("email", "")
    criada = request.args.get("criada")

    if request.method == "POST":
        email_buscado = request.form.get("email", "").strip().lower()
        senha = request.form.get("senha", "")

        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, senha_hash FROM usuarios WHERE email = ?", (email_buscado,)
            )
            usuario = cursor.fetchone()

            if not usuario or not check_password_hash(usuario[1], senha):
                erro = "E-mail não encontrado ou senha incorreta."
            else:
                cursor.execute(
                    """
                    SELECT id, nome, classe, nivel, atributos_json, status_json,
                           personalidades_base_json, pericias_json,
                           personalidade_texto, aparencia, historia
                    FROM fichas WHERE usuario_id = ? ORDER BY id DESC
                """,
                    (usuario[0],),
                )
                linhas = cursor.fetchall()

                fichas_usuario = []
                for row in linhas:
                    fichas_usuario.append(
                        {
                            "id": row[0],
                            "nome": row[1],
                            "classe": row[2],
                            "nivel": row[3],
                            "atributos": json.loads(row[4]),
                            "status": json.loads(row[5]),
                            "personalidades_base": json.loads(row[6]),
                            "pericias": json.loads(row[7]),
                            "personalidade_texto": row[8],
                            "aparencia": row[9],
                            "historia": row[10],
                        }
                    )

    return render_template(
        "ver_fichas.html",
        erro=erro,
        fichas=fichas_usuario,
        email_buscado=email_buscado,
        criada=criada,
    )


@app.route("/ficha/<int:ficha_id>", methods=["GET", "POST"])
def abrir_ficha(ficha_id):
    resultado_dado = None
    mensagem_sucesso = None
    pericia_selecionada = ""
    modo_edicao = request.args.get("editar") == "1"

    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT id, usuario_id, nome, classe, nivel, atributos_json, status_json,
                   personalidades_base_json, pericias_json,
                   personalidade_texto, aparencia, historia
            FROM fichas WHERE id = ?
        """,
            (ficha_id,),
        )
        row = cursor.fetchone()

        if not row:
            return redirect(url_for("ver_fichas.html"))

        pericias_raw = json.loads(row[8])
        pericias_dict = (
            {p: 5 for p in pericias_raw}
            if isinstance(pericias_raw, list)
            else pericias_raw
        )

        status_dict = json.loads(row[6])
        status_dict.setdefault("saude_atual", status_dict["saude"])
        status_dict.setdefault("mental_atual", status_dict["mental"])
        status_dict.setdefault("habilidade_atual", status_dict["habilidade"])

        ficha_atual = {
            "id": row[0],
            "usuario_id": row[1],
            "nome": row[2],
            "classe": row[3],
            "nivel": row[4],
            "atributos": json.loads(row[5]),
            "status": status_dict,
            "personalidades_base": json.loads(row[7]),
            "pericias": pericias_dict,
            "personalidade_texto": row[9],
            "aparencia": row[10],
            "historia": row[11],
        }

        if request.method == "POST":
            acao = request.form.get("acao")

            if acao in ["subir_nivel", "descer_nivel"]:
                delta = 1 if acao == "subir_nivel" else -1
                novo_nivel = max(1, ficha_atual["nivel"] + delta)
                novo_status = calcular_status(
                    ficha_atual["atributos"], ficha_atual["classe"], novo_nivel
                )

                for chave in ["saude", "mental", "habilidade"]:
                    diff = novo_status[chave] - ficha_atual["status"][chave]
                    novo_status[f"{chave}_atual"] = max(
                        0, ficha_atual["status"][f"{chave}_atual"] + diff
                    )

                cursor.execute(
                    "UPDATE fichas SET nivel = ?, status_json = ? WHERE id = ?",
                    (novo_nivel, json.dumps(novo_status, ensure_ascii=False), ficha_id),
                )
                conn.commit()

                ficha_atual["nivel"] = novo_nivel
                ficha_atual["status"] = novo_status
                mensagem_sucesso = f"Nível atualizado para {novo_nivel}!"

            elif acao == "atualizar_barra":
                tipo = request.form.get("tipo_barra")
                operacao = request.form.get("operacao")
                st = ficha_atual["status"]

                if operacao == "delta_atual":
                    delta = int(request.form.get("delta", 0))
                    st[f"{tipo}_atual"] = max(0, st[f"{tipo}_atual"] + delta)
                elif operacao == "definir_valores":
                    novo_atual = int(
                        request.form.get("valor_atual", st[f"{tipo}_atual"])
                    )
                    novo_max = int(request.form.get("valor_max", st[tipo]))
                    st[f"{tipo}_atual"] = max(0, novo_atual)
                    st[tipo] = max(1, novo_max)

                cursor.execute(
                    "UPDATE fichas SET status_json = ? WHERE id = ?",
                    (json.dumps(st, ensure_ascii=False), ficha_id),
                )
                conn.commit()
                ficha_atual["status"] = st

            elif acao == "rolar_dado":
                attr_chave = request.form.get("atributo")
                pericia_selecionada = request.form.get("pericia_teste", "")
                atributos = ficha_atual["atributos"]

                valor_attr = atributos[attr_chave]
                if attr_chave == "forca" and ficha_atual["classe"] == "Lutadores":
                    valor_attr = ficha_atual["status"]["forca_final"]

                if valor_attr <= 0:
                    dados = [random.randint(1, 20), random.randint(1, 20)]
                    escolhido = min(dados)
                    regra = "Atributo 0: rolou 2d20 e pegou o PIOR"
                else:
                    dados = [random.randint(1, 20) for _ in range(valor_attr)]
                    escolhido = max(dados)
                    regra = f"Rolou {valor_attr}d20 e pegou o MELHOR"

                bonus = ficha_atual["pericias"].get(pericia_selecionada, 0)
                total = escolhido + bonus

                nome_bonito = dict((c, n) for c, n, _ in INFO_ATRIBUTOS).get(
                    attr_chave, attr_chave
                )
                resultado_dado = {
                    "atributo": nome_bonito,
                    "dados": dados,
                    "escolhido": escolhido,
                    "pericia": pericia_selecionada,
                    "bonus": bonus,
                    "total": total,
                    "regra": regra,
                }

            elif acao == "salvar_pericia_editada":
                modo_edicao = True
                nova_per = request.form.get("nova_pericia", "").strip()
                novo_bonus = int(request.form.get("novo_bonus", 5))
                if nova_per:
                    ficha_atual["pericias"][nova_per] = novo_bonus
                    cursor.execute(
                        "UPDATE fichas SET pericias_json = ? WHERE id = ?",
                        (
                            json.dumps(ficha_atual["pericias"], ensure_ascii=False),
                            ficha_id,
                        ),
                    )
                    conn.commit()
                    mensagem_sucesso = f"Perícia {nova_per} (+{novo_bonus}) salva!"

            elif acao == "remover_pericia":
                modo_edicao = True
                per_remover = request.form.get("pericia_remover")
                if per_remover in ficha_atual["pericias"]:
                    del ficha_atual["pericias"][per_remover]
                    cursor.execute(
                        "UPDATE fichas SET pericias_json = ? WHERE id = ?",
                        (
                            json.dumps(ficha_atual["pericias"], ensure_ascii=False),
                            ficha_id,
                        ),
                    )
                    conn.commit()
                    mensagem_sucesso = f"Perícia {per_remover} removida."

            elif acao == "editar_ficha":
                novo_nome = request.form.get("nome", "").strip()
                nova_pers = request.form.get("personalidade_texto", "").strip()
                nova_apar = request.form.get("aparencia", "").strip()
                nova_hist = request.form.get("historia", "").strip()

                novos_atributos = {
                    "forca": int(request.form.get("forca", 1)),
                    "resistencia": int(request.form.get("resistencia", 1)),
                    "velocidade": int(request.form.get("velocidade", 1)),
                    "inteligência": int(request.form.get("inteligência", 1)),
                    "sociabilidade": int(request.form.get("sociabilidade", 1)),
                    "conexao": int(request.form.get("conexao", 1)),
                }
                novo_status = calcular_status(
                    novos_atributos, ficha_atual["classe"], ficha_atual["nivel"]
                )
                novo_status["saude_atual"] = ficha_atual["status"]["saude_atual"]
                novo_status["mental_atual"] = ficha_atual["status"]["mental_atual"]
                novo_status["habilidade_atual"] = ficha_atual["status"][
                    "habilidade_atual"
                ]

                cursor.execute(
                    """
                    UPDATE fichas
                    SET nome = ?, atributos_json = ?, status_json = ?,
                        personalidade_texto = ?, aparencia = ?, historia = ?
                    WHERE id = ?
                """,
                    (
                        novo_nome,
                        json.dumps(novos_atributos, ensure_ascii=False),
                        json.dumps(novo_status, ensure_ascii=False),
                        nova_pers,
                        nova_apar,
                        nova_hist,
                        ficha_id,
                    ),
                )
                conn.commit()

                ficha_atual["nome"] = novo_nome
                ficha_atual["atributos"] = novos_atributos
                ficha_atual["status"] = novo_status
                ficha_atual["personalidade_texto"] = nova_pers
                ficha_atual["aparencia"] = nova_apar
                ficha_atual["historia"] = nova_hist
                modo_edicao = False
                mensagem_sucesso = "Alterações salvas com sucesso!"

    return render_template(
        "abrir_ficha.html",
        f=ficha_atual,
        info_atributos=INFO_ATRIBUTOS,
        todas_pericias=TODAS_PERICIAS,
        resultado_dado=resultado_dado,
        pericia_selecionada=pericia_selecionada,
        modo_edicao=modo_edicao,
        mensagem_sucesso=mensagem_sucesso,
    )


iniciar_banco()

if __name__ == "__main__":
    app.run(debug=True)
