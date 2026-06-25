import sqlite3

conn = sqlite3.connect("database.db")
cursor = conn.cursor()

cursor.execute("ALTER TABLE colaboradores ADD COLUMN banco TEXT")
cursor.execute("ALTER TABLE colaboradores ADD COLUMN agencia TEXT")
cursor.execute("ALTER TABLE colaboradores ADD COLUMN conta TEXT")
cursor.execute("ALTER TABLE colaboradores ADD COLUMN tipo_conta TEXT")

conn.commit()
conn.close()

print("Banco atualizado com sucesso!")