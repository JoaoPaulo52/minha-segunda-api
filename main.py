from flask import Flask, jsonify, request
import os
from models import db, Tarefas, Alunos
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

#app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///tarefas.db'
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

with app.app_context():
    db.create_all()


#Criar a Classe Alunos no models.py. Depois:

#1) Criar rotas GET para alunos
#2) Criar rotas GET para alunos específicos (por ID)
#3) Criar rota POST para alunos
#4) Criar rota PUT para alunos
#5) Criar rota PATCH para alunos
#6) Criar rota DELETE para alunos


@app.route('/', methods=['GET'])
def home():
    return jsonify({'message': 'API com Banco de Dados funcionando!'}), 200


@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'OK'}), 200


@app.route('/tarefas', methods=['POST'])
def criar_tarefas():
    data = request.get_json()

    if not data:
        return jsonify({"erro": "Nenhum dados foi enviado"}), 400

    campos_obrigatorios = ["titulo", "descricao"]

    # Valida todos os campos primeiro
    for campo in campos_obrigatorios:
        if campo not in data:
            return jsonify({"erro": f"O campo {campo} é obrigatorio"}), 400

    # Cria e salva APENAS DEPOIS de validar tudo (fora do for)
    nova_tarefa = Tarefas(
        titulo=data["titulo"],
        descricao=data["descricao"],
        concluida=data.get("concluida", False)
    )

    db.session.add(nova_tarefa)
    db.session.commit()

    return jsonify(nova_tarefa.to_dict()), 201  # Código 201 é mais adequado para criação


@app.route('/tarefas', methods=['GET'])
def listar_tarefas():
    consulta = db.select(Tarefas).order_by(Tarefas.id)
    resultado = db.session.execute(consulta)
    tarefas = resultado.scalars().all()

    lista_tarefas = []
    for tarefa in tarefas:
        lista_tarefas.append(tarefa.to_dict())

    # O return deve ficar FORA do loop para listar todas as tarefas
    return jsonify(lista_tarefas), 200


@app.route('/tarefas/<int:id_tarefas>', methods=['GET'])
def buscar_tarefas(id_tarefas):
    tarefa = db.session.get(Tarefas, id_tarefas)

    if tarefa is None:
        return jsonify({"erro": "Tarefa não encontrada"}), 404  # Alterado para 404 (Not Found)

    return jsonify(tarefa.to_dict()), 200


# Corrigida a indentação desta rota e função
@app.route('/tarefas/<int:id_tarefa>', methods=['PUT'])
def atualizar_tarefa(id_tarefa):
    dados = request.get_json()

    if not dados:
        return jsonify({"erro": "Nenhum dados foi enviado"}), 400

    campos_obrigatorios = ["titulo", "descricao", "concluida"]
    for campo in campos_obrigatorios:
        if campo not in dados:
            return jsonify({"erro": f"Campo {campo} é obrigatorio"}), 400

    # Corrigido de id_tarefas para id_tarefa para bater com o argumento da função
    tarefa = db.session.get(Tarefas, id_tarefa)

    if tarefa is None:
        return jsonify({"erro": "Tarefa não encontrada"}), 404

    if "titulo" in dados:
        tarefa.titulo = dados["titulo"]
    if "descricao" in dados:
        tarefa.descricao = dados["descricao"]
    if "concluida" in dados:
        tarefa.concluida = dados["concluida"]

    db.session.commit()

    return jsonify(tarefa.to_dict()), 200  # 200 OK ou 204 No Content são comuns para PUT


@app.route('/alunos', methods=['GET'])
def listar_alunos():
    consulta = db.select(Aluno).order_by(Aluno.id)
    resultado = db.session.execute(consulta)
    alunos = resultado.scalars().all()

    lista_alunos = [aluno.to_dict() for aluno in alunos]
    return jsonify(lista_alunos), 200


@app.route('/alunos/<int:id_aluno>', methods=['GET'])
def buscar_aluno(id_aluno):
    aluno = db.session.get(Aluno, id_aluno)

    if aluno is None:
        return jsonify({"erro": "Aluno não encontrado"}), 404

    return jsonify(aluno.to_dict()), 200


@app.route('/alunos', methods=['POST'])
def criar_aluno():
    dados = request.get_json()

    if not dados:
        return jsonify({"erro": "Nenhum dado foi enviado"}), 400

    # Validação de campos obrigatórios
    campos_obrigatorios = ["nome", "email", "idade"]
    for campo in campos_obrigatorios:
        if campo not in dados:
            return jsonify({"erro": f"O campo '{campo}' é obrigatório"}), 400

    novo_aluno = Aluno(
        nome=dados["nome"],
        email=dados["email"],
        idade=dados["idade"]
    )

    db.session.add(novo_aluno)
    db.session.commit()

    return jsonify(novo_aluno.to_dict()), 201


@app.route('/alunos/<int:id_aluno>', methods=['PUT'])
def atualizar_aluno_completo(id_aluno):
    dados = request.get_json()
    aluno = db.session.get(Aluno, id_aluno)

    if aluno is None:
        return jsonify({"erro": "Aluno não encontrado"}), 404

    if not dados:
        return jsonify({"erro": "Nenhum dado foi enviado"}), 400

    # No PUT, todos os campos devem ser enviados para substituir o registro
    campos_obrigatorios = ["nome", "email", "idade"]
    for campo in campos_obrigatorios:
        if campo not in dados:
            return jsonify({"erro": f"Para atualizar via PUT, o campo '{campo}' é obrigatório"}), 400

    aluno.nome = dados["nome"]
    aluno.email = dados["email"]
    aluno.idade = dados["idade"]

    db.session.commit()
    return jsonify(aluno.to_dict()), 200


@app.route('/alunos/<int:id_aluno>', methods=['PATCH'])
def atualizar_aluno_parcial(id_aluno):
    dados = request.get_json()
    aluno = db.session.get(Aluno, id_aluno)

    if aluno is None:
        return jsonify({"erro": "Aluno não encontrado"}), 404

    if not dados:
        return jsonify({"erro": "Nenhum dado foi enviado"}), 400

    # No PATCH, verificamos o que veio na requisição e alteramos apenas o que foi enviado
    if "nome" in dados:
        aluno.nome = dados["nome"]
    if "email" in dados:
        aluno.email = dados["email"]
    if "idade" in dados:
        aluno.idade = dados["idade"]

    db.session.commit()
    return jsonify(aluno.to_dict()), 200


@app.route('/alunos/<int:id_aluno>', methods=['DELETE'])
def deletar_aluno(id_aluno):
    aluno = db.session.get(Aluno, id_aluno)

    if aluno is None:
        return jsonify({"erro": "Aluno não encontrado"}), 404

    db.session.add(aluno) # Garante que o objeto está associado à sessão antes de deletar
    db.session.delete(aluno)
    db.session.commit()

    return '', 204


if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5000, debug=True)