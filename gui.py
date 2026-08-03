import os
import sys
import customtkinter as ctk

def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)

class SubstationApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Substation Power Flow & PV Integration Analyzer")
        self.geometry("1000x800")

        # Configure layout
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=3)
        self.grid_rowconfigure(0, weight=1)

        # Input Frame (Left)
        self.input_frame = ctk.CTkFrame(self)
        self.input_frame.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")

        ctk.CTkLabel(self.input_frame, text="Inputs", font=ctk.CTkFont(size=20, weight="bold")).pack(pady=10)

        # Load Data Input
        ctk.CTkLabel(self.input_frame, text="Load Data (8760 rows):").pack(anchor="w", padx=10)
        self.load_data_text = ctk.CTkTextbox(self.input_frame, height=150)
        self.load_data_text.pack(fill="x", padx=10, pady=5)

        # Primary PV Plant Size
        ctk.CTkLabel(self.input_frame, text="Primary PV Plant Size (MW):").pack(anchor="w", padx=10)
        self.primary_pv_entry = ctk.CTkEntry(self.input_frame)
        self.primary_pv_entry.insert(0, "10")
        self.primary_pv_entry.pack(fill="x", padx=10, pady=5)

        # Competing Self-Dispatch PV
        ctk.CTkLabel(self.input_frame, text="Competing PV Capacity (MW):").pack(anchor="w", padx=10)
        self.competing_pv_entry = ctk.CTkEntry(self.input_frame)
        self.competing_pv_entry.insert(0, "0")
        self.competing_pv_entry.pack(fill="x", padx=10, pady=5)

        # Competing Dispatchable
        ctk.CTkLabel(self.input_frame, text="Competing Dispatchable (MW):").pack(anchor="w", padx=10)
        self.competing_gas_entry = ctk.CTkEntry(self.input_frame)
        self.competing_gas_entry.insert(0, "0")
        self.competing_gas_entry.pack(fill="x", padx=10, pady=5)

        # MEC
        ctk.CTkLabel(self.input_frame, text="Minimum Export Capacity (MEC) (MW):").pack(anchor="w", padx=10)
        self.mec_entry = ctk.CTkEntry(self.input_frame)
        self.mec_entry.insert(0, "2")
        self.mec_entry.pack(fill="x", padx=10, pady=5)

        # Max Export
        ctk.CTkLabel(self.input_frame, text="Maximum Export Capacity (MW):").pack(anchor="w", padx=10)
        self.max_export_entry = ctk.CTkEntry(self.input_frame)
        self.max_export_entry.insert(0, "5")
        self.max_export_entry.pack(fill="x", padx=10, pady=5)

        # Analyze Button
        self.analyze_button = ctk.CTkButton(self.input_frame, text="Analyze", command=self.analyze)
        self.analyze_button.pack(pady=20)

        # Results Frame (Right)
        self.results_frame = ctk.CTkFrame(self)
        self.results_frame.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")

        self.results_label = ctk.CTkLabel(self.results_frame, text="Results will appear here.", font=ctk.CTkFont(size=16))
        self.results_label.pack(pady=10)

        self.metrics_label = ctk.CTkLabel(self.results_frame, text="", justify="left")
        self.metrics_label.pack(pady=10)

        # Container for charts
        self.charts_frame = ctk.CTkFrame(self.results_frame, fg_color="transparent")
        self.charts_frame.pack(fill="both", expand=True, padx=10, pady=10)

        self.charts_frame.grid_columnconfigure(0, weight=1)
        self.charts_frame.grid_rowconfigure(0, weight=1)
        self.charts_frame.grid_rowconfigure(1, weight=1)

    def analyze(self):
        from logic import parse_load_data, calculate_power_flow
        from visuals import create_net_load_scatter, create_worst_case_daily_profile
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        import tkinter.messagebox as messagebox

        try:
            # Parse inputs
            raw_text = self.load_data_text.get("1.0", "end-1c")
            if not raw_text.strip():
                raise ValueError("Please provide load data.")

            load_series = parse_load_data(raw_text)

            primary_pv = float(self.primary_pv_entry.get())
            comp_pv = float(self.competing_pv_entry.get())
            comp_gas = float(self.competing_gas_entry.get())
            mec = float(self.mec_entry.get())
            max_ex = float(self.max_export_entry.get())

            # Calculate
            df, metrics = calculate_power_flow(
                load_series, primary_pv, comp_pv, comp_gas, mec, max_ex
            )

            # Update metrics UI
            metrics_text = (
                f"Total Potential Generation: {metrics['Total_Potential_Gen_MWh']:.2f} MWh\n"
                f"Total Curtailed Energy / Storage Req: {metrics['Total_Curtailed_Energy_MWh']:.2f} MWh\n"
                f"Curtailment Percentage: {metrics['Curtailment_Percentage']:.2f} %\n"
                f"Max BESS Inverter Rating: {metrics['Max_BESS_Inverter_Rating_MW']:.2f} MW"
            )
            self.metrics_label.configure(text=metrics_text)
            self.results_label.configure(text="Analysis Complete")

            # Clear previous charts
            for widget in self.charts_frame.winfo_children():
                widget.destroy()

            # Embed charts
            fig1 = create_net_load_scatter(df)
            canvas1 = FigureCanvasTkAgg(fig1, master=self.charts_frame)
            canvas1.draw()
            canvas1.get_tk_widget().grid(row=0, column=0, sticky="nsew", pady=5)

            fig2 = create_worst_case_daily_profile(df)
            canvas2 = FigureCanvasTkAgg(fig2, master=self.charts_frame)
            canvas2.draw()
            canvas2.get_tk_widget().grid(row=1, column=0, sticky="nsew", pady=5)

        except Exception as e:
            messagebox.showerror("Error", str(e))

if __name__ == "__main__":
    app = SubstationApp()
    app.mainloop()
