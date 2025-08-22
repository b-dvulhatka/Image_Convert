import streamlit as st
from PIL import Image
import zipfile
import io

# Configuração da página
st.set_page_config(
    page_title="Conversor de Imagens",
    layout="centered"
)

st.title("Conversor de Imagens")

st.write(
    "Faça o upload de suas imagens e converta-as para o formato desejado. "
    "Suporta conversão em massa e download de arquivo ZIP."
)

# --- MAPEAMENTO DE FORMATOS E REGRAS DE PRÉ-PROCESSAMENTO ---
FORMAT_RULES = {
    "PNG": {"format_name": "PNG", "extension": "png"},
    "JPEG": {"format_name": "JPEG", "extension": "jpg", "pre_process": lambda img, size=None: img.convert('RGB') if img.mode in ['RGBA', 'P'] else img},
    "WEBP": {"format_name": "WEBP", "extension": "webp"},
    "GIF": {"format_name": "GIF", "extension": "gif"},
    "BMP": {"format_name": "BMP", "extension": "bmp", "pre_process": lambda img, size=None: img.convert('RGB') if img.mode in ['RGBA', 'P'] else img},
    "TIFF": {"format_name": "TIFF", "extension": "tif"},
    "ICO": {"format_name": "ICO", "extension": "ico", "pre_process": lambda img, size=None: img.resize(size if size else (256, 256))},
    "TGA": {"format_name": "TGA", "extension": "tga"},
    "PCX": {"format_name": "PCX", "extension": "pcx"}
}

# --- Componentes da Interface ---
uploaded_files = st.file_uploader(
    "Escolha uma ou mais imagens...",
    type=["png", "jpg", "jpeg", "webp", "bmp", "gif", "tif", "tiff", "tga", "pcx"],
    accept_multiple_files=True,
    help="Você pode enviar até 30 imagens por vez."
)

VALID_TARGET_FORMATS = tuple(FORMAT_RULES.keys())
target_format_choice = st.selectbox("Converter para qual formato?", VALID_TARGET_FORMATS)

# --- INTERFACE CONDICIONAL PARA TAMANHO DO ICO ---
ico_size = None
if target_format_choice == "ICO":
    st.info("Para formato ICO, é recomendado usar tamanhos quadrados como 16x16, 32x32 ou 256x256.")
    col1, col2 = st.columns(2)
    with col1:
        ico_width = st.number_input("Largura (px)", min_value=1, max_value=256, value=256, step=1)
    with col2:
        ico_height = st.number_input("Altura (px)", min_value=1, max_value=256, value=256, step=1)
    ico_size = (ico_width, ico_height)

# --- Lógica Principal ---
if uploaded_files:
    if len(uploaded_files) > 30:
        st.error("Erro: Você só pode fazer o upload de no máximo 30 imagens por vez.")
    else:
        if len(uploaded_files) == 1:
            st.info("Arquivo carregado com sucesso!")
        else:
            st.info("Arquivos carregados com sucesso!")
        
        rules = FORMAT_RULES[target_format_choice]
        
        # --- FUNÇÃO DE CONVERSÃO ATUALIZADA ---
        def convert_image(image_file, size_params=None):
            image = Image.open(image_file)
            if "pre_process" in rules:
                image = rules["pre_process"](image, size=size_params)
            output_buffer = io.BytesIO()
            image.save(output_buffer, format=rules["format_name"])
            output_buffer.seek(0)
            return output_buffer

        # --- LÓGICA PARA IMAGEM ÚNICA ---
        if len(uploaded_files) == 1:
            st.subheader("Opções para Imagem Única")
            default_name = uploaded_files[0].name.split('.')[0]
            new_name = st.text_input("Novo nome do arquivo (sem extensão):", value=default_name)
            
            if st.button(f"Converter para {target_format_choice}"):
                with st.spinner("Convertendo..."):
                    converted_image_buffer = convert_image(uploaded_files[0], size_params=ico_size)
                    st.success("Conversão concluída!")
                    
                    st.download_button(
                        label=f"Baixar {new_name}.{rules['extension']}",
                        data=converted_image_buffer,
                        file_name=f"{new_name}.{rules['extension']}",
                        mime=f"image/{rules['extension']}"
                    )

        # --- LÓGICA PARA MÚLTIPLAS IMAGENS ---
        elif len(uploaded_files) > 1:
            st.subheader("Opções para Múltiplas Imagens")
            zip_name = st.text_input("Nome do arquivo ZIP:", value="images_content")
            
            if st.button(f"Converter e Criar Arquivo ZIP"):
                with st.spinner("Processando imagens e compactando..."):
                    zip_buffer = io.BytesIO()
                    with zipfile.ZipFile(zip_buffer, "a", zipfile.ZIP_DEFLATED, False) as zip_file:
                        for i, uploaded_file in enumerate(uploaded_files):
                            original_name = uploaded_file.name.split('.')[0]
                            converted_image_buffer = convert_image(uploaded_file, size_params=ico_size)
                            
                            file_in_zip = f"{original_name}_{i}.{rules['extension']}"
                            zip_file.writestr(file_in_zip, converted_image_buffer.read())
                    
                    st.success("Processo concluído!")
                    
                    st.download_button(
                        label=f"Baixar {zip_name}.zip",
                        data=zip_buffer.getvalue(),
                        file_name=f"{zip_name}.zip",
                        mime="application/zip"
                    )
else:
    st.info("Aguardando o upload de imagens.")