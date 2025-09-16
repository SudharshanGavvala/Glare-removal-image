import cv2
import numpy as np
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk


def remove_glare(image, thresh=220, dilate_iter=8, inpaint_radius=10):
    """Remove glare/reflection from an image using threshold + inpainting."""
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # Detect bright areas (potential glare)
    _, mask = cv2.threshold(gray, thresh, 255, cv2.THRESH_BINARY)

    # Refine mask with morphology
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    mask = cv2.dilate(mask, kernel, iterations=dilate_iter)
    mask = cv2.erode(mask, kernel, iterations=2)

    # Inpaint image
    result = cv2.inpaint(image, mask, inpaint_radius, cv2.INPAINT_TELEA)
    return result, mask


def open_image():
    filepath = filedialog.askopenfilename(
        filetypes=[("Image files", "*.jpg *.png *.jpeg *.bmp")]
    )
    if not filepath:
        return

    image = cv2.imread(filepath)
    if image is None:
        messagebox.showerror("Error", "Unable to open image.")
        return

    # Process glare removal
    result, _ = remove_glare(image)

    # Convert images (BGR → RGB) for Tkinter display
    image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    result_rgb = cv2.cvtColor(result, cv2.COLOR_BGR2RGB)

    # Convert to PIL format
    img_pil = Image.fromarray(image_rgb)
    res_pil = Image.fromarray(result_rgb)

    # Resize both to fit in window (max width 350px each)
    img_pil.thumbnail((350, 350))
    res_pil.thumbnail((350, 350))

    # Convert to ImageTk
    img_tk = ImageTk.PhotoImage(img_pil)
    res_tk = ImageTk.PhotoImage(res_pil)

    # Update labels
    lbl_original.config(image=img_tk)
    lbl_original.image = img_tk
    lbl_result.config(image=res_tk)
    lbl_result.image = res_tk

    # Ask to save result
    output_path = filedialog.asksaveasfilename(
        defaultextension=".png", filetypes=[("PNG files", "*.png")]
    )
    if output_path:
        cv2.imwrite(output_path, result)
        messagebox.showinfo("Success", f"Glare removed and saved to {output_path}")


def start_gui():
    global lbl_original, lbl_result

    root = tk.Tk()
    root.title("Glare and Reflection Remover")
    root.geometry("750x500")

    label = tk.Label(
        root,
        text="Select an image below to remove glare/reflection.\nOriginal (left) vs Processed (right):",
        wraplength=700,
        font=("Arial", 12),
    )
    label.pack(pady=10)

    # Frame for side-by-side preview
    frame = tk.Frame(root)
    frame.pack()

    lbl_original = tk.Label(frame)
    lbl_original.pack(side="left", padx=10)

    lbl_result = tk.Label(frame)
    lbl_result.pack(side="right", padx=10)

    # Button to open image
    btn = tk.Button(root, text="Open Image", command=open_image, height=2, width=25)
    btn.pack(pady=20)

    root.mainloop()


if __name__ == "__main__":
    start_gui()
