import tkinter as tk
from tkinter import ttk
import cv2
from PIL import Image, ImageTk
from datetime import datetime
import mysql.connector
import os
from playsound import playsound

class PresensiApplication(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Presensi Application")
        self.geometry("800x600")

        # Create header
        header_image = Image.open(r"C:\Users\ghea\Downloads\header.png")  # Change to your header image path
        header_image = header_image.resize((780, 210), Image.LANCZOS)
        self.header_photo = ImageTk.PhotoImage(header_image)

        header_frame = tk.Frame(self, bg="#4527a0")
        header_frame.pack(fill=tk.X)
        header_label = tk.Label(header_frame, image=self.header_photo)
        header_label.pack()

        # Main container
        container = tk.Frame(self)
        container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        # Left column (camera)
        left_column = tk.Frame(container)
        left_column.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.camera_canvas = tk.Canvas(left_column, width=400, height=300)
        self.camera_canvas.pack(pady=20)

        # Label untuk preview foto
        self.photo_preview_label = tk.Label(left_column, text="Foto akan muncul di sini", font=("Arial", 12))
        self.photo_preview_label.pack(pady=10)

        # Right column (form)
        right_column = tk.Frame(container)
        right_column.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # Notification area
        notification_frame = tk.Frame(right_column, bg="#f5f5f5")
        notification_frame.pack(fill=tk.X, pady=20)

        self.notif_name = tk.Label(notification_frame, text="Nama: -", font=("Arial", 12))
        self.notif_name.pack(anchor=tk.W, padx=10, pady=5)

        self.notif_nim = tk.Label(notification_frame, text="NIM: -", font=("Arial", 12))
        self.notif_nim.pack(anchor=tk.W, padx=10, pady=5)

        self.notif_time = tk.Label(notification_frame, text="Waktu: -", font=("Arial", 12))
        self.notif_time.pack(anchor=tk.W, padx=10, pady=5)

        self.notif_date = tk.Label(notification_frame, text="Tanggal: -", font=("Arial", 12))
        self.notif_date.pack(anchor=tk.W, padx=10, pady=5)

        self.notif_status = tk.Label(notification_frame, text="", font=("Arial", 12), fg="green")
        self.notif_status.pack(anchor=tk.W, padx=10, pady=5)

        # Form area
        form_frame = tk.Frame(right_column)
        form_frame.pack(fill=tk.X, pady=20)

        tk.Label(form_frame, text="NIM:").pack(anchor=tk.W)
        self.nim_entry = tk.Entry(form_frame)
        self.nim_entry.pack(fill=tk.X, pady=5)

        tk.Label(form_frame, text="Program Studi:").pack(anchor=tk.W)
        self.prodi_var = tk.StringVar(value="Teknik Elektro")
        self.prodi_dropdown = ttk.Combobox(form_frame, textvariable=self.prodi_var, values=["Teknik Elektro", "Teknik Elektronika"], state="readonly")
        self.prodi_dropdown.pack(fill=tk.X, pady=5)
        self.prodi_dropdown.bind("<<ComboboxSelected>>", self.update_kelas_options)

        tk.Label(form_frame, text="Kelas:").pack(anchor=tk.W)
        self.kelas_var = tk.StringVar(value="B1")
        self.kelas_dropdown = ttk.Combobox(form_frame, textvariable=self.kelas_var, state="readonly")
        self.kelas_dropdown.pack(fill=tk.X, pady=5)

        # Initial class options
        self.update_kelas_options()

        self.presensi_button = tk.Button(form_frame, text="Presensi", command=self.process_presensi, bg="#4527a0", fg="#fff", font=("Arial", 12), pady=5)
        self.presensi_button.pack(fill=tk.X, pady=10)

        # Initialize camera
        self.vid = cv2.VideoCapture(0)
        self.open_camera()

    def update_kelas_options(self, event=None):
        """Update class options based on selected program study."""
        selected_prodi = self.prodi_var.get()
        if selected_prodi == "Teknik Elektro":
            self.kelas_dropdown['values'] = ["B1", "B2", "B3"]
            self.kelas_var.set("B1")  # Set default
        elif selected_prodi == "Teknik Elektronika":
            self.kelas_dropdown['values'] = ["V1", "V2", "V3"]
            self.kelas_var.set("V1")  # Set default

    def open_camera(self):
        _, frame = self.vid.read()
        opencv_image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGBA)
        captured_image = Image.fromarray(opencv_image)
        photo_image = ImageTk.PhotoImage(image=captured_image)
        self.camera_canvas.create_image(200, 150, image=photo_image, anchor=tk.CENTER)
        self.camera_canvas.image = photo_image
        self.after(10, self.open_camera)

    def process_presensi(self):
        nim = self.nim_entry.get()
        prodi = self.prodi_var.get()
        kelas = self.kelas_var.get()

        if nim.isnumeric():
            config = {
                'user': 'root',
                'password': '',
                'host': '127.0.0.1',
                'database': 'presensi_db',
                'raise_on_warnings': True
            }

            cnx = mysql.connector.connect(**config)

            if cnx.is_connected():
                cursor = cnx.cursor()
                cursor.execute("SELECT * FROM tb_member WHERE nim = %s", (nim,))
                rows = cursor.fetchall()

                if len(rows) == 0:
                    self.notif_status.configure(text="Masukkan NIM yang benar!", fg="red")
                    playsound(r"C:\Users\ghea\Downloads\wronganswer.mp3")  # Change to your MP3 path
                else:
                    # Validasi prodi dan kelas
                    db_prodi, db_kelas = rows[0][2], rows[0][3]
                    if db_prodi != prodi or db_kelas != kelas:
                        self.notif_status.configure(text="Prodi atau Kelas salah!", fg="red")
                        playsound(r"C:\Users\ghea\Downloads\wronganswer.mp3")
                        return

                    # Ambil gambar dari kamera
                    _, image = self.vid.read()
                    if not _:
                        self.notif_status.configure(text="Kamera gagal menangkap gambar!", fg="red")
                        return

                    # Simpan gambar
                    save_folder = "presensi_images"
                    os.makedirs(save_folder, exist_ok=True)
                    current_datetime = datetime.now()
                    formatted_datetime = current_datetime.strftime("%Y%m%d%H%M%S")
                    file_name = f"{save_folder}/file_{formatted_datetime}.png"
                    cv2.imwrite(file_name, image)

                    # Tampilkan gambar
                    captured_image = Image.open(file_name)
                    captured_image = captured_image.resize((200, 150), Image.LANCZOS)
                    preview_image = ImageTk.PhotoImage(captured_image)
                    self.photo_preview_label.configure(image=preview_image, text="")
                    self.photo_preview_label.image = preview_image

                    # Simpan ke database
                    current_time = current_datetime.strftime("%H:%M:%S")
                    current_date = current_datetime.strftime("%Y-%m-%d")
                    sql = "INSERT INTO tb_presensi (id_user, tanggal_kedatangan, waktu_kedatangan, image, prodi, kelas) VALUES (%s, %s, %s, %s, %s, %s)"
                    val = (nim, current_date, current_time, file_name, prodi, kelas)
                    cursor.execute(sql, val)
                    cnx.commit()

                    # Update notifikasi
                    self.notif_name.configure(text=f"Nama: {rows[0][1]}")
                    self.notif_nim.configure(text=f"NIM: {nim}")
                    self.notif_time.configure(text=f"Waktu: {current_time}")
                    self.notif_date.configure(text=f"Tanggal: {current_date}")
                    self.notif_status.configure(text="Presensi Berhasil!", fg="green")

                    # Putar suara notifikasi
                    playsound(r"C:\Users\ghea\Downloads\notif.mp3")  # Change to your MP3 path
                    
                cnx.close()

if __name__ == "__main__":
    app = PresensiApplication()
    app.mainloop()