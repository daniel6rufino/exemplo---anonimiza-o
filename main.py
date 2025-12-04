from flask import Flask, jsonify, request

app = Flask(__name__)

usuarios = []
compras = []

save_user_id = 0
save_compra_id = 0


@app.route("/")
def homepage():
    return "API de Compras - Working"


# usuários

@app.route("/usuarios/list", methods=["GET"])
def list_usuarios():
    usuarios_mascarados = []

    for user in usuarios:
        if not user["ativo"]:
            continue

        cpf = user.get("cpf", "")

        if len(cpf) >= 2:
            cpf_mascarado = "*" * (len(cpf) - 2) + cpf[-2:]
        else:
            cpf_mascarado = "*"

        idade_ruido =  [(user["idade"] // 10) * 10]
        idade_ruido.append(idade_ruido[0]+10)

        usuario_filtrado = {
            "id": user["id"],
            "idade": f"{idade_ruido[0]}~{idade_ruido[1]}",
            "nome": user["nome"],
            "email": user["email"],
            "cpf": cpf_mascarado,
            "rg": "**.***.***-*"
        }

        usuarios_mascarados.append(usuario_filtrado)

    return jsonify(usuarios_mascarados)


@app.route("/usuarios/post", methods=["POST"])
def post_usuario():
    global save_user_id

    dados = request.get_json()
    rg = dados.get("rg", "")
    cpf = dados.get("cpf", "")
    nome = dados.get("nome", "")
    idade = dados.get("idade", "")
    email = dados.get("email", "")

    save_user_id += 1

    usuario = {
        "id": save_user_id,
        "rg": rg,
        "cpf": cpf,
        "nome": nome,
        "idade": idade,
        "email": email,
        "ativo": True
    }

    usuarios.append(usuario)
    return jsonify(usuario)


@app.route("/usuarios/delete/<int:id>", methods=["DELETE"])
def delete_usuario(id):
    for user in usuarios:
        if user["id"] == id:
            user["ativo"] = False
            return jsonify({"mensagem": "Usuário desativado com sucesso."})

    return jsonify({"erro": "Usuário não encontrado."}), 404


# compras

@app.route("/compras/list", methods=["GET"])
def list_compras():
    compras_ativas = []

    for compra in compras:
        if compra["ativo"]:
            compras_ativas.append(compra)

    return jsonify(compras_ativas)


@app.route("/compras/post", methods=["POST"])
def post_compra():
    global save_compra_id

    dados = request.get_json()

    produto = dados.get("produto", "")
    preco = dados.get("preco", 0)
    quantidade = dados.get("quantidade", 1)
    user_id = dados.get("user_id")

    usuario_existe = False
    for u in usuarios:
        if u["id"] == user_id:
            usuario_existe = True
            break

    if not usuario_existe:
        return jsonify({"erro": "Usuário não encontrado."}), 400

    total = preco * quantidade
    save_compra_id += 1

    compra = {
        "id": save_compra_id,
        "produto": produto,
        "preco": preco,
        "quantidade": quantidade,
        "total": total,
        "user_id": user_id,
        "ativo": True
    }

    compras.append(compra)
    return jsonify(compra)


@app.route("/compras/delete/<int:id>", methods=["DELETE"])
def delete_compra(id):
    for compra in compras:
        if compra["id"] == id:
            compra["ativo"] = False
            return jsonify({"mensagem": "Compra desativada com sucesso."})

    return jsonify({"erro": "Compra não encontrada."}), 404


if __name__ == "__main__":
    app.run()
