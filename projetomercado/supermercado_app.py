import mysql.connector
from datetime import date

DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'SUA_SENHA_AQUI',
    'database': 'SupermercadoDB'
}
DB_NAME = 'SupermercadoDB'

def conectar(com_db=True):
    config = DB_CONFIG.copy()
    if not com_db:
        del config['database'] 
    
    try:
        conexao = mysql.connector.connect(**config)
        return conexao
    except mysql.connector.Error as err:
        print(f"Erro ao conectar ao MySQL: {err}")
        return None

def executar_query(query, dados=None, commit=False, fetch=False):
    conexao = conectar(com_db=True)
    if conexao is None:
        return [] if fetch else False

    cursor = conexao.cursor()
    try:
        cursor.execute(query, dados)
        if commit:
            conexao.commit()
            return cursor.lastrowid
        if fetch:
            return cursor.fetchall()
        return True
    except mysql.connector.Error as err:
        print(f"Erro ao executar a query: {err}")
        conexao.rollback()
        return [] if fetch else False
    finally:
        cursor.close()
        conexao.close()

def criar_database_e_tabelas():
    conexao = conectar(com_db=False)
    if conexao is None:
        return

    cursor = conexao.cursor()

    try:
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}")
        conexao.database = DB_NAME
        print(f" Banco de dados '{DB_NAME}' verificado/criado.")
    
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS PRODUTO (
                id_produto INT AUTO_INCREMENT PRIMARY KEY,
                nome VARCHAR(100) NOT NULL,
                preco DECIMAL(10, 2) NOT NULL,
                estoque INT NOT NULL
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS FUNCIONARIO (
                id_funcionario INT AUTO_INCREMENT PRIMARY KEY,
                nome VARCHAR(100) NOT NULL,
                cargo VARCHAR(50) NOT NULL,
                salario DECIMAL(10, 2) NOT NULL,
                data_admissao DATE NOT NULL
            )
        """)
        conexao.commit()
        print(" Tabelas PRODUTO e FUNCIONARIO verificadas/criadas.")

    except mysql.connector.Error as err:
        print(f" Erro na criação inicial do DB ou Tabelas: {err}")
    finally:
        cursor.close()
        conexao.close()


def cadastrar_produto():
    print("\n--- CADASTRO DE PRODUTO ---")
    nome = input("Nome do Produto: ")
    try:
        preco = float(input("Preço Unitário: "))
        estoque = int(input("Quantidade em Estoque: "))
    except ValueError:
        print(" Erro: Preço e Estoque devem ser números válidos.")
        return

    query = "INSERT INTO PRODUTO (nome, preco, estoque) VALUES (%s, %s, %s)"
    dados = (nome, preco, estoque)
    
    if executar_query(query, dados, commit=True):
        print(f" Produto '{nome}' cadastrado com sucesso!")
    else:
        print(" Falha ao cadastrar produto.")

def listar_produtos():
    query = "SELECT id_produto, nome, preco, estoque FROM PRODUTO"
    produtos = executar_query(query, fetch=True)
    
    print("\n--- LISTA DE PRODUTOS ---")
    if not produtos:
        print("Nenhum produto encontrado.")
        return

    print(f"{'ID':<4} | {'Nome':<30} | {'Preço':<10} | {'Estoque':<8}")
    print("-" * 55)
    for id, nome, preco, estoque in produtos:
        print(f"{id:<4} | {nome:<30} | R$ {preco:<7.2f} | {estoque:<8}")

def atualizar_produto():
    listar_produtos()
    print("\n--- ATUALIZAR PRODUTO ---")
    
    try:
        produto_id = int(input("Informe o ID do produto a ser atualizado: "))
        novo_preco = float(input("Novo Preço Unitário: "))
        novo_estoque = int(input("Novo Estoque: "))
    except ValueError:
        print(" Entrada inválida para ID, Preço ou Estoque.")
        return

    query = "UPDATE PRODUTO SET preco = %s, estoque = %s WHERE id_produto = %s"
    dados = (novo_preco, novo_estoque, produto_id)

    if executar_query(query, dados, commit=True):
        print(f" Produto ID {produto_id} atualizado com sucesso!")
    else:
        print(" Falha ao atualizar produto.")

def deletar_produto():
    listar_produtos()
    print("\n--- DELETAR PRODUTO ---")
    try:
        produto_id = int(input("Informe o ID do produto a ser deletado: "))
    except ValueError:
        print(" ID inválido.")
        return
    
    confirmacao = input(f"Tem certeza que deseja deletar o Produto ID {produto_id}? (S/N): ").upper()
    if confirmacao != 'S':
        print("Operação cancelada.")
        return

    query = "DELETE FROM PRODUTO WHERE id_produto = %s"
    dados = (produto_id,)
    
    if executar_query(query, dados, commit=True):
        print(f" Produto ID {produto_id} deletado com sucesso!")
    else:
        print(" Falha ao deletar produto.")


def cadastrar_funcionario():
    print("\n--- CADASTRO DE FUNCIONÁRIO ---")
    nome = input("Nome do Funcionário: ")
    cargo = input("Cargo: ")
    try:
        salario = float(input("Salário: "))
        data_admissao = date.today() 
    except ValueError:
        print(" Erro: Salário deve ser um número válido.")
        return

    query = "INSERT INTO FUNCIONARIO (nome, cargo, salario, data_admissao) VALUES (%s, %s, %s, %s)"
    dados = (nome, cargo, salario, data_admissao)
    
    if executar_query(query, dados, commit=True):
        print(f" Funcionário '{nome}' cadastrado com sucesso!")
    else:
        print(" Falha ao cadastrar funcionário.")

def listar_funcionarios():
    query = "SELECT id_funcionario, nome, cargo, salario, data_admissao FROM FUNCIONARIO"
    funcionarios = executar_query(query, fetch=True)
    
    print("\n--- LISTA DE FUNCIONÁRIOS ---")
    if not funcionarios:
        print("Nenhum funcionário encontrado.")
        return

    print(f"{'ID':<4} | {'Nome':<30} | {'Cargo':<20} | {'Salário':<10} | {'Admissão':<10}")
    print("-" * 78)
    for id, nome, cargo, salario, data_admissao in funcionarios:
        data_str = data_admissao.strftime('%d/%m/%Y')
        print(f"{id:<4} | {nome:<30} | {cargo:<20} | R$ {salario:<7.2f} | {data_str:<10}")

def atualizar_funcionario():
    listar_funcionarios()
    print("\n--- ATUALIZAR FUNCIONÁRIO ---")
    
    try:
        func_id = int(input("Informe o ID do funcionário a ser atualizado: "))
        novo_cargo = input("Novo Cargo: ")
        novo_salario = float(input("Novo Salário: "))
    except ValueError:
        print(" Entrada inválida para ID ou Salário.")
        return

    query = "UPDATE FUNCIONARIO SET cargo = %s, salario = %s WHERE id_funcionario = %s"
    dados = (novo_cargo, novo_salario, func_id)

    if executar_query(query, dados, commit=True):
        print(f" Funcionário ID {func_id} atualizado com sucesso!")
    else:
        print(" Falha ao atualizar funcionário.")

def deletar_funcionario():
    listar_funcionarios()
    print("\n--- DELETAR FUNCIONÁRIO ---")
    try:
        func_id = int(input("Informe o ID do funcionário a ser deletado: "))
    except ValueError:
        print(" ID inválido.")
        return
    
    confirmacao = input(f"Tem certeza que deseja deletar o Funcionário ID {func_id}? (S/N): ").upper()
    if confirmacao != 'S':
        print("Operação cancelada.")
        return

    query = "DELETE FROM FUNCIONARIO WHERE id_funcionario = %s"
    dados = (func_id,)
    
    if executar_query(query, dados, commit=True):
        print(f" Funcionário ID {func_id} deletado com sucesso!")
    else:
        print(" Falha ao deletar funcionário.")


def menu_produtos():
    while True:
        print("\n--- GERENCIAMENTO DE PRODUTOS ---")
        print("1. Cadastrar Produto")
        print("2. Listar Produtos")
        print("3. Atualizar Produto")
        print("4. Deletar Produto")
        print("5. Voltar ao Menu Principal")
        
        opcao = input("Escolha uma opção: ")
        
        if opcao == '1':
            cadastrar_produto()
        elif opcao == '2':
            listar_produtos()
        elif opcao == '3':
            atualizar_produto()
        elif opcao == '4':
            deletar_produto()
        elif opcao == '5':
            break
        else:
            print("Opção inválida.")

def menu_funcionarios():
    while True:
        print("\n--- GERENCIAMENTO DE FUNCIONÁRIOS ---")
        print("1. Cadastrar Funcionário")
        print("2. Listar Funcionários")
        print("3. Atualizar Funcionário")
        print("4. Deletar Funcionário")
        print("5. Voltar ao Menu Principal")
        
        opcao = input("Escolha uma opção: ")
        
        if opcao == '1':
            cadastrar_funcionario()
        elif opcao == '2':
            listar_funcionarios()
        elif opcao == '3':
            atualizar_funcionario()
        elif opcao == '4':
            deletar_funcionario()
        elif opcao == '5':
            break
        else:
            print("Opção inválida.")

def menu_principal():
    while True:
        print("\n==================================")
        print("  SISTEMA DE SUPERMERCADO - CRUD")
        print("==================================")
        print("1. Gerenciar Produtos")
        print("2. Gerenciar Funcionários")
        print("3. Sair")
        print("----------------------------------")
        
        try:
            opcao_principal = input("Escolha uma opção: ")
        except EOFError:
            break

        if opcao_principal == '1':
            menu_produtos()
        elif opcao_principal == '2':
            menu_funcionarios()
        elif opcao_principal == '3':
            print("\nSaindo do sistema. Até mais! 👋")
            break
        else:
            print("Opção inválida. Tente novamente.")
            
if __name__ == "__main__":
    
    criar_database_e_tabelas() 
    
    menu_principal()