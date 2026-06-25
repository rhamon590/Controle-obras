import sqlite3

conn = sqlite3.connect("banco.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS colaboradores (

id INTEGER PRIMARY KEY AUTOINCREMENT,
nome TEXT,
cpf TEXT,
cidade TEXT,
funcao TEXT,
admissao TEXT,
status TEXT

)
""")

conn.commit()
conn.close()

print("Tabela criada com sucesso!")