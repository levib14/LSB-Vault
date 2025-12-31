import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
from PIL import Image
import os

class CrypticCatGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("CrypticCat Steganography")
        self.root.geometry("650x550")
        self.delimiter = "####"

        # --- UI LAYOUT ---
        # Title
        tk.Label(root, text="CRYPTIC CAT", font=('Arial', 16, 'bold')).pack(pady=10)

        # Image Selection Section
        tk.Label(root, text="Step 1: Select Source Image (PNG/BMP)", font=('Arial', 10, 'bold')).pack(pady=5)
        self.img_path_var = tk.StringVar()
        entry_frame = tk.Frame(root)
        entry_frame.pack()
        tk.Entry(entry_frame, textvariable=self.img_path_var, width=50).pack(side=tk.LEFT, padx=5)
        tk.Button(entry_frame, text="Browse", command=self.browse_file, fg="black").pack(side=tk.LEFT)

        # Code Input/Output Area
        tk.Label(root, text="Step 2: Enter/View Code Below", font=('Arial', 10, 'bold')).pack(pady=10)
        self.code_text = scrolledtext.ScrolledText(root, height=12, width=75, bg="#f0f0f0")
        self.code_text.pack(pady=5, padx=10)

        # Action Buttons (Black Text Edition)
        btn_frame = tk.Frame(root)
        btn_frame.pack(pady=15)
        
        # Helper to create buttons faster
        def create_btn(text, color, cmd):
            return tk.Button(btn_frame, text=text, command=cmd, bg=color, 
                             fg="black", padx=15, pady=5, font=('Arial', 9, 'bold'),
                             relief="raised", borderwidth=2)

        self.btn_encode = create_btn("ENCODE & SAVE", "#4CAF50", self.handle_encode)
        self.btn_encode.pack(side=tk.LEFT, padx=5)

        self.btn_decode = create_btn("DECODE IMAGE", "#2196F3", self.handle_decode)
        self.btn_decode.pack(side=tk.LEFT, padx=5)

        self.btn_execute = create_btn("EXECUTE CODE", "#FF9800", self.handle_execute)
        self.btn_execute.pack(side=tk.LEFT, padx=5)

        self.btn_clear = create_btn("CLEAR ALL", "#f44336", self.handle_clear)
        self.btn_clear.pack(side=tk.LEFT, padx=5)

        # Status Bar
        self.status = tk.Label(root, text=" Ready", bd=1, relief=tk.SUNKEN, anchor=tk.W)
        self.status.pack(side=tk.BOTTOM, fill=tk.X)

    # --- LOGIC ---
    def handle_clear(self):
        self.img_path_var.set("")
        self.code_text.delete("1.0", tk.END)
        self.status.config(text=" Fields cleared.")

    def browse_file(self):
        filename = filedialog.askopenfilename(filetypes=[("Image files", "*.png *.bmp")])
        if filename:
            self.img_path_var.set(filename)
            self.status.config(text=f" Selected: {os.path.basename(filename)}")

    def _text_to_bin(self, text):
        return ''.join(format(ord(i), '08b') for i in text)

    def _bin_to_text(self, binary):
        try:
            parts = [binary[i:i+8] for i in range(0, len(binary), 8)]
            return ''.join(chr(int(p, 2)) for p in parts)
        except: return ""

    def handle_encode(self):
        path = self.img_path_var.get()
        code = self.code_text.get("1.0", tk.END).strip()
        
        if not path or not code:
            messagebox.showerror("Error", "Please select an image and enter code!")
            return

        save_path = filedialog.asksaveasfilename(defaultextension=".png", 
                                               filetypes=[("PNG file", "*.png")])
        if not save_path: return

        try:
            img = Image.open(path).convert('RGB')
            data = self._text_to_bin(code + self.delimiter)
            
            if len(data) > img.width * img.height * 3:
                messagebox.showerror("Error", "Image is too small for this amount of code!")
                return

            # Convert image to list of pixels and modify LSB
            pixels = list(img.getdata())
            new_pixels = []
            data_index = 0

            for pixel in pixels:
                pixel = list(pixel)
                for i in range(3): # Red, Green, Blue channels
                    if data_index < len(data):
                        # Bitwise operation to swap the last bit
                        pixel[i] = pixel[i] & ~1 | int(data[data_index])
                        data_index += 1
                new_pixels.append(tuple(pixel))

            img.putdata(new_pixels)
            img.save(save_path)
            self.status.config(text=f" Saved secret image to: {os.path.basename(save_path)}")
            messagebox.showinfo("Success", "Code hidden successfully!")
        except Exception as e:
            messagebox.showerror("Error", f"Encoding failed: {e}")

    def handle_decode(self):
        path = self.img_path_var.get()
        if not path:
            messagebox.showerror("Error", "Select an image to decode!")
            return

        try:
            img = Image.open(path).convert('RGB')
            binary_data = ""
            for pixel in img.getdata():
                for i in range(3):
                    binary_data += str(pixel[i] & 1)
            
            full_text = self._bin_to_text(binary_data)
            if self.delimiter in full_text:
                clean_code = full_text.split(self.delimiter)[0]
                self.code_text.delete("1.0", tk.END)
                self.code_text.insert(tk.END, clean_code)
                self.status.config(text=" Code extracted successfully.")
            else:
                messagebox.showwarning("Result", "No hidden code found in this image.")
        except Exception as e:
            messagebox.showerror("Error", f"Decoding failed: {e}")

    def handle_execute(self):
        code = self.code_text.get("1.0", tk.END).strip()
        if not code:
            messagebox.showwarning("Warning", "Nothing to execute!")
            return
            
        try:
            print("\n--- [STARTING EXECUTION] ---")
            exec(code)
            print("--- [EXECUTION FINISHED] ---\n")
            self.status.config(text=" Execution finished.")
        except Exception as e:
            messagebox.showerror("Execution Error", f"The code crashed:\n{e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = CrypticCatGUI(root)
    root.mainloop()
