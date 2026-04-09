import os
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv

load_dotenv()

bronze = os.getenv('bronze')
origem=os.getenv('origem')

#conectar ao banco de dados
def connect_to_database(database=None):
    try:
        connection = mysql.connector.connect(
            host=os.getenv('DB_HOST'),  
            user=os.getenv('DB_USER'),
            password=os.getenv('DB_PASS')
        )
        if connection.is_connected():
            print(f"✅ Connected to the database")
            return connection
    except Error as e:
        print(f"Error while connecting to MySQL: {e}")
        return None
    
# pegar os nomes das colunas de uma tabela específica
def get_columns(conn, table, database):
    cursor = conn.cursor()

    try:
        query = """
        SELECT 
            COLUMN_NAME
        FROM 
            INFORMATION_SCHEMA.COLUMNS
        WHERE TABLE_SCHEMA = %s
        AND TABLE_NAME = %s
        """

        cursor.execute(query, (database, table))
        return [row[0] for row in cursor.fetchall()]

    finally:
        cursor.close()


def executar_query(conn, query, database, params=None, fetch=False):
    cursor = conn.cursor()

    try:
        if database:
            cursor.execute(f"USE {database}")

        cursor.execute(query, params or ())

        if fetch:
            return cursor.fetchall()

        conn.commit()

    except Exception as e:
        conn.rollback()
        print(f"Erro: {e}")

    finally:
        cursor.close()


def execute_insert(conn, query, database, params):
    cursor = conn.cursor()

    try:
        if database:
            cursor.execute(f"USE {database}")

        cursor.executemany(query, params)
        conn.commit()
        print(f"Linhas inseridas: {cursor.rowcount}")
    except Exception as e:
        conn.rollback()
        print(f"Erro: {e}")

    finally:
        cursor.close()


conn= connect_to_database(origem)# conectar no banco de origem 


tb_vendas = executar_query(
    conn,
    """
    SELECT 
        venda_id, 
        cliente_id,
        vendedor_id,
        loja_id, 
        data_venda,
        status,
        canal,
        total_venda 
    FROM 
        vendas """,
    database=origem,
    fetch=True
)

# criar tabela de vendas no banco bronze
executar_query(
    conn,
    """CREATE TABLE IF NOT EXISTS vendas (
        venda_id INT PRIMARY KEY,
        cliente_id INT,
        vendedor_id INT,
        loja_id INT,
        data_venda DATE,
        status VARCHAR(50),
        canal VARCHAR(50),
        total_venda DECIMAL(10, 2)
    )""",
    database=bronze
)

# inserir os dados da tabela de vendas do banco origem para o banco bronze

insert_vendas = """
INSERT IGNORE INTO vendas (
        venda_id,   
        cliente_id,
        vendedor_id,
        loja_id,
        data_venda,
        status,
        canal,
        total_venda
) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)"""   
 
execute_insert(conn,insert_vendas, database=bronze,params=tb_vendas)

#######################################################

#Clientes

#cclientes=get_columns(conn, 'clientes', origem) # Pegar nome das colunas da tabela clientes do banco origem

#for cliente in cclientes:
#    print(cliente)

tb_clientes = executar_query(
    conn,
    """
    SELECT 
        cliente_id,
        nome,
        cpf,
        telefone,
        email,
        cidade,
        estado,
        criado_em
    FROM 
        clientes """,
    database=origem,
    fetch=True
)



# criar tabela de vendas no banco bronze
executar_query(
    conn,
    """CREATE TABLE IF NOT EXISTS clientes (
        cliente_id INT PRIMARY KEY,
        nome VARCHAR(100),
        cpf VARCHAR(14),
        telefone VARCHAR(20),
        email VARCHAR(100),
        cidade VARCHAR(100),
        estado VARCHAR(100),
        criado_em TIMESTAMP
    )""",
    database=bronze
)


insert_clientes= """INSERT IGNORE INTO clientes (
    cliente_id,
    nome,
    cpf,
    telefone,
    email,
    cidade,
    estado,
    criado_em
) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)"""

execute_insert(conn,insert_clientes, database=bronze,params=tb_clientes)

