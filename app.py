from flask import Flask, render_template, request, redirect, send_file
import sqlite3
import pandas as pd

app = Flask(__name__)

def conectar():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn


def criar_banco():

    conn = conectar()
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS colaboradores (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT,
        endereco TEXT,
        bairro TEXT,
        cep TEXT,
        cidade TEXT,
        naturalidade TEXT,
        data_nascimento TEXT,
        telefone TEXT,
        cor TEXT,
        escolaridade TEXT,
        funcao TEXT,
        salario TEXT,
        nome_mae TEXT,
        nome_pai TEXT,
        admissao TEXT,
        data_exame TEXT,
        cpf TEXT,
        rg TEXT,
        titulo TEXT,
        reservista TEXT,
        cnh TEXT,
        pis TEXT,
        conta_banco TEXT
    )
    """)

    # adicionar colunas novas se não existirem

    try:
        c.execute("ALTER TABLE colaboradores ADD COLUMN banco TEXT")
    except:
        pass

    try:
        c.execute("ALTER TABLE colaboradores ADD COLUMN agencia TEXT")
    except:
        pass

    try:
        c.execute("ALTER TABLE colaboradores ADD COLUMN conta TEXT")
    except:
        pass

    try:
        c.execute("ALTER TABLE colaboradores ADD COLUMN tipo_conta TEXT")
    except:
        pass

    try:
        c.execute("ALTER TABLE colaboradores ADD COLUMN status TEXT")
    except:
        pass

    try:
        c.execute("ALTER TABLE colaboradores ADD COLUMN dependente_nome TEXT")
    except:
        pass

    try:
        c.execute("ALTER TABLE colaboradores ADD COLUMN dependente_cpf TEXT")
    except:
        pass

    try:
        c.execute("ALTER TABLE colaboradores ADD COLUMN dependente_mae TEXT")
    except:
        pass

    try:
        c.execute("ALTER TABLE colaboradores ADD COLUMN dependente_naturalidade TEXT")
    except:
        pass


    conn.commit()
    conn.close()

try:
    c.execute("ALTER TABLE colaboradores ADD COLUMN status_contato TEXT")
except:
    pass

try:
    c.execute("ALTER TABLE colaboradores ADD COLUMN data_contato TEXT")
except:
    pass

try:
    c.execute("ALTER TABLE colaboradores ADD COLUMN observacao_contato TEXT")
except:
    pass

try:
    c.execute("ALTER TABLE colaboradores ADD COLUMN proximo_contato TEXT")
except:
    pass

try:
    c.execute("ALTER TABLE colaboradores ADD COLUMN indicado TEXT")
except:
    pass

try:
    c.execute("ALTER TABLE colaboradores ADD COLUMN chegada TEXT")
except:
    pass

try:
    c.execute("ALTER TABLE colaboradores ADD COLUMN indicado TEXT")
except:
    pass

try:
    c.execute("ALTER TABLE colaboradores ADD COLUMN chegada TEXT")
except:
    pass

try:
    c.execute("ALTER TABLE colaboradores ADD COLUMN data_admissao TEXT")
except:
    pass
    
# DASHBOARD

@app.route("/")
def dashboard():

    conn = conectar()

    # ===============================
    # TOTAIS
    # ===============================

    total_colaboradores = conn.execute("""
        SELECT COUNT(*) 
        FROM colaboradores 
        WHERE status IS NULL 
        OR status != 'Contatado'
    """).fetchone()[0]

    total_admitidos = conn.execute("""
        SELECT COUNT(*) 
        FROM colaboradores 
        WHERE status = 'Admitido'
    """).fetchone()[0]

    total_nao_admitidos = conn.execute("""
        SELECT COUNT(*) 
        FROM colaboradores 
        WHERE status = 'Não Admitido'
        OR status = 'Nao Admitido'
    """).fetchone()[0]

    total_contatos = conn.execute("""
        SELECT COUNT(*) 
        FROM colaboradores 
        WHERE status = 'Contatado'
    """).fetchone()[0]

    total_retornos = conn.execute("""
        SELECT COUNT(*) 
        FROM colaboradores 
        WHERE status = 'Retorno'
    """).fetchone()[0]

    # ===============================
    # FUNÇÕES DOS ADMITIDOS
    # ===============================

    dados = conn.execute("""
        SELECT 
            COALESCE(NULLIF(TRIM(funcao), ''), 'Sem função') AS funcao,
            COUNT(*) AS total
        FROM colaboradores
        WHERE status = 'Admitido'
        GROUP BY COALESCE(NULLIF(TRIM(funcao), ''), 'Sem função')
        ORDER BY total DESC
    """).fetchall()

    funcoes = [d["funcao"] for d in dados]
    quantidades = [d["total"] for d in dados]

    # ===============================
    # FUNÇÕES DOS NÃO ADMITIDOS
    # ===============================

    dados_nao = conn.execute("""
        SELECT 
            COALESCE(NULLIF(TRIM(funcao), ''), 'Sem função') AS funcao,
            COUNT(*) AS total
        FROM colaboradores
        WHERE status = 'Não Admitido'
        OR status = 'Nao Admitido'
        GROUP BY COALESCE(NULLIF(TRIM(funcao), ''), 'Sem função')
        ORDER BY total DESC
    """).fetchall()

    funcoes_nao = [d["funcao"] for d in dados_nao]
    quantidades_nao = [d["total"] for d in dados_nao]

    # ===============================
    # LINHA DO TEMPO
    # ===============================

    timeline = conn.execute("""
        SELECT 
            strftime('%m', data_admissao) AS mes,
            COUNT(*) AS total
        FROM colaboradores
        WHERE status = 'Admitido'
        AND data_admissao IS NOT NULL
        AND data_admissao != ''
        GROUP BY strftime('%m', data_admissao)
        ORDER BY strftime('%m', data_admissao)
    """).fetchall()

    conn.close()

    # ===============================
    # MESES
    # ===============================

    meses_nomes = [
        "Jan", "Fev", "Mar", "Abr", "Mai", "Jun",
        "Jul", "Ago", "Set", "Out", "Nov", "Dez"
    ]

    meses = []
    admissoes_mes = []

    for item in timeline:
        mes = item["mes"]
        qtd = item["total"]

        if mes:
            meses.append(meses_nomes[int(mes) - 1])
            admissoes_mes.append(qtd)

    # ===============================
    # DEBUG NO TERMINAL
    # ===============================

    print("TOTAL COLABORADORES:", total_colaboradores)
    print("ADMITIDOS:", total_admitidos)
    print("NÃO ADMITIDOS:", total_nao_admitidos)
    print("CONTATOS:", total_contatos)
    print("RETORNOS:", total_retornos)
    print("FUNÇÕES:", funcoes)
    print("QUANTIDADES:", quantidades)

    # ===============================
    # RENDER
    # ===============================

    return render_template(
        "dashboard.html",
        funcoes=funcoes,
        quantidades=quantidades,
        funcoes_nao=funcoes_nao,
        quantidades_nao=quantidades_nao,
        total_colaboradores=total_colaboradores,
        total_admitidos=total_admitidos,
        total_nao_admitidos=total_nao_admitidos,
        total_contatos=total_contatos,
        total_retornos=total_retornos,
        meses=meses,
        admissoes_mes=admissoes_mes
    )

@app.route("/excluir_varios", methods=["POST"])
def excluir_varios():

    ids = request.form.getlist("selecionados")

    if ids:
        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()

        for id in ids:
            cursor.execute("DELETE FROM colaboradores WHERE id = ?", (id,))

        conn.commit()
        conn.close()

    return redirect("/colaboradores")


@app.route("/admitir_varios", methods=["POST"])
def admitir_varios():

    ids = request.form.getlist("selecionados")

    if ids:
        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()

        for id in ids:
            cursor.execute(
                "UPDATE colaboradores SET status = 'Admitido' WHERE id = ?", 
                (id,)
            )

        conn.commit()
        conn.close()

    return redirect("/colaboradores")

@app.route("/nao_admitir_varios", methods=["POST"])
def nao_admitir_varios():

    ids = request.form.getlist("selecionados")

    if ids:
        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()

        for id in ids:
            cursor.execute(
                "UPDATE colaboradores SET status = 'Não Admitido', data_admissao = NULL WHERE id = ?",
                (id,)
            )

        conn.commit()
        conn.close()

    return redirect("/colaboradores")

@app.route("/atualizar_contato/<int:id>", methods=["POST"])
def atualizar_contato(id):

    status_contato = request.form["status_contato"]
    data_contato = request.form["data_contato"]
    observacao = request.form["observacao_contato"]
    proximo = request.form["proximo_contato"]

    conn = conectar()

    conn.execute("""
        UPDATE colaboradores
        SET status_contato = ?, data_contato = ?, observacao_contato = ?, proximo_contato = ?
        WHERE id = ?
    """,(status_contato, data_contato, observacao, proximo, id))

    conn.commit()
    conn.close()

    return redirect("/colaboradores")

@app.route("/cadastrar_contato")
def cadastrar_contato():
    return render_template("cadastrar_contato.html")

@app.route("/salvar_contato", methods=["POST"])
def salvar_contato():

    nome = request.form["nome"]
    telefone = request.form["telefone"]
    funcao = request.form["funcao"]

    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO colaboradores (nome, telefone, funcao, status)
    VALUES (?, ?, ?, 'Novo')
    """,(nome, telefone, funcao))

    conn.commit()
    conn.close()

    return redirect("/colaboradores")

    import pandas as pd

