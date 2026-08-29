import sqlite3
import cv2
import numpy as np
import streamlit as st
from pyzbar.pyzbar import decode

# 1. Configuração da página para ajustar no celular
st.set_page_config(page_title="Controle de TI", layout="centered")

# 2. Conexão com o Banco de Dados existente
def conectar_bd():
    conn = sqlite3.connect('controle_ti.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS equipamentos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT,
            patrimonio TEXT,
            num_serie TEXT,
            localizacao TEXT
        )
    ''')
    conn.commit()
    return conn

# 3. Função para decodificar Código de Barras / QR Code da foto da câmera
def decodificar_codigo(imagem_bytes):
    # Converte os bytes da imagem recebida do Streamlit para o OpenCV
    file_bytes = np.asarray(bytearray(imagem_bytes.read()), dtype=np.uint8)
    img = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
    
    # Decodifica os códigos presentes na foto
    codigos = decode(img)
    if codigos:
        # Retorna o valor do primeiro código lido
        return codigos[0].data.decode('utf-8')
    return None

# --- INTERFACE WEB (STREAMLIT) ---
st.title("📱 Cadastro de Equipamentos")

menu = st.sidebar.selectbox("Menu", ["Cadastrar Equipamento", "Listar Equipamentos"])

if menu == "Cadastrar Equipamento":
    st.subheader("Novo Equipamento")
    
    # Leitor de Câmera Nativo do Celular
    st.write("---")
    st.write("📷 **Escanear Código de Barras / Patrimônio**")
    foto = st.camera_input("Tire uma foto do código de barras")
    
    codigo_lido = ""
    if foto is not None:
        codigo_lido = decodificar_codigo(foto)
        if codigo_lido:
            st.success(f"Código Detectado: **{codigo_lido}**")
        else:
            st.warning("Nenhum código detectado. Tente focar melhor a imagem.")

    st.write("---")
    
    # Formulário de Cadastro
    with st.form("form_equipamento"):
        nome = st.text_input("Nome do Equipamento (ex: Notebook Dell)")
        
        # Preenche automaticamente se a câmera leu algo, ou permite digitar manual
        patrimonio = st.text_input("Patrimônio / Código", value=codigo_lido if codigo_lido else "")
        num_serie = st.text_input("Número de Série")
        localizacao = st.text_input("Localização / Setor")
        
        btn_salvar = st.form_submit_button("Salvar Equipamento")
        
        if btn_salvar:
            if nome and patrimonio:
                conn = conectar_bd()
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO equipamentos (nome, patrimonio, num_serie, localizacao) VALUES (?, ?, ?, ?)",
                    (nome, patrimonio, num_serie, localizacao)
                )
                conn.commit()
                conn.close()
                st.success("Equipamento cadastrado com sucesso!")
            else:
                st.error("Preencha ao menos o Nome e o Patrimônio.")

elif menu == "Listar Equipamentos":
    st.subheader("Equipamentos Cadastrados")
    conn = conectar_bd()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM equipamentos")
    dados = cursor.fetchall()
    conn.close()
    
    if dados:
        st.dataframe(dados, use_container_width=True)
    else:
        st.info("Nenhum equipamento cadastrado ainda.")