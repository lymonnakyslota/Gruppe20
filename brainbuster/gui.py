import tkinter as tk
root = tk.Tk()
root.title("Brainbuster")
root.geometry("1672x941")

from pathlib import Path

Hintergrund = Path(__file__).resolve().parent / "C:\\Users\\fredd\\OneDrive\\Dokumente\\Ausbildung\\ITECH 2025-2028\\Lernfeld 8\\Mitternachtsblauer Quiz-Hintergrund mit sanften Symbolen.png"

bild1 = tk.PhotoImage(file=Hintergrund)
bild1_label = tk.Label(root, image=bild1)
bild1_label.place(x=0, y=0, relwidth=1, relheight=1)

def Anmelden():
    
    root2 = tk.Toplevel()  # Erstellt ein neues Fenster
    root2.title("Anmeldung")
    root2.geometry("400x250")
 # Hier können Sie den Code für die Anmeldung einfügen
    pass 
    Anmelden_label = tk.Label(root2, text="Anmeldung", font=("Arial", 16, "bold"))
    Anmelden_label.pack(pady=20)    

    Benutzername_label = tk.Label(root2, text="Benutzername:")
    Benutzername_label.pack(pady=10)
    

    passwort_label = tk.Label(root2, text="Passwort:")
    passwort_label.pack(pady=10) 

    


Button_beenden = tk.Button(root, text="Beenden", command=root.destroy)
Button_beenden.place(relx=0.5, rely=0.90, anchor="center")

Button_Anmelden = tk.Button(root, text="Anmelden", command=Anmelden)
Button_Anmelden.place(relx=0.5, rely=0.80, anchor="center")




root.mainloop()