import pandas as pd

@app.route("/importar_excel", methods=["POST"])
def importar_excel_novo():

    arquivo = request.files["arquivo"]
    df = pd.read_excel(arquivo)

    df.columns = df.columns.str.strip().str.lower()

    # 🔥 limpar dados (EVITA ERRO TAMBÉM)
    df = df.where(pd.notnull(df), None)

    with sqlite3.connect("database.db", timeout=10) as conn:
        cursor = conn.cursor()

        for _, row in df.iterrows():

            cursor.execute("""
            INSERT INTO colaboradores (
            nome,cpf,funcao,cidade,status
            )
            VALUES (?,?,?,?,?)
            """,(
                str(row.get("nome")) if row.get("nome") else None,
                str(row.get("cpf")) if row.get("cpf") else None,
                str(row.get("funcao")) if row.get("funcao") else None,
                str(row.get("cidade")) if row.get("cidade") else None,
                "Não Admitido"
            ))

    return redirect("/colaboradores")

@app.route("/colaboradores/<funcao>")
def colaboradores_por_funcao(funcao):

    funcao = funcao.strip()

    conn = conectar()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM colaboradores WHERE funcao = ?",
        (funcao,)
    )

    colaboradores = cursor.fetchall()

    conn.close()

    return render_template("colaboradores.html", colaboradores=colaboradores)
    
