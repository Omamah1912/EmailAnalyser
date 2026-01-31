import tkinter as tk
import customtkinter as ctk
from rewriter_logic import EmailRewriter
import time
import threading

# --- Theme Configuration ---
# "Strawberry Ice Cream" Palette
COLOR_BG = "#FFF0F5"         # Lavender Blush (Very light pink)
COLOR_CARD = "#FFFFFF"       # White
COLOR_PRIMARY = "#E91E63"    # Pink/Raspberry
COLOR_HOVER = "#C2185B"      # Darker Raspberry
COLOR_TEXT = "#880E4F"       # Deep Maroon
COLOR_TEXT_LIGHT = "#AD1457" # Lighter Maroon

ctk.set_appearance_mode("Light")
ctk.set_default_color_theme("blue") # We will override specific colors manually

class SplashScreen(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Loading...")
        self.geometry("400x300")
        self.overrideredirect(True) # Remove title bar
        
        # Center the window
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        x = (screen_width - 400) // 2
        y = (screen_height - 300) // 2
        self.geometry(f"400x300+{x}+{y}")
        
        self.configure(fg_color=COLOR_PRIMARY)
        
        # Logo/Title
        self.logo_label = ctk.CTkLabel(self, text="🍬", font=("Arial", 80))
        self.logo_label.pack(pady=(60, 10))
        
        self.title_label = ctk.CTkLabel(self, text="Text Candy", font=("Arial Rounded MT Bold", 32, "bold"), text_color="white")
        self.title_label.pack()
        
        self.subtitle = ctk.CTkLabel(self, text="Making your emails sweet & smooth...", font=("Arial", 12), text_color="#FFC1E3")
        self.subtitle.pack(pady=5)
        
        # Loading Bar
        self.progress = ctk.CTkProgressBar(self, width=200, progress_color="white", fg_color="#C2185B")
        self.progress.pack(pady=20)
        self.progress.set(0)
        
        self.after(50, self.load_app)

    def load_app(self):
        # Fake loading animation
        for i in range(101):
            self.progress.set(i / 100)
            self.update()
            time.sleep(0.015) # Total ~1.5 seconds
        
        self.destroy()
        app = MainApp()
        app.mainloop()

class MainApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Text Candy - AI Email Improver")
        self.geometry("900x700")
        self.configure(fg_color=COLOR_BG)
        
        self.rewriter = EmailRewriter()
        
        # --- Header ---
        self.header_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.header_frame.pack(pady=20, padx=30, fill="x")
        
        ctk.CTkLabel(self.header_frame, text="🍬 Text Candy", font=("Arial Rounded MT Bold", 28, "bold"), text_color=COLOR_PRIMARY).pack(side="left")
        ctk.CTkLabel(self.header_frame, text="Current Mode: Editing", font=("Arial", 12), text_color=COLOR_TEXT_LIGHT).pack(side="right", pady=10)

        # --- Main Content (Grid) ---
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1) # Input
        self.grid_rowconfigure(1, weight=0) # Controls
        self.grid_rowconfigure(2, weight=0) # Stats
        self.grid_rowconfigure(3, weight=1) # Output

        # 1. Input Box (Card Style)
        self.input_frame = ctk.CTkFrame(self, fg_color=COLOR_CARD, corner_radius=15)
        self.input_frame.pack(pady=10, padx=30, fill="both", expand=True)
        
        ctk.CTkLabel(self.input_frame, text="Draft your email:", font=("Arial", 14, "bold"), text_color=COLOR_TEXT).pack(anchor="w", padx=20, pady=(15,5))
        
        self.txt_input = ctk.CTkTextbox(self.input_frame, font=("Arial", 14), text_color="#333", fg_color="#FAFAFA", border_color="#EEE", border_width=1)
        self.txt_input.pack(padx=20, pady=(0, 20), fill="both", expand=True)

        # 2. Controls
        self.controls_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.controls_frame.pack(pady=5, padx=30, fill="x")
        
        # Tone Selector
        self.tone_var = ctk.StringVar(value="Formal")
        self.combo_tone = ctk.CTkComboBox(self.controls_frame, values=["Formal", "Friendly", "Concise"], variable=self.tone_var, 
                                          fg_color="white", text_color=COLOR_TEXT, border_color=COLOR_PRIMARY, button_color=COLOR_PRIMARY, button_hover_color=COLOR_HOVER, width=150)
        self.combo_tone.pack(side="left", padx=(0, 15))
        
        # Action Button
        self.btn_analyze = ctk.CTkButton(self.controls_frame, text="✨ Sweeten My Email", command=self.process_email, 
                                         fg_color=COLOR_PRIMARY, hover_color=COLOR_HOVER, font=("Arial", 14, "bold"), height=40, corner_radius=20)
        self.btn_analyze.pack(side="left", fill="x", expand=True)
        
        # Clear Button
        self.btn_clear = ctk.CTkButton(self.controls_frame, text="Lengthy?", command=self.clear_text, 
                                       fg_color="transparent", text_color=COLOR_TEXT_LIGHT, hover_color="#FCE4EC", width=80)
        self.btn_clear.pack(side="right", padx=(15, 0))

        # 3. Stats / Feedback (Horizontal Scroll or Grid)
        self.stats_frame = ctk.CTkFrame(self, fg_color=COLOR_CARD, corner_radius=15, height=80)
        self.stats_frame.pack(pady=15, padx=30, fill="x")
        
        # Store widget refs to update later
        self.stat_widgets = {}
        targets = ['greeting', 'explicit_request', 'context', 'sender_identity', 'closing']
        
        # Grid layout for stats inside the frame
        for i, target in enumerate(targets):
            self.stats_frame.grid_columnconfigure(i, weight=1)
            f = ctk.CTkFrame(self.stats_frame, fg_color="transparent")
            f.grid(row=0, column=i, padx=5, pady=10)
            
            # Label
            lbl = ctk.CTkLabel(f, text=target.replace("_", " ").title(), font=("Arial", 11, "bold"), text_color=COLOR_TEXT_LIGHT)
            lbl.pack()
            
            # Progress Bar
            pbar = ctk.CTkProgressBar(f, width=80, height=8, progress_color=COLOR_PRIMARY, fg_color="#F0F0F0")
            pbar.pack(pady=5)
            pbar.set(0)
            
            # Score
            score_lbl = ctk.CTkLabel(f, text="0%", font=("Arial", 10), text_color="gray")
            score_lbl.pack()
            
            self.stat_widgets[target] = (lbl, pbar, score_lbl)

        # 4. Output Box
        self.output_frame = ctk.CTkFrame(self, fg_color=COLOR_CARD, corner_radius=15, border_width=2, border_color=COLOR_PRIMARY)
        self.output_frame.pack(pady=10, padx=30, fill="both", expand=True)
        
        ctk.CTkLabel(self.output_frame, text="Polished Result:", font=("Arial", 14, "bold"), text_color=COLOR_TEXT).pack(anchor="w", padx=20, pady=(15,5))
        
        self.txt_output = ctk.CTkTextbox(self.output_frame, font=("Arial", 14), text_color="#333", fg_color="transparent")
        self.txt_output.pack(padx=20, pady=(0, 20), fill="both", expand=True)

    def process_email(self):
        text = self.txt_input.get("1.0", "end").strip()
        if not text:
            return

        # Run analysis
        analysis = self.rewriter.analyze(text)
        
        # Update Feedback UI
        for target, data in analysis.items():
            lbl, pbar, score_lbl = self.stat_widgets.get(target)
            conf = data['confidence']
            
            # Animate/Set value
            pbar.set(conf)
            score_lbl.configure(text=f"{int(conf*100)}%")
            
            if data['prediction'] == 1:
                lbl.configure(text_color="green")
            else:
                lbl.configure(text_color="red")

        # Generate Rewrite
        tone = self.tone_var.get()
        new_text = self.rewriter.rewrite(text, analysis, tone=tone)
        
        self.txt_output.delete("1.0", "end")
        self.txt_output.insert("1.0", new_text)

    def clear_text(self):
        self.txt_input.delete("1.0", "end")
        self.txt_output.delete("1.0", "end")
        for (lbl, pbar, score_lbl) in self.stat_widgets.values():
            pbar.set(0)
            score_lbl.configure(text="0%")
            lbl.configure(text_color=COLOR_TEXT_LIGHT)

if __name__ == "__main__":
    SplashScreen().mainloop()
