import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from matplotlib.figure import Figure

def create_net_load_scatter(df):
    """
    Creates a scatter plot showing the Net Load over the year,
    highlighting instances of reverse power flow in red.
    Returns a matplotlib Figure.
    """
    fig = Figure(figsize=(6, 4), dpi=100)
    ax = fig.add_subplot(111)

    # Net load is positive (normal) or negative (reverse power flow)
    net_load = df['Net_Local_Load']

    # Normal (>= 0)
    ax.scatter(df.index[net_load >= 0], net_load[net_load >= 0],
               color='blue', s=2, alpha=0.5, label='Normal Load')

    # Reverse Power Flow (< 0)
    ax.scatter(df.index[net_load < 0], net_load[net_load < 0],
               color='red', s=2, alpha=0.5, label='Reverse Power Flow')

    ax.set_title("Net Local Load Over the Year")
    ax.set_ylabel("Net Load (MW)")
    ax.set_xlabel("Time")
    ax.grid(True, linestyle='--', alpha=0.7)

    # Shrink font sizes to fit better in embedded gui
    ax.tick_params(axis='x', rotation=45, labelsize=8)
    ax.legend(loc='best', fontsize=8)

    fig.tight_layout()
    return fig


def create_worst_case_daily_profile(df):
    """
    Creates a daily profile chart showing the worst-case day
    (day with the maximum curtailment/storage requirement).
    Overlays Load, Competing Gas, Competing PV, Primary PV, and Storage Requirement.
    Returns a matplotlib Figure.
    """
    fig = Figure(figsize=(6, 4), dpi=100)
    ax = fig.add_subplot(111)

    # Find the day with maximum total curtailment
    daily_curtailment = df['Curtailment'].resample('D').sum()
    worst_day = daily_curtailment.idxmax().date()

    # Extract data for the worst day
    worst_day_data = df.loc[str(worst_day)]

    # X-axis will be the hours 0-23
    hours = worst_day_data.index.hour

    ax.plot(hours, worst_day_data['Load'], label='Substation Load', color='black', linewidth=2)
    ax.plot(hours, worst_day_data['Competing_Gas_Gen'], label='Competing Gas', color='orange', linestyle='--')
    ax.plot(hours, worst_day_data['Competing_PV_Gen'], label='Competing PV', color='blue', linestyle='-.')
    ax.plot(hours, worst_day_data['Primary_PV_Gen'], label='Primary PV', color='green', linewidth=2)
    ax.fill_between(hours, 0, worst_day_data['Curtailment'], label='Storage Required', color='red', alpha=0.3)

    ax.set_title(f"Worst Case Daily Profile ({worst_day})")
    ax.set_ylabel("Power (MW)")
    ax.set_xlabel("Hour of Day")
    ax.set_xticks(range(0, 24, 2))
    ax.grid(True, linestyle='--', alpha=0.7)
    ax.legend(loc='upper right', fontsize=8)

    fig.tight_layout()
    return fig