@app.route("/retornos")
def retornos():

    conn = conectar()
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, nome, telefone, funcao, status
        FROM colaboradores
        WHERE status = 'Retorno'
        ORDER BY nome
    """)

    colaboradores = cursor.fetchall()

    conn.close()

    return render_template(
        "retornos.html",
        colaboradores=colaboradores
    )

@app.route("/atualizar_status/<int:id>", methods=["POST"])
def atualizar_status(id):

    status = request.form["status"]

    # corrigir status
    if status == "Confirmou":
        status = "Retorno"

    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE colaboradores
        SET status = ?
        WHERE id = ?
    """, (status, id))

    conn.commit()
    conn.close()

    return redirect("/contatados")
    
@app.route("/contatados")
def contatados():

    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT * FROM colaboradores
    WHERE status = 'Contatado'
    """)

    colaboradores = cursor.fetchall()

    conn.close()

    return render_template(
        "contatados.html",
        colaboradores=colaboradores
    )

@app.route("/cadastrar", methods=["GET","POST"]) 
def cadastrar():

    if request.method == "POST":

        dados = (

            request.form["nome"],
            request.form["endereco"],
            request.form["bairro"],
            request.form["cep"],
            request.form["cidade"],
            request.form["naturalidade"],
            request.form["data_nascimento"],
            request.form["telefone"],
            request.form["cor"],
            request.form["escolaridade"],
            request.form["funcao"],
            request.form["salario"],
            request.form["nome_mae"],
            request.form["nome_pai"],
            request.form["admissao"],
            request.form["data_exame"],
            request.form["cpf"],
            request.form["rg"],
            request.form["titulo"],
            request.form["reservista"],
            request.form["cnh"],
            request.form["pis"],

            # DADOS BANCÁRIOS
            request.form["banco"],
            request.form["agencia"],
            request.form["conta"],
            request.form["tipo_conta"],

            "Não Admitido",

            request.form["dependente_nome"],
            request.form["dependente_cpf"],
            request.form["dependente_mae"],
            request.form.get("dependente_naturalidade","")

        )

        conn = conectar()

        conn.execute("""
        INSERT INTO colaboradores (

        nome,endereco,bairro,cep,cidade,naturalidade,data_nascimento,telefone,cor,
        escolaridade,funcao,salario,nome_mae,nome_pai,admissao,data_exame,cpf,rg,
        titulo,reservista,cnh,pis,

        banco,agencia,conta,tipo_conta,

        status,

        dependente_nome,dependente_cpf,dependente_mae,dependente_naturalidade

        )

        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """, dados)

        conn.commit()
        conn.close()

        return redirect("/colaboradores")

    return render_template("cadastrar.html")
# EXPORTAR EXCEL

from datetime import datetime
from io import BytesIO

@app.route("/exportar_excel")
def exportar_excel():

    conn = conectar()

    busca = request.args.get("busca", "")
    funcao = request.args.get("funcao", "")

    query = """
    SELECT 
        nome,
        cpf,
        telefone,
        funcao,
        cidade,
        status,
        data_admissao
    FROM colaboradores
    WHERE status != 'Contatado'
    """

    params = []

    if busca:
        query += " AND nome LIKE ?"
        params.append(f"%{busca}%")

    if funcao:
        query += " AND funcao = ?"
        params.append(funcao)

    df = pd.read_sql_query(query, conn, params=params)

    # nomes bonitos no Excel
    df.columns = [
        "Nome",
        "CPF",
        "Telefone",
        "Função",
        "Cidade",
        "Status",
        "Data Admissão"
    ]

    # gerar em memória (melhor que salvar arquivo)
    output = BytesIO()
    df.to_excel(output, index=False, engine='openpyxl')
    output.seek(0)

    conn.close()

    nome_arquivo = f"colaboradores_{datetime.now().strftime('%d-%m-%Y')}.xlsx"

    return send_file(output, download_name=nome_arquivo, as_attachment=True)
    
# IMPORTAR EXCEL

@app.route("/importar_excel", methods=["POST"])
def importar_excel():

    arquivo = request.files["arquivo"]

    df = pd.read_excel(arquivo)

    df.columns = df.columns.str.strip().str.lower()

    conn = conectar()
    cursor = conn.cursor()

    for _, row in df.iterrows():

        cursor.execute("""

        INSERT INTO colaboradores (
        nome,cpf,funcao,cidade,status
        )

        VALUES (?,?,?,?,?)

        """,(

            row.get("nome",""),
            str(row.get("cpf","")),
            row.get("funcao",""),
            row.get("cidade",""),
            "Não Admitido"

        ))

    conn.commit()
    conn.close()

    return redirect("/colaboradores")

@app.route("/excluir/<int:id>")
def excluir(id):

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("DELETE FROM colaboradores WHERE id=?", (id,))
    conn.commit()

    conn.close()

    return redirect("/colaboradores")

@app.route("/editar/<int:id>", methods=["GET","POST"])
def editar(id):

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    if request.method == "POST":

        nome = request.form["nome"]
        endereco = request.form["endereco"]
        bairro = request.form["bairro"]
        cep = request.form["cep"]
        cidade = request.form["cidade"]
        naturalidade = request.form["naturalidade"]
        data_nascimento = request.form["data_nascimento"]
        telefone = request.form["telefone"]
        cor = request.form["cor"]
        escolaridade = request.form["escolaridade"]
        funcao = request.form["funcao"]
        salario = request.form["salario"]
        nome_mae = request.form["nome_mae"]
        nome_pai = request.form["nome_pai"]
        admissao = request.form["admissao"]
        data_exame = request.form["data_exame"]
        cpf = request.form["cpf"]
        rg = request.form["rg"]
        titulo = request.form["titulo"]
        reservista = request.form["reservista"]
        cnh = request.form["cnh"]
        pis = request.form["pis"]

        # DADOS BANCÁRIOS
        banco = request.form["banco"]
        agencia = request.form["agencia"]
        conta = request.form["conta"]
        tipo_conta = request.form["tipo_conta"]

        status = request.form["status"]

        dependente_nome = request.form["dependente_nome"]
        dependente_cpf = request.form["dependente_cpf"]
        dependente_mae = request.form["dependente_mae"]
        dependente_naturalidade = request.form["dependente_naturalidade"]

        cursor.execute("""
        UPDATE colaboradores SET
        nome=?,
        endereco=?,
        bairro=?,
        cep=?,
        cidade=?,
        naturalidade=?,
        data_nascimento=?,
        telefone=?,
        cor=?,
        escolaridade=?,
        funcao=?,
        salario=?,
        nome_mae=?,
        nome_pai=?,
        admissao=?,
        data_exame=?,
        cpf=?,
        rg=?,
        titulo=?,
        reservista=?,
        cnh=?,
        pis=?,
        banco=?,
        agencia=?,
        conta=?,
        tipo_conta=?,
        status=?,
        dependente_nome=?,
        dependente_cpf=?,
        dependente_mae=?,
        dependente_naturalidade=?
        WHERE id=?
        """,(
        nome,endereco,bairro,cep,cidade,naturalidade,data_nascimento,
        telefone,cor,escolaridade,funcao,salario,nome_mae,nome_pai,
        admissao,data_exame,cpf,rg,titulo,reservista,cnh,pis,
        banco,agencia,conta,tipo_conta,status,
        dependente_nome,dependente_cpf,dependente_mae,
        dependente_naturalidade,id
        ))

        conn.commit()
        conn.close()

        return redirect("/colaboradores")

    cursor.execute("SELECT * FROM colaboradores WHERE id=?", (id,))
    colaborador = cursor.fetchone()

    conn.close()

    return render_template("editar.html", colaborador=colaborador)
    
# ADMITIR

@app.route("/admitir/<int:id>")
def admitir(id):

    conn = conectar()

    conn.execute("""
        UPDATE colaboradores
        SET status='Admitido',
        data_admissao = date('now')
        WHERE id=?
    """, (id,))

    conn.commit()
    conn.close()

    return redirect("/colaboradores")
# NÃO ADMITIR

@app.route("/nao_admitir/<int:id>")
def nao_admitir(id):

    conn = conectar()

    conn.execute("""
        UPDATE colaboradores
        SET status='Não Admitido',
        data_admissao = NULL
        WHERE id=?
    """, (id,))

    conn.commit()
    conn.close()

    return redirect("/colaboradores")
# LISTA

@app.route("/colaboradores")
def colaboradores():

    conn = conectar()
    cursor = conn.cursor()

    busca = request.args.get("busca", "")
    funcao = request.args.get("funcao", "")

    # NÃO mostrar contatados
    query = "SELECT * FROM colaboradores WHERE status != 'Contatado'"
    params = []

    # filtro por nome
    if busca:
        query += " AND nome LIKE ?"
        params.append("%" + busca + "%")

    # filtro por função
    if funcao:
        query += " AND funcao = ?"
        params.append(funcao)

    cursor.execute(query, params)
    colaboradores = cursor.fetchall()

    # pegar lista de funções para o select (sem contatados)
    cursor.execute("""
        SELECT DISTINCT funcao
        FROM colaboradores
        WHERE funcao IS NOT NULL
        AND status != 'Contatado'
        ORDER BY funcao
    """)

    funcoes = [f[0] for f in cursor.fetchall()]

    conn.close()

    return render_template(
        "colaboradores.html",
        colaboradores=colaboradores,
        busca=busca,
        funcao=funcao,
        funcoes=funcoes
    )

# PRÉ ADMISSÃO

@app.route("/pre_admissao", methods=["GET","POST"])
def pre_admissao():

    if request.method == "POST":

        dados = (

            request.form["nome"],
            request.form["cpf"],
            request.form["telefone"],
            request.form["endereco"],
            request.form["cidade"],
            request.form["funcao"],
            "Não Admitido"

        )

        conn = conectar()

        conn.execute("""

        INSERT INTO colaboradores (
        nome,cpf,telefone,endereco,cidade,funcao,status
        )

        VALUES (?,?,?,?,?,?,?)

        """, dados)

        conn.commit()
        conn.close()

        return redirect("/colaboradores")

    return render_template("pre_admissao.html")

conn = sqlite3.connect("database.db")
cursor = conn.cursor()

cursor.execute("""
UPDATE colaboradores
SET status = 'Não Admitido'
WHERE status = 'Nao Admitido'
""")

conn.commit()
conn.close()

if __name__ == "__main__":

    criar_banco()
    app.run(debug=True)