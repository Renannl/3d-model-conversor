import os
import subprocess
import shutil
import tkinter as tk
from tkinter import filedialog
import threading
from tkinterdnd2 import DND_FILES, TkinterDnD
import tkinter as tk
import threading
import customtkinter as ctk

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

INPUT_DIR = os.path.join(BASE_DIR, "input_rar")
TEMP_DIR = os.path.join(BASE_DIR, "temp")
OUTPUT_DIR = os.path.join(BASE_DIR, "output_obj")

BLENDER_SCRIPT = os.path.join(BASE_DIR, "blender_fbx_to_obj.py")

BLENDER_EXE = r"C:\Program Files\Blender Foundation\Blender 5.0\blender.exe"
WINRAR_EXE = r"C:\Program Files\WinRAR\WinRAR.exe"

TEXTURE_EXT = (".png", ".jpg", ".jpeg", ".tga", ".bmp")

os.makedirs(TEMP_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ---------- extrair zip/rar ----------
def extract_archive(archive_path, output_path):
    shutil.rmtree(output_path, ignore_errors=True)
    os.makedirs(output_path, exist_ok=True)

    subprocess.run(
        [WINRAR_EXE, "x", "-o+", archive_path, output_path],
        check=True
    )

# ---------- extrair zip dentro de zip ----------
def extract_recursive(root_dir):
    found = True

    while found:
        found = False
        for root, _, files in os.walk(root_dir):
            for f in files:
                if f.lower().endswith((".zip", ".rar")):
                    archive_path = os.path.join(root, f)
                    extract_path = os.path.join(root, os.path.splitext(f)[0])

                    if not os.path.exists(extract_path):
                        print("Extraindo interno:", archive_path)
                        extract_archive(archive_path, extract_path)
                        found = True

# ---------- copiar texturas ----------
def collect_textures(root_dir, dest_dir):
    for root, _, files in os.walk(root_dir):
        for f in files:
            if f.lower().endswith(TEXTURE_EXT):
                src = os.path.join(root, f)
                dst = os.path.join(dest_dir, f)
                if not os.path.exists(dst):
                    shutil.copy2(src, dst)

# ---------- converter FBX ----------
def convert_fbx(fbx_path, extract_root):
    name = os.path.splitext(os.path.basename(fbx_path))[0]
    model_output_dir = os.path.join(OUTPUT_DIR, name)

    subprocess.run([
        BLENDER_EXE,
        "--background",
        "--python", BLENDER_SCRIPT,
        "--",
        fbx_path,
        model_output_dir
    ], check=True)

    collect_textures(extract_root, model_output_dir)

# ---------- fluxo principal ----------
def process_archives():
    for archive in os.listdir(INPUT_DIR):
        if archive.lower().endswith((".zip", ".rar")):
            archive_path = os.path.join(INPUT_DIR, archive)
            extract_path = os.path.join(TEMP_DIR, os.path.splitext(archive)[0])

            print("Extraindo:", archive)
            extract_archive(archive_path, extract_path)

            extract_recursive(extract_path)

            for root, _, files in os.walk(extract_path):
                for f in files:
                    if f.lower().endswith(".fbx"):
                        fbx_full = os.path.join(root, f)
                        print("Convertendo:", fbx_full)
                        convert_fbx(fbx_full, extract_path)

    print("FINALIZADO COM TEXTURAS.")

selected_file = None

def on_drop(event):
    global selected_file
    file_path = event.data.strip("{}")
    if file_path.lower().endswith((".zip", ".rar")):
        selected_file = file_path
        label.config(text=os.path.basename(file_path))
    else:
        label.config(text="Arquivo inválido! Use ZIP ou RAR.")

def add_file():
    file_path = filedialog.askopenfilename(filetypes=[("Archives", "*.zip *.rar")])
    if file_path:
        shutil.copy(file_path, INPUT_DIR)
        label.config(text=os.path.basename(file_path))


def start_conversion():
    global selected_file

    # Se tiver arquivo arrastado, copia pra input_rar
    if selected_file:
        dest_path = os.path.join(INPUT_DIR, os.path.basename(selected_file))
        shutil.copy(selected_file, dest_path)

    # Sempre processa o que estiver na pasta
    thread = threading.Thread(target=process_archives)
    thread.start()

# ---- janela principal moderna ----
root = TkinterDnD.Tk()
root.title("Conversor de Modelos 3D")
root.geometry("720x580")
root.configure(bg="#0f0f12")
root.resizable(False, False)

# ===== Container =====
container = tk.Frame(root, bg="#18181c")
container.pack(fill="both", expand=True, padx=20, pady=20)

# ===== Título =====
title = tk.Label(
    container,
    text="Conversor de Modelos 3D",
    font=("Segoe UI", 18, "bold"),
    bg="#18181c",
    fg="white"
)
title.pack(pady=(10, 5))

subtitle = tk.Label(
    container,
    text="Converta modelos 3D automaticamente",
    font=("Segoe UI", 10),
    bg="#18181c",
    fg="#9ca3af"
)
subtitle.pack(pady=(0, 15))

# ===== Área Drag and Drop =====
drop_area = tk.Label(
    container,
    text="Arraste o ZIP/RAR aqui",
    bg="#1f1f23",
    fg="#cbd5e1",
    width=40,
    height=5,
    relief="flat",
    font=("Segoe UI", 11)
)
drop_area.pack(pady=15)

drop_area.drop_target_register(DND_FILES)
drop_area.dnd_bind("<<Drop>>", on_drop)

# ===== Label arquivo =====
label = tk.Label(
    container,
    text="Nenhum arquivo selecionado",
    bg="#18181c",
    fg="#9ca3af",
    font=("Segoe UI", 11)
)
label.pack(pady=5)

# ===== Botões =====
btn_add = ctk.CTkButton(
    container,
    text="Selecionar ZIP/RAR",
    command=add_file,
    fg_color="#dd1919",
    hover_color="#ac0d0d",
    text_color="white",
    corner_radius=25,
    font=ctk.CTkFont(family="Segoe UI", size=15, weight="bold"),
    height=45,
    width=200
)
btn_add.pack(pady=10)

btn_convert = ctk.CTkButton(
    container,
    text="Converter",
    command=start_conversion,
    fg_color="#16a34a",
    hover_color="#15803d",
    corner_radius=25,
    font=("Segoe UI", 20, "bold"),
    height=50
)
btn_convert.pack(pady=20)

root.mainloop()