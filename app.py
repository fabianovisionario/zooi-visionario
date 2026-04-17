import os
from flask import Flask, render_template, request, redirect, url_for, flash, session

app = Flask(__name__)
app.secret_key = "158815"

UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

EXTENSOES_VIDEO = ['.mp4', '.mov', '.avi', '.webm']

# Banco de dados em memória e contador de IPs
veiculos = []
visitantes_ips = set()

@app.route('/')
def index():
    # Contador de visitas por IP único
    user_ip = request.remote_addr
    if user_ip not in visitantes_ips:
        visitantes_ips.add(user_ip)
    
    return render_template('index.html', 
                           veiculos=veiculos, 
                           categoria_ativa="ESTOQUE DISPONÍVEL",
                           total_visitas=len(visitantes_ips))

# ROTA DE CATEGORIAS CORRIGIDA: Agora aceita todas as novas marcas
@app.route('/categoria/<path:nome>')
def filtrar_categoria(nome):
    # Filtra os veículos que possuem a categoria clicada
    lista_filtrada = [v for v in veiculos if v.get('modelo_cat') == nome]
    
    # Se clicar em "Picapes", mostramos todas as subcategorias de picape juntas
    if nome == "Picapes":
        lista_filtrada = [v for v in veiculos if "Picape" in str(v.get('modelo_cat')) or v.get('modelo_cat') == "Picapes"]

    return render_template('index.html', 
                           veiculos=lista_filtrada, 
                           categoria_ativa=nome.upper(),
                           total_visitas=len(visitantes_ips))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        if request.form.get('senha') == "158815":
            session['logado'] = True
            return redirect(url_for('admin'))
        flash("Senha Incorreta!")
    return render_template('login.html')

@app.route('/admin', methods=['GET', 'POST'])
def admin():
    if not session.get('logado'):
        return redirect(url_for('login'))

    if request.method == 'POST':
        files = request.files.getlist('fotos_arquivo')
        arquivos_urls = []
        from werkzeug.utils import secure_filename
        
        for file in files:
            if file and file.filename != '':
                filename = secure_filename(file.filename)
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                ext = os.path.splitext(filename)[1].lower()
                tipo = 'video' if ext in EXTENSOES_VIDEO else 'foto'
                arquivos_urls.append({'url': f"/static/uploads/{filename}", 'tipo': tipo})

        novo_veiculo = {
            "id": len(veiculos) + 1,
            "marca": request.form.get('marca'),
            "modelo": request.form.get('modelo'),
            "modelo_cat": request.form.get('modelo_cat'),
            "ano": request.form.get('ano'),
            "preco": request.form.get('preco'),
            "descricao": request.form.get('descricao'),
            "arquivos": arquivos_urls
        }
        veiculos.insert(0, novo_veiculo)
        return redirect(url_for('admin'))
            
    return render_template('admin.html', veiculos=veiculos, total_visitas=len(visitantes_ips))

@app.route('/deletar/<int:id>')
def deletar(id):
    if not session.get('logado'): return redirect(url_for('login'))
    global veiculos
    veiculos = [v for v in veiculos if v['id'] != id]
    return redirect(url_for('admin'))

@app.route('/zerar_contador')
def zerar_contador():
    if not session.get('logado'): return redirect(url_for('login'))
    visitantes_ips.clear()
    return redirect(url_for('admin'))

@app.route('/logout')
def logout():
    session.pop('logado', None)
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=8080)
